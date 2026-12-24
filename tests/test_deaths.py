"""The dead of each year: RULES.md, Rule 10."""

import pytest
from helpers import new_world, play_year, public
from test_war import attack


def dead(world, name) -> float:
    return world.players[name]["deaths"]


def test_a_quiet_year_has_no_deaths_where_food_is_enough():
    world = new_world(deaths=True)
    play_year(world)
    assert dead(world, "Europe") == dead(world, "Asia") == dead(world, "America") == 0


def test_a_war_kills_people_where_it_happens_and_soldiers_who_are_sent():
    world, quiet = new_world(deaths=True), new_world(deaths=True)
    play_year(world, {"America": {"actions": [attack("Asia")]}}), play_year(quiet)
    people = {name: world.setup["players"][name]["population"] * (1 + rate / 100) for name, rate in
              (("Asia", 1.73), ("America", 1.51))}  # fmt: skip
    assert dead(world, "Asia") >= people["Asia"] * 0.003
    assert dead(world, "America") == pytest.approx(people["America"] * 0.0002)
    lost = quiet.players["Asia"]["population"] - world.players["Asia"]["population"]
    assert lost == pytest.approx(dead(world, "Asia"))
    event = next(event for event in public(world, "deaths") if event.data["player"] == "Asia")
    assert "war of America against Asia" in event.text and event.because


def test_people_die_of_hunger_and_with_no_home():
    world = new_world(deaths=True)
    world.set("players/Africa/food_total", world.players["Africa"]["food_total"] * 0.8, "a test")
    for _ in range(2):
        play_year(world)
    text = " ".join(event.text for event in public(world, "deaths"))
    assert "hunger" in text and "no place to live" in text


def test_the_survivors_have_as_much_food_and_gdp_each_as_before():
    world, quiet = new_world(deaths=True), new_world()
    for game in (world, quiet):
        game.set("players/Africa/food_total", game.players["Africa"]["food_total"] * 0.8, "a test")
        play_year(game)
    assert dead(world, "Africa") > 0
    assert world.value("Africa", "GDP per person") == pytest.approx(quiet.value("Africa", "GDP per person"), rel=1e-6)
    food = [game.players["Africa"]["food_total"] / game.players["Africa"]["population"] for game in (world, quiet)]
    assert food[0] == pytest.approx(food[1], rel=1e-6)
