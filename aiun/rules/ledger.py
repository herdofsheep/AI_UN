"""Population, land, food, GDP and who gets it, energy and CO2. RULES.md, Rules 1 and 8."""

from aiun.rules.turn import Turn
from aiun.world import SIZE, World

GOALS = {  # goal: rate, sign
    "growth": ("growth", 1),
    "efficiency": ("energy", -1),
    "clean energy": ("carbon", -1),
}


def rates(world: World, player: str) -> dict:
    initial = world.setup["players"][player]["rates"]
    # Only the four-country scenario has a transition away from the pre-1998 shocks.
    transition = world.setup["world"].get("transition")
    if not transition:
        return initial
    elapsed = max(0, world.year - world.setup["start_year"] - 1)
    share = min(1, elapsed / transition["years"])
    return initial | {k: initial[k] + (target - initial[k]) * share for k, target in transition["targets"].items()}


# ---------------------------------------------------------------- effects on a rate


def add_effect(world: World, player: str, goal: str, size: str, years: int, what: str, event, loss=False, part=1.0):
    """What an investment, a project, aid or an act does: a small, medium or large change of one rate.

    `part` is below 1 if it works only in part."""
    rate, sign = GOALS[goal]
    points = world.rules["sizes"][size]["change"] * (-sign if loss else sign) * part
    change_rate(world, player, rate, points, years, what, event)


def change_rate(world: World, player: str, rate: str, points: float, years: int, what: str, event):
    """Change one rate for some years, from the next year on."""
    effect = {"player": player, "rate": rate, "points": points, "first": world.year + 1, "last": world.year + years,
              "what": what, "event": event.id}  # fmt: skip
    world.set(f"effects/{len(world.effects) + 1}", effect, what, [event])


def growth_from(world: World, percent: float) -> float:
    """The points of growth that money brings or costs. The money is in % of the GDP of the player."""
    return percent * world.rules["money"]["growth"]


def for_other(world: World, percent: float, giver: str, receiver: str) -> float:
    """The same money, in % of the GDP of another player."""
    income = world.players[receiver]["gdp"]
    return percent * world.players[giver]["gdp"] / income if income else 0


def _active(world: World, player: str, rate: str) -> list[dict]:
    """The effects on one rate in this year."""
    return [
        effect
        for effect in world.effects.values()
        if (effect["player"], effect["rate"]) == (player, rate) and effect["first"] <= world.year <= effect["last"]
    ]


def change_in_rate(world: World, player: str, rate: str) -> float:
    """The sum of all effects on one rate this year, inside its limits."""
    points = sum(effect["points"] for effect in _active(world, player, rate))
    if rate == "growth":
        trade = world.rules["trade"]  # each value is for a partner that makes the whole GDP of the world
        for item in world.in_force("trade agreement", player).values():
            points += trade["agreement"] * sum(world.part_of_world(p) for p in item["parties"] if p != player)
        for item in world.restrictions_in_force().values():
            points -= trade["target"] * world.part_of_world(item["author"]) * (item["target"] == player)
            points -= trade["sender"] * world.part_of_world(item["target"]) * (item["author"] == player)
    low, high = world.rules["limits"][rate]
    return max(low, min(high, points))


# ---------------------------------------------------------------- land


def move_land(world: World, player: str, source: str, to: str, points: float, reason: str, event, for_ever=False):
    """Change up to `points` % of all land from one type to another. Give back the part that changed."""
    p = world.players[player]
    free = p["other"] - p["lost_land"] if source == "other" else p[source]
    points = max(0, min(points, free))
    if points:
        world.set(f"players/{player}/{source}", p[source] - points, reason, [event])
        world.set(f"players/{player}/{to}", p[to] + points, reason, [event])
        if for_ever:  # no investment can win this land back
            world.set(f"players/{player}/lost_land", p["lost_land"] + points, reason, [event])
    return points


def lose_land(world: World, player: str, points: float, reason: str, event, for_ever=False):
    """Land becomes desert or sea: first farmland, then forest, then built land."""
    for land in ("farmland", "forest", "built"):
        points -= move_land(world, player, land, "other", points, reason, event, for_ever)


# ---------------------------------------------------------------- the year


def residents(world: World, player: str) -> float:
    """The people of a region this year, before moves and losses."""
    return world.players[player]["population"] * (1 + rates(world, player)["population"] / 100)


def grow_population(world: World):
    for name in world.alive:
        world.set(f"players/{name}/population", residents(world, name), "trend")


def supply_food(world: World, turn: Turn) -> dict[str, float]:
    """The food of each region this year, in billion kcal per day, after losses, trade and aid."""
    supply = {}
    for name in world.alive:
        p, rate = world.players[name], rates(world, name)
        total = p["food_total"] * (1 + rate["population"] / 100) * (1 + rate["food"] / 100)
        world.set(f"players/{name}/food_total", total, "trend")
        lost = min(100, sum(percent for percent, _, _ in turn.food_lost[name]))
        supply[name] = total * p["farmland"] / world.setup["players"][name]["farmland"] * (1 - lost / 100)
    before = dict(supply)
    for sender, receiver, percent, _ in turn.transfers:
        if sender in supply and receiver in supply:
            supply[sender] -= before[sender] * percent / 100
            supply[receiver] += before[sender] * percent / 100
    return supply


