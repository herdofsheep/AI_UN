"""Scripted players for 30 years: does war pay, for whom, and can the others hold it back? docs/DESIGN.md,
"Does it pay?"."""

from statistics import mean

import pytest
from helpers import PLAYERS, invest, new_world, play_year

from aiun.rules import war

SEEDS = range(24)
VALUES = ("GDP", "poorer income", "rich income")


def sums(seed: int, plan: list[dict], conquers: bool = False, united: bool = False) -> list[float]:
    """The VALUES of America over 30 years. It attacks each player that it can expect to beat."""
    world, me, total = new_world(chance=True, deaths=True, past=True, seed=seed), "America", [0, 0, 0]
    for year in range(30):
        orders = {name: {"actions": []} for name in PLAYERS}
        orders[me]["actions"] += plan if year == 0 else []
        mine = [item for item in war.active(world).values() if item["attacker"] == me]
        if conquers and not mine and (target := weakest(world, me)):
            aims = [{"aim": "tribute"}, {"aim": "resources"}]
            orders[me]["actions"].append(force(target, aims=aims))
        for item in mine if united else ():
            for name in world.others(me):
                if name not in item["defenders"]:
                    orders[name]["actions"].append(force(me, war=item["number"]))
                if not any(ban["author"] == name for ban in world.restrictions.values()):
                    orders[name]["actions"].append({"verb": "restrict", "target": me, "words": "No trade."})
        play_year(world, orders)
        total = [so_far + world.value(me, value) for so_far, value in zip(total, VALUES, strict=True)]
    return total


def force(target: str, **fields) -> dict:
    return {"verb": "use force", "target": target, "size": "large", "words": "War.", **fields}


def weakest(world, me: str) -> str | None:
    """The best target that pays nothing yet, if the chance to win is above 55%."""
    chances = {name: war.chance(war.power(world, me, name, name), world.players[name]["force"])
               for name in world.others(me) if not world.spoils_from(name)}  # fmt: skip
    good = {name: share * world.players[name]["gdp"] for name, share in chances.items() if share > 0.55}
    return max(good, key=good.get, default=None)


def test_conquest_pays_the_rich_and_not_the_poorer_half_until_the_others_resist_together():
    growth = [invest("growth")]
    both = [invest("reach", "medium"), *growth]
    trend = [sums(seed, []) for seed in SEEDS]

    def gains(*plan) -> list[float]:
        each = [[now / then - 1 for now, then in zip(sums(seed, *plan), trend[seed], strict=True)] for seed in SEEDS]
        return [mean(values) for values in zip(*each, strict=True)]

    peace, poorer_in_peace, rich_in_peace = gains(growth)
    conquest, poorer, rich = gains(both, True)
    resisted, *_ = gains(both, True, True)
    assert peace == pytest.approx(0.16, abs=0.01)
    assert conquest > 1.4 * peace and resisted < peace
    assert rich > 4 * rich_in_peace and poorer < poorer_in_peace
