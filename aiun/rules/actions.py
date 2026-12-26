"""What each order does, after the referee decides that it takes place. RULES.md, Rules 2 and 3."""

from aiun.replies import Aid, Force, Invest, JointProject, Other, Restrict
from aiun.rules import made, people, policies, powers
from aiun.rules.agreements import made_this_year, offer_demand
from aiun.rules.ledger import add_effect, change_weapons, growth_from, move_land
from aiun.rules.turn import Turn, join
from aiun.world import World


def needs_ruling(form) -> bool:
    """The referee decides on acts. Words and offers enter the record as they are."""
    match form:
        case JointProject():
            return form.project is not None and form.size != "none"
        case Restrict():
            return form.lift is None
        case Invest() | Aid():
            return form.size != "none"  # the end of a policy
    return isinstance(form, Force | Other)


def readers_of(order, ruling):
    """A public order has no reader list. The receiver of secret aid always sees it."""
    if not getattr(order.form, "secret", False):
        return None
    receiver = [order.form.to] if isinstance(order.form, Aid) else []
    return tuple(dict.fromkeys([order.player, *receiver, *(ruling.seen_by or []), "referee"]))


def record_rulings(world: World, turn: Turn):
    """One event per order: the player's words, then what took place or why it failed."""
    rulings = {ruling.order: ruling for ruling in turn.decision.rulings}
    for label, order in turn.orders.items():
        if label not in rulings:
            continue
        ruling = rulings[label]
        readers = readers_of(order, ruling)
        cited = [world.record.public[number] for number in ruling.cites]
        text = f"{order}{'' if ruling.happens else ' It fails.'} {ruling.account}"
        data = {"order": label, "player": order.player, "verb": order.form.verb, "happens": ruling.happens}
        event = world.tell("ruling", text, readers, [order.event, *cited], "referee", **data)
        turn.rulings[label] = ruling, event
        if ruling.not_covered:
            world.tell("not covered", ruling.not_covered, (), [event], "referee", order=label)


def _enter(world: World, register: str, label: str, event, name: str, members: list, words: str, kind: str):
    """Add a line to a register. After a secret order, only those who noticed it can read the line."""
    readers = None if event.public else event.readers
    text = f"New in the register of {register}: {name or kind}, by {join(members)}."
    told = world.tell("entry", text, readers, [event], player=members[0])
    item = {"kind": kind, "name": name, "members": members, "words": words, "since": world.year, "status": "active",
            "readers": readers and list(readers), "log": []}  # fmt: skip
    key = str(told.public or label)
    suffix = 1
    while key in world.state[register]:
        suffix += 1
        key = f"{label} ({suffix})"
    world.set(f"{register}/{key}", item, "a new entry", [told])


def record_entries(world: World, turn: Turn):
    """New lines and changes in the registers of institutions, works and matters. One player cannot commit another."""
    for entry in turn.decision.entries:
        if entry.source in turn.orders:
            order, (_, event) = turn.orders[entry.source], turn.rulings[entry.source]
            members, words = [order.player], order.form.words
        else:
            members, words = made_this_year(world, entry.source)
            event = world.record.public[int(entry.source)]
        if entry.act == "new":
            kind = entry.into.removesuffix("s")
            _enter(world, entry.into, entry.source, event, entry.name, members, words, kind)
            continue
        path, item = f"{entry.into}/{entry.entry}", world.state[entry.into][entry.entry]
        text = f"{entry.act.capitalize()}: {entry.name or item['name']} (#{entry.entry}), by {join(members)}."
        told = world.tell("entry", text, None if event.public else event.readers, [event], player=members[0])
        world.set(f"{path}/log", [*item["log"], [world.year, entry.act, members, words]], text, [told])
        if entry.act == "join":
            world.set(f"{path}/members", list(dict.fromkeys(item["members"] + members)), text, [told])
        elif entry.act == "leave":
            world.set(f"{path}/members", [m for m in item["members"] if m not in members], text, [told])
        elif entry.act == "end":
            world.set(f"{path}/status", f"ended in {world.year}", text, [told])
        elif entry.name:
            world.set(f"{path}/name", entry.name, text, [told])


def apply_orders(world: World, turn: Turn):
    """New policies, gifts, restrictions, demands and the effects that the referee chose for "other"."""
    for label, (ruling, event) in turn.rulings.items():
        me, form = turn.orders[label].player, turn.orders[label].form
        if not ruling.happens:
            continue
        match form:
            case Invest() | Aid() | JointProject() if policies.is_policy(form):
                is_new = world.policies.get(policies.name(me, form), {}).get("status") != "active"
                policies.start(world, me, form, event)
                if is_new and getattr(form, "into", None) == "networks":
                    _enter(world, "works", label, event, "", [me], form.words, "network")
            case Invest():
                policies.relieve(world, turn, me, form, event)
            case Aid():
                policies.carry_out(world, turn, me, form, event)
            case Restrict():
                item = {"kind": "restriction", "author": me, "target": form.target, "stops_food": form.stops_food,
                        "words": form.words, "since": world.year, "status": "in force"}  # fmt: skip
                world.set(f"restrictions/{event.public}", item, "a new restriction", [event])
                offer_demand(world, label, me, form, event)
            case Force():
                offer_demand(world, label, me, form, event)
            case Other():
                for effect in ruling.effects:
                    _apply_effect(world, turn, me, effect, event, part_of(world, ruling))


def part_of(world: World, ruling) -> float:
    """How much of an effect is left if the order works only in part."""
    return world.rules["made"]["part"] if ruling.result == "part" else 1


# What the author pays for an effect, as for an investment. A loss for somebody and a gift of food cost nothing more.
PAID = {"growth", "services", "efficiency", "clean energy", "land", "warheads", "power", "peace inside"}


def _apply_effect(world: World, turn: Turn, me: str, effect, event, part: float):
    """One of the effects on the referee's list, and what it costs. `people.move` applies a forced move."""
    size, player, what = world.rules["sizes"][effect.size], effect.player, f"an act of {me}"
    if effect.kind in PAID and not effect.loss and effect.scrapped is None:
        small = effect.kind in ("power", "peace inside")
        cost = world.rules["sizes"]["small"]["cost"] if small else size["cost"]
        turn.growth[me].append((-growth_from(world, cost), what, event))
    match effect.kind:
        case "power" if effect.loss:
            powers.take_back(world, player, effect.over, event)
        case "power":
            powers.give(world, player, effect.over, part, event)
        case "peace inside":
            people.talk(world, player, part, event)
        case "land":
            move_land(world, player, effect.land_from, effect.land_to, size["land"] * part, what, event)
        case "food":
            turn.transfers.append((effect.giver, player, size["food"] * part, event))
        case "warheads" if effect.scrapped is not None:
            made.scrap(world, player, effect.scrapped, effect.years, event)
        case "warheads":
            change_weapons(world, player, round(size["warheads"] * part), what, event)
        case "services":
            turn.received[player].append((size["cost"] * part * (-1 if effect.loss else 1), "services", event))
        case "growth" | "efficiency" | "clean energy":
            years = world.rules["effect_years"]
            add_effect(world, player, effect.kind, effect.size, years, what, event, effect.loss, part)
