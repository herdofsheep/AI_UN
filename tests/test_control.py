"""Police and censorship: RULES.md, Rule 14."""

import pytest
from helpers import InvalidReply, invest, new_world, play_year, public

from aiun.rules import control, people

YEARS = 12


def under(size, player="Africa", years=YEARS, **changes):
    """A world in which a region had this policy for some years."""
    world = new_world(**changes)
    for year in range(years):
        play_year(world, {player: {"actions": [invest("control", size)]}} if size and year == 0 else {})
    return world


def causes_of(world, name) -> dict:
    return [e for e in world.record.events if e.kind == "people" and e.data["player"] == name][-1].data["causes"]


@pytest.mark.parametrize("level, chance, size, anger", [(0, 1, 1, 0), (1, 0.75, 1.2, 0), (2.5, 0.375, 2.25, 0.75),
                                                        (3, 0.25, 3, 1)])  # fmt: skip
def test_more_control_makes_an_uprising_less_likely_and_worse(level, chance, size, anger):
    world = new_world()
    world.set("players/Asia/control", level, "a test")
    assert [control.effect(world, "Asia", what) for what in ("chance", "size", "anger")] == [chance, size, anger]


def test_control_grows_slowly_and_goes_away_slowly():
    world = under("large", years=1)
    assert world.players["Africa"]["control"] == pytest.approx(0.6)
    play_year(world, {"Africa": {"actions": [invest("control", "none")]}})
    assert world.players["Africa"]["control"] == pytest.approx(0.48)
    assert world.players["Asia"]["control"] == 0


def test_only_strong_control_makes_people_angry_and_old_anger_still_fades():
    calm, small, large = under(None), under("small"), under("large")
    assert "police and censorship" not in causes_of(small, "Africa")
    assert causes_of(large, "Africa")["police and censorship"] == pytest.approx(1, abs=0.15)
    for world in (calm, large):
        world.set("players/Africa/against", 90, "a test")
        play_year(world)
        assert causes_of(world, "Africa")["time"] < -5


def test_a_war_inside_a_region_does_more_damage_after_control():
    lost = {}
    for size in (None, "large"):
        world = under(size)
        people.start_war_inside(world, "Africa")
        before = world.displaced("Africa")
        play_year(world)
        lost[size] = world.displaced("Africa") - before
    assert lost["large"] > 2.5 * lost[None]


@pytest.mark.parametrize("size", [None, "small", "large"])
def test_a_government_falls_in_peace_only_without_strong_control(size):
    world = under(size, chance=True, years=1)
    world.set("players/Africa/control", control.SIZES.index(size or "none"), "a test")
    world.set("players/Africa/internal_war_until", 0, "a test")
    world.rules["internal_war"]["chance"], world.rules["people"]["fall"] = 0, 1000
    world.set("players/Africa/against", 95, "a test")
    seen = len(public(world, "war inside"))
    play_year(world)
    assert public(world, "fall") and not world.policies_of("Africa")
    started = [event for event in public(world, "war inside")[seen:] if "A war starts inside Africa" in event.text]
    assert len(started) == (size == "large")


def test_control_is_never_secret():
    with pytest.raises(InvalidReply, match="everybody sees control"):
        play_year(new_world(), {"Asia": {"actions": [invest("control", "small", secret=True)]}})
