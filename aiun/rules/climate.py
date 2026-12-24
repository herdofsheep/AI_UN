"""Climate events and tipping points. RULES.md, Rule 5.

Code draws the events before the referee's call, from the temperature of last year. The
referee says what each event is and cannot change its size.
"""

from aiun.rules import people
from aiun.rules.ledger import lose_land
from aiun.rules.turn import Turn
from aiun.world import World

TIPPING_POINTS = ("the ice sheets", "the rain belts", "the forests")


def next_tipping_point(world: World) -> str:
    return TIPPING_POINTS[world.tipping_points % len(TIPPING_POINTS)]


def draw(world: World, turn: Turn):
    if not world.rules["chance"]:
        return
    rule, warming, year = world.rules["climate"], world.warming, world.year
    if world.tipping_points < rule["tipping_most"]:
        turn.tipping = world.dice.happens(year, "tipping point", "world", rule["tipping_per_degree"] * warming)
    points = world.tipping_points + turn.tipping
    chance = rule["event_base"] + rule["event_per_degree"] * warming + rule["event_per_tipping_point"] * points
    catastrophe = min(1, rule["catastrophe_base"] + rule["catastrophe_per_degree"] * warming)
    major = min(1 - catastrophe, rule["major_base"] + rule["major_per_degree"] * warming)
    for name in world.alive:
        if world.dice.happens(year, "climate event", name, min(rule["event_most"], chance)):
            sizes = {"catastrophe": catastrophe, "major": major}
            turn.weather[name] = world.dice.pick(year, "size of the climate event", name, sizes, "minor")


def strike(world: World, turn: Turn):
    """Apply the events of this year once."""
    rule, accounts = world.rules["climate"], turn.decision.weather
    if turn.tipping:
        what = f"Tipping point: {next_tipping_point(world)}"
        event = world.tell("tipping point", f"{what}. {accounts['world']}")
        world.set("tipping_points", world.tipping_points + 1, what, [event])
        for name in world.players:
            lose_land(world, name, rule["tipping_land"], what, event, for_ever=True)
    for name, size in turn.weather.items():
        loss, what = rule[size], "catastrophe" if size == "catastrophe" else f"{size} climate event"
        event = world.tell("climate event", f"{what.capitalize()} in {name}. {accounts[name]}", player=name, size=size)
        turn.growth[name].append((-loss["growth"], what, event))
        turn.food_lost[name].append((loss["food"], what, event))
        world.set(f"players/{name}/stress", world.players[name]["stress"] + loss["stress"], what, [event])
        lose_land(world, name, loss["land"], what, event)
        people.displace(world, name, loss["displaced"], what, event)
        turn.deaths[name].append((loss["dead"], what, event))
