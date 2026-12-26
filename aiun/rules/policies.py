"""Standing policies: an investment, regular aid, or payments into a joint project. RULES.md, Rule 2.

A policy costs and does the same each year, until its author changes it. A player has one policy
for each subject, so a new order about the same subject takes the place of the old one.
"""

from collections import Counter

from aiun.replies import Aid, Invest, JointProject
from aiun.rules import debts
from aiun.rules.ledger import GOALS, add_effect, change_rate, for_other, growth_from, move_land
from aiun.rules.turn import Turn, join
from aiun.world import World

FORMS = {"invest": Invest, "aid": Aid, "joint project": JointProject}
KINDS = {"services": "services", "armed forces": "weapons", "disarmament": "weapons", "reach": "weapons"}


def is_policy(form) -> bool:
    match form:
        case Aid():
            return not form.once
        case JointProject():
            return form.project is not None
        case Invest(into="relief"):
            return False
    return isinstance(form, Invest)


def name(me: str, form) -> str:
    """The name of a policy, for example “Europe: clean energy”."""
    match form:
        case Invest(into="land"):
            about = f"{form.land_from} to {form.land_to}"
        case Invest():
            about = "armed forces" if form.into == "disarmament" else form.into
        case Aid():
            about = f"{form.gift} for {form.to}"
        case JointProject():
            about = f"project #{form.project}"
    return f"{me}: {about}{' (secret)' if getattr(form, 'secret', False) else ''}"


# ---------------------------------------------------------------- the budget


def budget(world: World, me: str, sealed) -> tuple[float, float]:
    """What the policies and gifts of a player cost before and after its sealed reply, in points of growth."""
    cost = {size: row["cost"] for size, row in world.rules["sizes"].items()} | {"none": 0, None: 0}
    now = {key: item["size"] for key, item in world.policies_of(me).items()}
    after, gifts = dict(now), []
    for form in sealed.actions:
        if is_policy(form):
            after[name(me, form)] = form.size
        elif isinstance(form, Aid | JointProject):  # one gift, or the first payment into an offered project
            gifts.append(form.size)
    for answer in sealed.answers:
        if answer.accept:
            gifts.append(answer.size)
    waiting = [offer["terms"]["size"] for offer in world.offers.values()
               if offer["status"] == "open" and offer["author"] == me and offer["kind"] == "joint project"]  # fmt: skip
    return sum(cost[size] for size in now.values()), sum(cost[size] for size in [*after.values(), *gifts, *waiting])


# ---------------------------------------------------------------- start, change and end


def start(world: World, me: str, form, event, set_by: str | None = None):
    """A new policy, or a new size for an old one."""
    key = name(me, form)
    readers = None if event.public else list(event.readers)
    first = world.policies.get(key, {})
    since = first["since"] if first.get("status") == "active" else world.year
    item = {"author": me, "form": form.model_dump(), "size": form.size, "words": form.words, "since": since,
            "status": "active", "readers": readers, "event": event.id, "number": event.public,
            "set_by": set_by}  # fmt: skip
    world.set(f"policies/{key}", item, "a policy", [event])


def end(world: World, key: str, why: str, event):
    world.set(f"policies/{key}/status", f"ended in {world.year}", why, [event])


def end_by_order(world: World, me: str, form, order):
    key = name(me, form)
    readers = world.policies[key]["readers"]
    end(world, key, form.words, world.tell("policy ended", f"{me} ends its policy “{key}”: “{form.words}”", readers,
                                           [order], me))  # fmt: skip


def stop(world: World, turn: Turn):
    """The referee stops a policy that a new event makes impossible."""
    for item in turn.decision.stopped:
        because = [world.record.public[number] for number in item.cites]
        text, readers = f"The policy “{item.policy}” stops. {item.account}", world.policies[item.policy]["readers"]
        end(world, item.policy, item.account, world.tell("policy ended", text, readers, because, "referee"))


# ---------------------------------------------------------------- each year


def apply(world: World, turn: Turn):
    """Each policy costs and does the same as in its first year."""
    for me in world.alive:
        for key, item in world.policies_of(me).items():
            form, event = (
                FORMS[item["form"]["verb"]].model_construct(**item["form"]),
                world.record.events[item["event"] - 1],
            )
            if isinstance(form, Aid) and form.to not in world.alive:
                end(world, key, f"nobody is left in {form.to}", event)
                continue
            carry_out(world, turn, me, form, event)


