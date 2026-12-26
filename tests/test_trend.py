"""RULES.md, Rule 1: with no action and no shock, 2027 gives these values."""

import pytest
from helpers import PLAYERS, new_world, play_year

from aiun.world import rebuild

TREND = {
    "population": (775, 6_009, 1_692, 1_257),
    "GDP per person": (34_689, 8_433, 1_374, 31_064),
    "CO2": (4.82, 38.32, 2.05, 13.90),
    "food": (3_095, 3_094, 2_762, 3_431),
    "share": (9.3, 10.0, 8.6, 8.2),
    "poorer income": (6_451, 1_692, 237, 5_093),
    "rich_share": (23.4, 21.1, 23.6, 23.2),
    "rich income": (811_870, 177_653, 32_428, 722_044),
    "against": (40, 25, 39, 38),
    "rich_against": (27, 29, 54, 40),
    "pressure": (37, 26, 43, 38),
    "quality": (76, 57, 25, 76),
}


def test_a_quiet_run_follows_the_trend():
    world = new_world()
    world.set("strength", 1.65, "the middle of the range")
    for _ in range(30):
        play_year(world)
    assert world.year == 2027
    for value, expected in TREND.items():
        near = {"CO2": 0.0051, "share": 0.051, "rich_share": 0.051}.get(value, 0.51)
        assert [world.value(name, value) for name in PLAYERS] == pytest.approx(expected, abs=near), value
    for name in PLAYERS:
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
