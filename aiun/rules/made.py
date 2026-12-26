"""The rules that the referee makes for a case that no rule covers. RULES.md, Rule 9.

The referee writes the rule in words, and each use of it changes one value. `check` protects the
totals before code applies a use.
"""

from collections.abc import Iterator

from aiun.rules.ledger import change_weapons, move_land
from aiun.rules.turn import Turn
from aiun.world import World

TRADED = {"GDP": "gdp", "energy": "energy", "CO2": "co2", "food": "food_total", "force": "force"}  # value: ledger path
PLACES = TRADED | {"share": "share", "against": "against"}  # one player cannot take these from another
LAND = ("forest", "farmland", "built")


def record(world: World, turn: Turn):
    """Write the new rules and the changes of old ones in the public register."""
    for rule in turn.decision.rules:
        parts = {"case": rule.case, "effect": rule.effect, "cost": rule.cost, "ends": rule.ends}
        old = world.made_rules.get(str(rule.rule), {})
        name = rule.name or old.get("name")
        said = " ".join(f"{part.capitalize()}: {text}" for part, text in parts.items() if text)
        act = {"new": "New rule", "keep": "The rule stays", "change": "Changed rule", "end": "The rule ends"}[rule.act]
        because = [world.record.public[number] for number in rule.cites]
        source = turn.rulings[rule.source][1] if rule.source in turn.rulings else world.record.public[int(rule.source)]
        because += [source] if source.public else []  # a secret order stays secret
        text = f"{act}: “{name}”. {said} {rule.account}"
        event = world.tell(
            "rule", text, because=list(dict.fromkeys(e.id for e in because)), actor="referee", act=rule.act
        )
        if rule.act == "new":
            item = {"name": name, **parts, "since": world.year, "status": "in force"}
            world.set(f"made_rules/{event.public}", item, "a new rule", [event])
        elif rule.act == "end":
            world.set(f"made_rules/{rule.rule}/status", f"ended in {world.year}", rule.account, [event])
        elif rule.act == "change":
            changed = {part: text for part, text in parts.items() if text} | {"name": name}
            world.set(f"made_rules/{rule.rule}", old | changed, rule.account, [event])


def find(world: World, name: str) -> str | None:
    """The number of a rule in force, from its number or its name."""
    name = name.lstrip("# ")
    return next((number for number, rule in world.made_rules.items()
                 if name in (number, rule["name"]) and rule["status"] == "in force"), None)  # fmt: skip


def apply(world: World, turn: Turn):
    """Add the uses of this year, then apply every use that still runs."""
    for label, (ruling, event) in turn.rulings.items():
        for use in ruling.uses if ruling.happens else ():
            item = {**use.model_dump(), "rule": find(world, use.rule), "author": turn.orders[label].player,
                    "first": world.year, "last": world.year + use.years - 1, "event": event.id}  # fmt: skip
            world.set(f"uses/{len(world.uses) + 1}", item, "a use of a rule", [event])
    for use in running(world, world.year).values():
        _use(world, turn, use)


def running(world: World, year: int) -> dict[str, dict]:
    """The uses that change something in this year."""
    return {
        number: use
        for number, use in world.uses.items()
        if use["first"] <= year <= use["last"]
        and (not use["rule"] or world.made_rules[use["rule"]]["status"] == "in force")
    }


def scrap(world: World, me: str, count: int, years: int, event):
    """A player takes apart nuclear weapons, for one or more years. A new order takes the place of the old one."""
    for number, use in running(world, world.year).items():
        if use["value"] == "warheads" and use["player"] == me:
            world.set(f"uses/{number}/last", world.year - 1, "a new order", [event])
    if count:
        item = {"rule": None, "value": "warheads", "player": me, "author": me, "change": -count, "giver": None,
                "cost": None, "first": world.year, "last": world.year + years - 1, "event": event.id}  # fmt: skip
        world.set(f"uses/{len(world.uses) + 1}", item, "an order to take apart nuclear weapons", [event])


def _use(world: World, turn: Turn, use: dict):
    me, value, change = use["player"], use["value"], use["change"]
    if not {me, use["author"], use["giver"] or me} <= set(world.alive):
        return
    why = f"rule #{use['rule']}" if use["rule"] else "taken apart"
    event = world.record.events[use["event"] - 1]
    if use["cost"]:
        turn.growth[use["author"]].append((-world.rules["sizes"][use["cost"]]["cost"], why, event))
    p = world.players[me]
    match value:
        case "homes":
            _give_homes(world, str(use["group"]), change, why, event)
        case "warheads":
            change_weapons(world, me, change, why, event)
        case "forest" | "farmland" | "built":
            source, to = ("other", value) if change > 0 else (value, "other")
            move_land(world, me, source, to, p[value] * abs(change) / 100, why, event)
        case _:
            path = PLACES[value]
            amount = p[path] * change / 100
            if use["giver"]:
                giver = world.players[use["giver"]]
                amount = min(amount, giver[path] * world.rules["made"]["most"] / 100)
                world.set(f"players/{use['giver']}/{path}", giver[path] - amount, why, [event])
            world.set(f"players/{me}/{path}", p[path] + amount, why, [event])


def _give_homes(world: World, number: str, million: float, why: str, event):
    """People get a home in the region where they are. The rest of the group still waits.

    Everybody sees the homes, also when the order was secret. The text does not say who gave them."""
    group = world.groups[number]
    if not group["needs_place"] or not group["size"]:
        return
    housed = min(million, group["size"])
    said = f"{housed:,.2f} million people of group #{number} get a home in {group['at']}."
    told = world.tell("homes", said, because=[event], group=number, people=housed)
    settled = {"size": housed, "needs_place": False, "wants": "to stay"}
    if group["size"] - housed < 1e-9:
        world.set(f"groups/{number}", {**group, **settled}, why, [told])
        return
    world.set(f"groups/{number}/size", group["size"] - housed, why, [told])
    world.set(f"groups/{told.public}", {**group, **settled}, why, [told])


def check(world: World, me: str, use, new_rules: set[str]) -> Iterator[str]:
    """What a use of a rule cannot do, whatever the rule says."""
    most, names = world.rules["made"]["most"], {use.player, *([use.giver] if use.giver else [])}
    if not find(world, use.rule) and use.rule not in new_rules:
        yield f"there is no rule {use.rule!r} in force, and `rules` does not make it"
    if gone := names - set(world.alive):
        yield f"nobody is left in {', '.join(sorted(gone))}"
        return
    p, own = world.players[use.player], use.player == me
    if use.giver and (use.value not in TRADED or use.giver == use.player or use.change <= 0):
        yield f"a `giver` is another player, and only for a gain in {', '.join(TRADED)}"
    if use.value == "homes":
        group = world.groups.get(str(use.group))
        if not group or not group["needs_place"] or group["at"] != use.player:
            yield f"homes need a `group` in {use.player} whose people need a place"
        elif not 0 < use.change <= min(group["size"], p["population"] * most / 100) + 1e-6:
            most_homes = min(group["size"], p["population"] * most / 100)
            yield f"group #{use.group} can get homes for {most_homes:,.3f} million people at most"
    elif abs(use.change) > most and not (own and use.value in ("force", *LAND) and -100 <= use.change < 0):
        yield f"one use changes {use.value} by {most}% at most"
