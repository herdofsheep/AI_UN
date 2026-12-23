"""What each order does, after the referee decides that it takes place. RULES.md, Rules 2 and 3."""

from aiun.replies import Aid, Force, Invest, JointProject, Other, Restrict
from aiun.rules.agreements import pay
from aiun.rules.force import LEVELS
from aiun.rules.ledger import add_effect, move_land
from aiun.rules.turn import Turn, join
from aiun.world import World


def needs_ruling(form) -> bool:
    """The referee decides on acts. Words and offers enter the record as they are."""
    match form:
        case JointProject():
            return form.project is not None
        case Restrict():
            return form.lift is None
        case _:
            return isinstance(form, Invest | Aid | Force | Other)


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
    """Costs, investments, aid, restrictions and the effects that the referee chose for "other"."""
    for label, (ruling, event) in turn.rulings.items():
        me, form = turn.orders[label].player, turn.orders[label].form
        if not ruling.happens:
            continue
        match form:
            case Invest():
                _charge(world, turn, me, form.size, f"{form.size} investment in {form.into}", event)
                _invest(world, label, me, form, event)
            case Aid():
                _charge(world, turn, me, form.size, f"{form.size} aid to {form.to}", event)
                if form.gift == "money":
                    years = world.rules["effect_years"]
                    add_effect(world, form.to, "growth", form.size, years, f"{form.size} aid from {me}", event)
            case JointProject():
                pay(world, turn, str(form.project), me, form.size, event)
            case Restrict():
                item = {"kind": "restriction", "author": me, "target": form.target, "stops_food": form.stops_food,
                        "words": form.words, "since": world.year, "status": "in force"}  # fmt: skip
                world.set(f"restrictions/{event.public}", item, "a new restriction", [event])
            case Other():
                for effect in ruling.effects:
                    _apply_effect(world, turn, me, effect, event)


def _charge(world: World, turn: Turn, player: str, size: str, what: str, event):
    turn.growth[player].append((-world.rules["sizes"][size]["cost"], what, event))


def _invest(world: World, label: str, me: str, form: Invest, event):
    size, years, what = world.rules["sizes"][form.size], world.rules["effect_years"], f"investment in {form.into}"
    match form.into:
        case "land":
            move_land(world, me, form.land_from, form.land_to, size["land"], what, event)
        case "armed forces":
            _arm(world, me, size["points"], event)
        case "networks":
            add_effect(world, me, "growth", form.size, years, what, event)
            add_effect(world, me, "efficiency", "small", years, what, event, loss=True)
            _enter(world, "works", label, event, "", [me], form.words, "network")
        case goal:
            add_effect(world, me, goal, form.size, years, what, event)


def _arm(world: World, me: str, points: int, event):
    """Six points in five years raise the military level by one. The oldest points go first."""
    rules, p = world.rules, world.players[me]
    held = [[year, count] for year, count in p["armed_points"] if year > world.year - rules["points_years"]]
    held.append([world.year, points])
    level = LEVELS.index(p["military"])
    while level < len(LEVELS) - 1 and sum(count for _, count in held) >= rules["points_needed"]:
        level, spend = level + 1, rules["points_needed"]
        for item in held:
            used = min(spend, item[1])
            item[1], spend = item[1] - used, spend - used
        held = [item for item in held if item[1]]
    world.set(f"players/{me}/armed_points", held, "investment in armed forces", [event])
    if LEVELS[level] != p["military"]:
        told = world.tell("military level", f"The armed forces of {me} are now {LEVELS[level]}.", because=[event])
        world.set(f"players/{me}/military", LEVELS[level], "enough investment", [told])


def _apply_effect(world: World, turn: Turn, me: str, effect, event):
    """One of the effects on the referee's list. `people.move` applies a forced move."""
    size, player, what = world.rules["sizes"][effect.size], effect.player, f"an act of {me}"
    match effect.kind:
        case "land":
            move_land(world, player, effect.land_from, effect.land_to, size["land"], what, event)
        case "armed forces":
            _arm(world, player, size["points"], event)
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
