"""Part 4 of the ruleset: with no action and no shock, 2027 gives these values."""

import pytest
from helpers import new_world, play_year

from aiun.world import rebuild

TREND = {  # population (million), GDP per person (US$), CO2 (Gt), food (kcal)
    "Europe": (775, 34_689, 4.82, 3_095),
    "Asia": (6_009, 8_433, 38.32, 3_094),
    "Africa": (1_692, 1_374, 2.05, 2_762),
    "America": (1_257, 31_064, 13.90, 3_431),
}


def test_a_quiet_run_follows_the_trend():
    world = new_world()
    world.set("strength", 1.65, "the middle of the range")
    for _ in range(30):
        play_year(world)
    assert world.year == 2027
    for name, (population, per_person, co2, food) in TREND.items():
        assert world.value(name, "population") == pytest.approx(population, abs=0.51)
        assert world.value(name, "GDP per person") == pytest.approx(per_person, abs=0.51)
        assert world.value(name, "CO2") == pytest.approx(co2, abs=0.0051)
        assert world.value(name, "food") == pytest.approx(food, abs=0.51)
        assert sum(world.players[name][land] for land in ("forest", "farmland", "built", "other")) == pytest.approx(100)
    assert sum(p["co2"] for p in world.players.values()) + world.rest_co2 == pytest.approx(61.7, abs=0.05)
    assert world.warming == pytest.approx(0.53, abs=0.0051)


def test_the_record_alone_gives_the_state_of_each_year():
    world = new_world(chance=True)
    for _ in range(30):
        play_year(world)
    years = rebuild(world.record.rows("changes"))
    assert years[2027] == world.state
    assert years[1997]["players"]["Africa"]["population"] == 770
    assert list(years) == list(range(1997, 2028))