def share_food(world: World, turn: Turn, supply: dict[str, float]):
    """Divide the food by the people who are there after the moves. What they cannot use goes off."""
    most = world.rules["food"]["most"]
    for name, p in world.players.items():
        if not p["population"]:
            world.set(f"players/{name}/food", None, "no people")
            continue
        parts = [f"{why} −{percent:g}%" for percent, why, _ in turn.food_lost[name]]
        parts += [f"to {receiver} −{percent:g}%" for sender, receiver, percent, _ in turn.transfers if sender == name]
        parts += [f"from {sender}" for sender, receiver, _, _ in turn.transfers if receiver == name]
        events = [event for _, _, event in turn.food_lost[name]]
        events += [event for sender, receiver, _, event in turn.transfers if name in (sender, receiver)]
        food = supply[name] * 1000 / p["population"]
        parts += [f"all above {most:,} kcal goes off"] * (food > most)
        world.set(f"players/{name}/food", min(food, most), ", ".join(["trend", *parts]), events)


def close(world: World, turn: Turn):
    """GDP, energy, CO2 and the temperature at the end of the year."""
    total = world.rest_co2 * (1 + world.setup["world"]["rest_co2_rate"] / 100)
    world.set("rest_co2", total, "trend")
    for name, p in world.players.items():
        if not p["gdp"]:
            continue
        if p["population"]:
            rate, change = rates(world, name), change_in_rate(world, name, "growth")
            growth = rate["growth"] + change + sum(points for points, _, _ in turn.growth[name])
            gdp = p["gdp"] * (1 + rate["population"] / 100) * (1 + growth / 100) * (1 - turn.gdp_lost[name] / 100)
            parts = [f"trend {rate['growth']:+g}", f"agreements and investments {change:+.2f}"]
            parts += [f"{why} {points:+g}" for points, why, _ in turn.growth[name]]
            parts += [f"deaths and attacks −{turn.gdp_lost[name]:.2g}% of GDP"] * (turn.gdp_lost[name] > 0)
            reason, events = "growth: " + ", ".join(parts), [event for _, _, event in turn.growth[name] if event]
            energy, co2 = energy_and_co2(world, name, gdp)
            divide_income(world, turn, name)
        else:
            gdp = energy = co2 = 0
            reason, events = "no people", []
        world.set(f"players/{name}/gdp", gdp, reason, events)
        world.set(f"players/{name}/energy", energy, "GDP and energy per GDP")
        world.set(f"players/{name}/co2", co2, "energy and CO2 per energy")
        if p["population"]:
            world.tell("economy", _in_words(world, turn, name), [name])
        total += co2
    world.set("warming", world.warming + world.strength * total * 12 / 44 / 1000, "world CO2 of this year")


def divide_income(world: World, turn: Turn, name: str):
    """The shares of the rich and of the poorer half: the trend, and who gets the money of the year.

    Everybody pays by income, and that changes no share. The rules say who gets each kind of money."""
    receivers, events = world.rules["receivers"], [event for _, _, event in turn.received[name]]
    for who in SIZE:
        share = world.players[name][who] * (1 + rates(world, name)[who] / 100)
        for percent, kind, _ in turn.received[name]:
            share += growth_from(world, percent) * (receivers[kind][who] - share) / 100
        world.set(f"players/{name}/{who}", share, "trend, and who gets the money", events)


def _in_words(world: World, turn: Turn, me: str) -> str:
    """How the income of a region changed, and the causes that its own government can know."""
    known = {event.id for event in world.record.view(me)}
    causes = [(points, why) for points, why, event in turn.growth[me] if event is None or event.id in known]
    causes += [(item["points"], item["what"]) for item in _active(world, me, "growth") if item["event"] in known]
    causes += [(1, f"trade agreement #{number}") for number in world.in_force("trade agreement", me)]
    causes += [(-1, f"restriction #{number}") for number, item in world.restrictions_in_force().items()
               if me in (item["author"], item["target"])]  # fmt: skip
    causes += [(-1, "nuclear attack")] * bool(turn.killed[me])
    causes += [(-1, "newcomers")] * (turn.newcomers[me] > world.players[me]["population"] / 1000)
    up, down = ("; ".join(dict.fromkeys(why for points, why in causes if points * sign > 0)) for sign in (1, -1))
    then, now = world.ledgers[max(world.ledgers)][me]["GDP per person"], world.value(me, "GDP per person")
    text = f"The GDP per person of {me} changed by {round(100 * (now / then - 1), 1) + 0:+.1f}%."
    return text + (f" Up because of: {up}." if up else "") + (f" Down because of: {down}." if down else "")


def energy_and_co2(world: World, player: str, gdp: float) -> tuple[float, float]:
    """The energy part of the ledger. An energy model can take its place later: GDP in, energy and CO2 out."""
    p, rate = world.players[player], rates(world, player)
    per_gdp = p["energy"] / p["gdp"] * (1 + (rate["energy"] + change_in_rate(world, player, "energy")) / 100)
    per_energy = p["co2"] / p["energy"] * (1 + (rate["carbon"] + change_in_rate(world, player, "carbon")) / 100)
    return gdp * per_gdp, gdp * per_gdp * per_energy


def change_weapons(world: World, player: str, count: int, why: str, event):
    """More or fewer nuclear weapons. After a secret order, only those who noticed it know the new number."""
    p, stock = world.players[player], "warheads" if event.public else "secret_warheads"
    most = world.warheads(player, player)
    count = max(count, -(min(most, p["warheads"]) if event.public else most))
    world.set(f"players/{player}/{stock}", p[stock] + count, why, [event])
    if not event.public:
        batch = {"count": count, "readers": list(event.readers)}
        world.set(f"players/{player}/secret_known_by", [*p["secret_known_by"], batch], why, [event])
