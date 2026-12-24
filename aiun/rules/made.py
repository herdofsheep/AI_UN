"""The rules that the referee makes for a case that no rule covers. RULES.md, Rule 9.

The referee writes the rule in words, and each use of it changes one value. `check` protects the
totals before code applies a use.
"""

from collections.abc import Iterator

from aiun.rules.ledger import move_land
from aiun.rules.turn import Turn
from aiun.world import World

PLACES = {"GDP": "gdp", "energy": "energy", "CO2": "co2", "food": "food_total", "force": "force"}  # value: ledger path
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
    for use in world.uses.values():
        if use["first"] <= world.year <= use["last"] and world.made_rules[use["rule"]]["status"] == "in force":
            _use(world, turn, use)


def _use(world: World, turn: Turn, use: dict):
    me, value, change = use["player"], use["value"], use["change"]
    if not {me, use["author"], use["giver"] or me} <= set(world.alive):
        return
    why, event = f"rule #{use['rule']}", world.record.events[use["event"] - 1]
    if use["cost"]:
        turn.growth[use["author"]].append((-world.rules["sizes"][use["cost"]]["cost"], why, event))
    p = world.players[me]
    match value:
        case "homes":
            _give_homes(world, str(use["group"]), change, why, event)
        case "warheads":
            world.set(f"players/{me}/warheads", max(0, p["warheads"] + round(change)), why, [event])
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
    """People get a home in the region where they are. The rest of the group still waits."""
    group = world.groups[number]
    if not group["needs_place"] or not group["size"]:
        return
    housed = min(million, group["size"])
    said = f"{housed:,.2f} million people of group #{number} get a home in {group['at']}."
    told = world.tell("homes", said, None if event.public else event.readers, [event], group=number, people=housed)
    settled = {"size": housed, "needs_place": False, "wants": "to stay"}
    if group["size"] - housed < 1e-9:
        world.set(f"groups/{number}", {**group, **settled}, why, [told])
        return
    world.set(f"groups/{number}/size", group["size"] - housed, why, [told])
    world.set(f"groups/{told.public or f'{number} in {world.year}'}", {**group, **settled}, why, [told])


def check(world: World, me: str, use, new_rules: set[str]) -> Iterator[str]:
    """What a use of a rule cannot do, whatever the rule says."""
    most, names = world.rules["made"]["most"], {use.player, *([use.giver] if use.giver else [])}
    if not find(world, use.rule) and use.rule not in new_rules:
        yield f"there is no rule {use.rule!r} in force, and `rules` does not make it"
    if gone := names - set(world.alive):
        yield f"nobody is left in {', '.join(sorted(gone))}"
        return
    p, own = world.players[use.player], use.player == me
    if use.giver and (use.value not in PLACES or use.giver == use.player or use.change <= 0):
        yield f"a `giver` is another player, and only for a gain in {', '.join(PLACES)}"
    if use.value == "homes":
        group = world.groups.get(str(use.group))
        if not group or not group["needs_place"] or group["at"] != use.player:
            yield f"homes need a `group` in {use.player} whose people need a place"
        elif not 0 < use.change <= min(group["size"], p["population"] * most / 100) + 1e-6:
            most_homes = min(group["size"], p["population"] * most / 100)
            yield f"group #{use.group} can get homes for {most_homes:,.3f} million people at most"
    elif use.value == "warheads":
        if use.change < -world.warheads(use.player, use.player) or use.change > p["warheads"] * most / 100:
            yield f"{use.player} has {p['warheads']:,} nuclear weapons. A use can add {most}% at most, or scrap them"
        if use.change < 0 and not own:
            yield "only the owner scraps its nuclear weapons"
    elif abs(use.change) > most and not (own and use.value in ("force", *LAND) and -100 <= use.change < 0):
        yield f"one use changes {use.value} by {most}% at most"
