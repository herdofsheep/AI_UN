"""The growth of the population: RULES.md, Rule 16."""

import pytest
from helpers import PLAYERS, invest, new_world, play_year


def growth(world) -> list[float]:
    return [world.value(name, "population growth") for name in PLAYERS]


def test_the_first_year_has_the_rate_of_the_trend():
    world = new_world()
    play_year(world)
    assert growth(world) == [world.setup["players"][name]["rates"]["population"] for name in PLAYERS]
    assert world.players["Africa"]["population"] == pytest.approx(770 * 1.0266)


def test_a_poorer_half_with_twice_the_income_has_fewer_children_and_a_loss_changes_nothing():
    world = new_world()
    world.set("players/Asia/share", 2 * world.players["Asia"]["share"], "a test")
    world.set("players/Africa/share", world.players["Africa"]["share"] / 2, "a test")
    play_year(world)
    assert world.value("Asia", "population growth") == pytest.approx(1.73 - 0.4)
    assert world.value("Africa", "population growth") == 2.66


def test_schools_lower_the_births_of_later_years_and_this_stays():
    world, quiet = new_world(), new_world()
    for game in (world, quiet):
        game.rules["births"]["income"] = 0
    play_year(world, {"Africa": {"actions": [invest("services")]}}), play_year(quiet)
    assert growth(world) == growth(quiet)  # the first school year has no effect yet
    play_year(world), play_year(quiet)
    assert growth(world)[2] == pytest.approx(2.66 - 0.02)
    play_year(world, {"Africa": {"actions": [invest("services", "none")]}})
    after = growth(world)[2]
    play_year(world)
    assert growth(world)[2] == pytest.approx(after) and after == pytest.approx(2.66 - 0.04)


def test_hunger_lowers_the_births_of_the_next_year_only():
    world = new_world()
    world.rules["births"]["income"] = 0
    full = world.players["Africa"]["food"]
    world.set("players/Africa/food", full - 200, "a test")
    play_year(world)
    assert growth(world)[2] == pytest.approx(2.66 - 0.4)
    play_year(world)
    assert growth(world)[2] == pytest.approx(2.66)


def test_the_growth_has_a_lowest_value_and_the_record_names_each_cause():
    world = new_world()
    world.set("players/Europe/schooled", 5, "a test")
    play_year(world)
    assert world.value("Europe", "population growth") == -0.5
    [*_, row] = [row for row in world.record.rows("changes") if row["path"] == "players/Europe/population_rate"]
    assert row["reason"] == "trend +0.2, schools and health care -5"
