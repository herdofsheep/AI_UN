"""How fast the people of a region grow in number. RULES.md, Rule 16.

The rate starts at the trend of 1987 to 1997. More income for the poorer half, and years of schools and
health care, make it lower. Hunger makes it lower too, but only in the next year.
"""

from math import log2

from aiun.rules.ledger import rates
from aiun.rules.people import shortage
from aiun.rules.turn import Turn
from aiun.world import World


def causes(world: World, name: str) -> dict[str, float]:
    """The points that each cause takes from the yearly rate, from the values of the last year."""
    rule, first = world.rules["births"], world.ledgers[world.setup["start_year"]][name]["poorer income"]
    richer = max(0, log2(world.value(name, "poorer income") / first))
    return {
        "income of the poorer half": -rule["income"] * richer,
        "schools and health care": -world.players[name]["schooled"],
        "hunger": -rule["hunger"] * shortage(world, name),
    }


def rate(world: World, name: str) -> float:
    """The growth of the population this year in %, before moves and deaths."""
    return max(world.rules["births"]["least"], rates(world, name)["population"] + sum(causes(world, name).values()))


def residents(world: World, name: str) -> float:
    """The people of a region this year, before moves and losses."""
    people = world.players[name]["population"]
    return people * (1 + rate(world, name) / 100) if people else 0


def grow(world: World):
    for name in world.alive:
        now, people = rate(world, name), residents(world, name)
        parts = [f"trend {rates(world, name)['population']:+g}"]
        parts += [f"{why} {points:+.2g}" for why, points in causes(world, name).items() if points]
        world.set(f"players/{name}/population_rate", now, ", ".join(parts))
        world.set(f"players/{name}/population", people, "births")


def school(world: World, turn: Turn):
    """What the services of this year do to the births of all later years. It stays when the payments end."""
    for name in world.alive:
        paid = max(0, sum(percent for percent, kind, _ in turn.received[name] if kind == "services"))
        points = world.players[name]["schooled"] + world.rules["births"]["services"] * paid
        world.set(f"players/{name}/schooled", points, "schools and health care")