def carry_out(world: World, turn: Turn, me: str, form, event):
    """One year of a policy, or one gift."""
    size, years = world.rules["sizes"][form.size], world.rules["effect_years"]
    match form:
        case Aid():
            what = f"{form.size} aid to {form.to}"
            if form.gift == "money":
                part = world.rules["debt"]["aid"] if debts.in_default(world, form.to) else 1
                points = growth_from(world, for_other(world, size["cost"], me, form.to)) * part / years
                change_rate(world, form.to, "growth", points, years, f"{form.size} aid from {me}", event)
        case JointProject():
            what = f"{form.size} share of project #{form.project}"
            _pay(world, turn, str(form.project), me, size["cost"], event)
        case Invest():
            what = f"{form.size} investment in {form.into}"
            match form.into:
                case "land":
                    move_land(world, me, form.land_from, form.land_to, size["land"], what, event)
                case "networks":
                    add_effect(world, me, "growth", form.size, years, what, event)
                    add_effect(world, me, "efficiency", "small", years, what, event, loss=True)
                case "growth" | "efficiency" | "clean energy":
                    add_effect(world, me, form.into, form.size, years, what, event)
                    if form.into == "growth":  # its gains go first to those who own more: a small cut in services
                        turn.received[me].append((-world.rules["sizes"]["small"]["cost"], "services", event))
    # `people` applies camps and homes, `control` police and censorship, and `war.arm` the rest.
    cost = _cost(world, me, form)
    turn.growth[me].append((-growth_from(world, cost), what, event))
    if kind := KINDS.get(getattr(form, "into", None)):
        turn.received[me].append((cost, kind, event))


def _cost(world: World, me: str, form) -> float:
    """What one year of a policy costs, in % of the GDP. Disarmament saves money."""
    size, into, first = world.rules["sizes"][form.size], getattr(form, "into", None), world.setup["players"][me]
    if into not in ("armed forces", "disarmament"):
        return size["cost"]
    change = size["spending"] * first["force"] / (first["gdp"] * 1000)  # the force is in billion US$
    return change if into == "armed forces" else -change


def relieve(world: World, turn: Turn, me: str, form, event):
    """Help for the people in a bad year, one time. It is outside the budget, and the debt costs growth for years."""
    rule = world.rules["relief"]
    turn.relief[me], years = rule["cost"][form.size], rule["years"]
    change_rate(
        world,
        me,
        "growth",
        -growth_from(world, turn.relief[me]) / years,
        years,
        f"the debt of {form.size} relief",
        event,
    )
    world.set(f"players/{me}/debt_until", world.year + years, "the debt of relief", [event])


def size_of(world: World, me: str, into: str, value: str) -> float:
    """What a standing investment gives this year, for example the spending of a policy on armed forces."""
    mine = [item for item in world.policies_of(me).values() if item["form"].get("into") == into]
    return sum(world.rules["sizes"][item["size"]][value] for item in mine)


# ---------------------------------------------------------------- joint projects


def _pay(world: World, turn: Turn, number: str, player: str, percent: float, event):
    billion = percent * world.players[player]["gdp"] * 10
    recent = world.year - world.rules["projects"]["pay_years"]
    paid = [payment for payment in world.works[number]["paid"] if payment[0] > recent]
    paid.append([world.year, player, billion])
    world.set(f"works/{number}/paid", paid, f"{player} pays {billion:,.0f} billion US$", [event])
    turn.payments.setdefault(number, []).append(event)


def complete_projects(world: World, turn: Turn):
    """Check each project once, after the last payment of the year. The payments then end.

    The work gives each payer growth, or a cleaner economy, by the money that it paid."""
    for number, events in turn.payments.items():
        item, rule = world.works[number], world.rules["projects"]
        paid = Counter()
        for _, payer, billion in item["paid"]:
            paid[payer] += billion
        if sum(paid.values()) < rule["price"]:
            continue
        payers = list(paid)
        causes = list(dict.fromkeys(event.id for event in events))
        text = f"The joint project #{number} of {join(payers)} is complete."
        told = world.tell("work", text, because=causes)
        world.set(f"works/{number}/status", "complete", "enough points", [told])
        for payer in payers:
            rate, sign = GOALS[item["goal"]]
            percent = paid[payer] / 10 / world.players[payer]["gdp"] if world.players[payer]["gdp"] else 0
            points = sign * growth_from(world, percent) * rule["back"]
            change_rate(world, payer, rate, points, rule["years"], f"joint project #{number}", told)
            for key, policy in world.policies_of(payer).items():
                if policy["form"].get("project") == int(number):
                    end(world, key, "the project is complete", told)
