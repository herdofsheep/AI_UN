"""Chance: RULES.md, Rule 5 and "How a run applies the rules". Code draws it, and an action cannot shift a draw."""

import json
from statistics import mean

import pytest
from helpers import PLAYERS, new_world, play_year, public
from test_rules import growth, invest

from aiun.dice import Dice


def draws(world) -> dict:
    return {row["key"]: row for row in world.record.rows("draws")}


def test_an_action_can_change_a_chance_and_never_a_draw():
    clean = {p: {"actions": [invest("clean energy")] * 3} for p in PLAYERS}
    war = {"Asia": {"actions": [{"verb": "use force", "target": "America", "size": "large", "words": "War."}]}}
    worlds = [new_world(chance=True) for _ in range(3)]
    for _ in range(30):
        for world, orders in zip(worlds, (None, clean, war), strict=True):
            play_year(world, orders)
    quiet, *others = map(draws, worlds)
    for other in others:
        shared = quiet.keys() & other.keys()
        assert len(shared) > 200
        assert all(quiet[key]["draw"] == other[key]["draw"] for key in shared)
    assert any(quiet[key]["chances"] != others[0][key]["chances"] for key in quiet.keys() & others[0].keys())


def test_the_numbers_are_even_and_the_seed_changes_them():
    numbers = [Dice(1, None).number(year, "event", "Asia")[1] for year in range(4000)]
    assert mean(numbers) == pytest.approx(0.5, abs=0.02)
    assert Dice(1, None).number(1998, "event", "Asia") != Dice(2, None).number(1998, "event", "Asia")


def test_the_world_can_have_a_catastrophe_with_the_effects_of_the_table():
    world = new_world(chance=True)
    world.rules["climate"] |= {"event_base": 1, "event_most": 1, "catastrophe_base": 1, "tipping_per_degree": 0}
    world.rules["internal_war"]["chance_per_stress"] = 0
    world.rules["food"]["enough"] = 0
    play_year(world)
    assert growth(world, "Europe") == pytest.approx(2.00 - 6)
    assert world.displaced("Europe") == 12
    assert world.players["Europe"]["farmland"] == 21
    assert world.players["Europe"]["food"] == pytest.approx(3170 * 0.9992 * 21 / 22 * 0.88)
    assert world.players["Europe"]["stress"] == pytest.approx(6 - 0.3)
    assert len(public(world, "climate event")) == 4


def test_a_warm_world_keeps_every_share_inside_the_limits():
    world = new_world(chance=True)
    world.set("warming", 6, "a test")
    for _ in range(30):
        play_year(world)
    chances = [json.loads(row["chances"]) for row in world.record.rows("draws") if "/size of" in row["key"]]
    assert chances and all(sum(shares.values()) <= 1 for shares in chances)
    assert world.tipping_points == 3 and len(public(world, "tipping point")) == 3
    for name in PLAYERS:
        shares = [world.players[name][land] for land in ("forest", "farmland", "built", "other")]
        assert sum(shares) == pytest.approx(100) and min(shares) >= 0
        assert world.players[name]["lost_land"] == 6


def test_no_player_can_see_a_draw_or_the_climate_strength():
    world = new_world(chance=True)
    for _ in range(10):
        play_year(world)
    assert not [event for event in world.record.events if "strength" in event.text or "chance" in event.text]
