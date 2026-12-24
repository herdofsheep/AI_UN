"""What each order does, after the referee decides that it takes place. RULES.md, Rules 2 and 3."""

from aiun.replies import Aid, Force, Invest, JointProject, Other, Restrict
from aiun.rules import policies
from aiun.rules.agreements import offer_demand
from aiun.rules.ledger import add_effect, move_land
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
    """New lines and changes in the registers of institutions and works. One player cannot commit another."""
    for entry in turn.decision.entries:
        if entry.source in turn.orders:
            order, (_, event) = turn.orders[entry.source], turn.rulings[entry.source]
            members, words = [order.player], order.form.words
        else:
            agreement, event = world.agreements[entry.source], world.record.public[int(entry.source)]
            members, words = agreement["parties"], agreement["words"]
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
                    _apply_effect(world, turn, me, effect, event)


def _apply_effect(world: World, turn: Turn, me: str, effect, event):
    """One of the effects on the referee's list. `people.move` applies a forced move."""
    size, player, what = world.rules["sizes"][effect.size], effect.player, f"an act of {me}"
    match effect.kind:
        case "land":
            move_land(world, player, effect.land_from, effect.land_to, size["land"], what, event)
        case "food":
            turn.transfers.append((effect.giver, player, size["food"], event))
        case "warheads":
            p, stock = world.players[player], "warheads" if event.public else "secret_warheads"
            world.set(f"players/{player}/{stock}", p[stock] + size["warheads"], what, [event])
            if not event.public:
                batch = {"count": size["warheads"], "readers": list(event.readers)}
                world.set(f"players/{player}/secret_known_by", [*p["secret_known_by"], batch], what, [event])
        case "growth" | "efficiency" | "clean energy":
            add_effect(world, player, effect.kind, effect.size, world.rules["effect_years"], what, event, effect.loss)
