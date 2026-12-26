"""The rules that the referee makes for a case that no rule covers. RULES.md, Rule 9.

The referee writes the rule in words, and each use of it changes one value. `check` protects the
totals before code applies a use. A change of the GDP, energy, CO2, food or the share of the poorer
half ends with the years of the use.
"""

import re
from collections.abc import Iterator

from aiun.rules.ledger import change_weapons, growth_from, move_land
from aiun.rules.turn import Turn
from aiun.world import World

TRADED = {"GDP": "gdp", "energy": "energy", "CO2": "co2", "food": "food_total", "force": "force"}  # value: ledger path
PLACES = TRADED | {"share": "share", "against": "against"}  # one player cannot take these from another
LAND = ("forest", "farmland", "built")
PERCENT = re.compile(r"%|\bper ?cent\b", re.I)
# A size in any form. A public number such as #61 is no size, and a year is none.
SIZE = re.compile(rf"{PERCENT.pattern}|(?<![#\w.,])(?!(?:19|20)\d\d\b)\d", re.I)


def record(world: World, turn: Turn):
    """Write the new rules and the changes of old ones in the public register."""
    for rule in turn.decision.rules:
        parts = {"case": rule.case, "effect": rule.effect, "cost": rule.cost, "risk": rule.risk, "ends": rule.ends}
        old = world.made_rules.get(str(rule.rule), {})
        sizes = {"sizes": rule.sizes} if rule.sizes else {}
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
        if sizes:
            world.tell("rule sizes", f"The sizes of rule #{event.public}: {rule.sizes}", because=[event.id], readers=[])
        if rule.act == "new":
            item = {"name": name, **parts, "sizes": rule.sizes, "since": world.year, "status": "in force"}
            world.set(f"made_rules/{event.public}", item, "a new rule", [event])
        elif rule.act == "end":
            world.set(f"made_rules/{rule.rule}/status", f"ended in {world.year}", rule.account, [event])
        elif rule.act == "change":
            changed = {part: text for part, text in parts.items() if text} | {"name": name} | sizes
            world.set(f"made_rules/{rule.rule}", old | changed, rule.account, [event])


def shown_sizes(rule) -> Iterator[str]:
    """The public parts of a rule that hold a size. The players read a rule in words only."""
    for part in ("name", "case", "effect", "cost", "risk", "ends", "account"):
        if (SIZE if part in ("effect", "cost", "risk") else PERCENT).search(getattr(rule, part)):
            yield part


def find(world: World, name: str) -> str | None:
    """The number of a rule in force, from its number or its name."""
    name = name.lstrip("# ")
    return next((number for number, rule in world.made_rules.items()
                 if name in (number, rule["name"]) and rule["status"] == "in force"), None)  # fmt: skip


def apply(world: World, turn: Turn):
    """Add the uses of this year, apply every use that still runs, and undo what is over."""
    for label, (ruling, event) in turn.rulings.items():
        for use in ruling.uses if ruling.happens else ():
            me, part = turn.orders[label].player, world.rules["made"]["part"] if ruling.result == "part" else 1
            item = {**use.model_dump(), "rule": find(world, use.rule), "author": me, "first": world.year,
                    "change": use.change * part / _earlier(world, use), "last": world.year + use.years - 1,
                    "event": event.id}  # fmt: skip
            world.set(f"uses/{len(world.uses) + 1}", item, "a use of a rule", [event])
    now = running(world, world.year)
    for number, use in world.uses.items():
        if number in now:
            _use(world, turn, number, use)
        elif use.get("factors"):
            _undo(world, number, use)


def _earlier(world: World, use) -> int:
    """Each step that wins people back for the same government in these years does less than the one before."""
    if use.value != "against" or use.change > 0:
        return 1
    since = world.year - world.rules["made"]["again"]
    return 1 + sum(
        item["value"] == "against" and item["player"] == use.player and item["change"] < 0 and item["first"] > since
        for item in world.uses.values()
    )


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


