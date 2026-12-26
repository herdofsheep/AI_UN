"""What a government lets its people decide: RULES.md, Rule 13."""

import pytest
from helpers import InvalidReply, invest, new_world, play_year, public

from aiun import dispatch

WAR = {"verb": "use force", "target": "Asia", "size": "large", "aims": [{"aim": "tribute"}], "words": "Pay."}


def give(world, me, over, loss=False):
    """An order under "other", and the referee says that it is a real power."""
    label = f"{me} {world.year + 1}-1"
    effect = {"kind": "power", "player": me, "over": over, "loss": loss}
    ruling = {"order": label, "happens": True, "account": "They vote.", "effects": [effect]}
    play_year(world, {me: {"actions": [{"verb": "other", "words": "The people vote."}]}}, {"rulings": [ruling]})


def test_a_real_power_wins_people_back_one_time_and_small_ones_less_each_time():
    def won(over) -> list[float]:
        world, points = new_world(), []
        for _ in range(3):
            give(world, "Europe", over)
            rows = [row for row in world.record.rows("changes") if row["reason"] == "a new power for the people"]
            rows = [row for row in rows if row["path"].endswith("against") and row["year"] == world.year]
            points += [100 * (1 - float(row["new"]) / float(row["old"])) for row in rows]
        return points

    assert won("war") == pytest.approx([5])
    assert won("local matters") == pytest.approx([2, 1, 2 / 3])


def test_people_who_vote_on_war_stop_it_if_too_many_are_against_the_government():
    for against, stopped in ((45, True), (20, False)):
        world = new_world()
        give(world, "America", "war")
        assert "The people of America vote about war, since 1998." in dispatch.registers(world, "Asia")
        world.set("players/America/against", against, "a test")
        play_year(world, {"America": {"actions": [WAR]}})
        assert bool(world.wars) != stopped
        assert ("vote against the war" in public(world, "people decide")[-1].text) == stopped


def test_people_who_vote_on_services_stop_a_cut_and_not_a_rise():
    world = new_world()
    play_year(world, {"Africa": {"actions": [invest("services", "medium")]}})
    give(world, "Africa", "services")
    for size, left in (("none", "medium"), ("small", "medium"), ("large", "large")):
        play_year(world, {"Africa": {"actions": [invest("services", size)]}})
        assert world.policies["Africa: services"]["size"] == left
        assert world.policies["Africa: services"]["status"] == "active"


def test_a_government_with_no_vote_can_start_a_war():
    world = new_world()
    world.set("players/America/against", 49, "a test")
    play_year(world, {"America": {"actions": [WAR]}})
    assert world.wars and not public(world, "people decide")


def test_to_take_a_power_back_costs_more_than_it_gave():
    world = new_world()
    with pytest.raises(InvalidReply, match="no power over war"):
        give(world, "Europe", "war", loss=True)
    world.year -= 1  # the rejected year
    give(world, "Europe", "war")
    give(world, "Europe", "war", loss=True)
    [row] = [row for row in world.record.rows("changes") if row["reason"] == "a power taken back"]
    assert float(row["new"]) / float(row["old"]) == pytest.approx(1.10)
    assert not world.powers["Europe"]