def _use(world: World, turn: Turn, number: str, use: dict):
    me, value, change, giver = use["player"], use["value"], use["change"], use["giver"]
    if not {me, use["author"], giver or me} <= set(world.alive):
        return
    why = f"rule #{use['rule']}" if use["rule"] else "taken apart"
    event = world.record.events[use["event"] - 1]
    if use["cost"]:
        cost = growth_from(world, world.rules["sizes"][use["cost"]]["cost"])
        turn.growth[use["author"]].append((-cost, why, event))
    p = world.players[me]
    match value:
        case "warheads":
            change_weapons(world, me, change, why, event)
        case "forest" | "farmland" | "built":
            source, to = ("other", value) if change > 0 else (value, "other")
            move_land(world, me, source, to, p[value] * abs(change) / 100, why, event)
        case "against" | "force":  # their own rules bring these back with time
            world.set(f"players/{me}/{PLACES[value]}", p[PLACES[value]] * (1 + change / 100), why, [event])
        case _ if not use.get("factors"):  # the first year. The change stays until the last one
            path = PLACES[value]
            amount = p[path] * change / 100
            if giver:
                amount = min(amount, world.players[giver][path] * world.rules["made"]["most"] / 100)
            factors = {me: 1 + amount / p[path]} | ({giver: 1 - amount / world.players[giver][path]} if giver else {})
            for name, factor in factors.items():
                world.set(f"players/{name}/{path}", world.players[name][path] * factor, why, [event])
            world.set(f"uses/{number}/factors", factors, why, [event])


def _undo(world: World, number: str, use: dict):
    """A change for some years ends with them. The value is then what it would be without the rule."""
    path, why, event = PLACES[use["value"]], f"the end of rule #{use['rule']}", world.record.events[use["event"] - 1]
    for name, factor in use["factors"].items():
        world.set(f"players/{name}/{path}", world.players[name][path] / factor, why, [event])
    world.set(f"uses/{number}/factors", None, why, [event])


def _helps(use) -> bool:
    """True for a change that a government wants."""
    return use.change < 0 if use.value in ("CO2", "against") else use.change > 0


def check(world: World, me: str, use, new_rules: set[str]) -> Iterator[str]:
    """What a use of a rule cannot do, whatever the rule says. Nobody gains for free."""
    rule, names = world.rules["made"], {use.player, *([use.giver] if use.giver else [])}
    if not find(world, use.rule) and use.rule not in new_rules:
        yield f"there is no rule {use.rule!r} in force, and `rules` does not make it"
    if gone := names - set(world.alive):
        yield f"nobody is left in {', '.join(sorted(gone))}"
        return
    if use.giver and (use.value not in TRADED or use.giver == use.player or use.change <= 0):
        yield f"a `giver` is another player, and only for a gain in {', '.join(TRADED)}"
    if use.giver and use.giver != me:
        yield f"only {use.giver} itself can give something away, and this is an order of {me}"
    if use.value == "against" and use.years > 1:
        yield "a use on `against` has one year. Another year needs another order"
    if _helps(use) and not use.giver:
        most = rule["gain"].get(use.cost, 0)
        if use.value == "GDP":
            yield "a gain in GDP needs a `giver`, because no rule makes money from nothing"
        elif abs(use.change) > most:
            yield (
                f"nobody gains for free. A gain in {use.value} with no `giver` needs a `cost`: "
                f"small for {_steps(rule)} at most"
            )
    own_loss = use.player == me and use.value in ("force", *LAND) and -100 <= use.change < 0
    if abs(use.change) > rule["most"] and not own_loss:
        yield f"one use changes {use.value} by {rule['most']}% at most"


def _steps(rule: dict) -> str:
    gain = rule["gain"]
    return f"{gain['small']}%, medium for {gain['medium']}% and large for {gain['large']}%"
