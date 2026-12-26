"""Camps and homes for displaced people: RULES.md, Rule 8."""

import pytest
from helpers import InvalidReply, growth, invest, play_year, public
from test_people import with_group

from aiun import dispatch


def test_a_camp_costs_the_same_in_every_year_and_ends_with_the_payments():
    world, number = with_group(2.0)
    play_year(world, {"Africa": {"actions": [invest("camps", "small")]}})
    for _ in range(9):
        play_year(world)
        assert growth(world, "Africa") == pytest.approx(-0.22 - 0.1)
    group = world.groups[number]
    assert group["camp"] == world.in_camps("Africa") == 2 and group["camp_since"] == 1998 and group["needs_place"]
    assert "still wait for a place, in a camp since 1998" in dispatch.groups(world)
    play_year(world, {"Africa": {"actions": [invest("camps", "none")]}})
    assert world.in_camps("Africa") == 0 and world.displaced("Africa") == 2
    assert "Nobody now lives in camps in Africa" in public(world, "camps")[-1].text


def test_another_player_can_pay_for_camps():
    world, _ = with_group(2.0)
    aid = {"verb": "aid", "to": "Africa", "gift": "camps", "size": "small", "words": "w"}
    play_year(world, {"Europe": {"actions": [aid]}})
    assert world.in_camps("Africa") == 2
    assert growth(world, "Europe") == pytest.approx(2 - 0.1) and growth(world, "Africa") == pytest.approx(-0.22)
    with pytest.raises(InvalidReply, match="public policy that goes on"):
        play_year(world, {"Asia": {"actions": [aid | {"once": True}]}})


def test_few_people_die_in_a_camp_and_people_with_no_place_come_first_when_it_is_too_small():
    (alone, _), (camp, _) = with_group(10, deaths=True), with_group(10, deaths=True)
    play_year(alone)
    play_year(camp, {"Africa": {"actions": [invest("camps", "medium")]}})
    assert camp.in_camps("Africa") == pytest.approx(6 * 0.999)
    assert alone.displaced("Africa") == pytest.approx(9.9)
    assert camp.displaced("Africa") == pytest.approx(4 * 0.99 + 6 * 0.999)
    assert camp.players["Africa"]["against"] < alone.players["Africa"]["against"]


def test_a_home_costs_more_and_gives_work_after_some_years_but_the_locals_do_not_like_it():
    (world, _), (quiet, _) = with_group(1.0), with_group(1.0)
    play_year(world, {"Africa": {"actions": [invest("homes", "large")]}})
    play_year(quiet)
    assert world.displaced("Africa") == pytest.approx(0.2)
    causes = public(world, "homes")[0], [e for e in world.record.events if e.kind == "people"]
    [africa] = [e for e in causes[1] if e.data["player"] == "Africa"]
    assert africa.data["causes"]["homes for displaced people"] == pytest.approx(
        4 * 80 / world.players["Africa"]["population"]
    )
    assert "0.8 million" in causes[0].text or "800,000" in causes[0].text
    play_year(world)
    assert world.displaced("Africa") == 0 and not world.policies_of("Africa")  # nobody waits, so the policy ends
    for _ in range(3):
        play_year(world)
    assert growth(world, "Africa") > -0.22
    assert sum(group["size"] for group in world.groups.values()) == pytest.approx(1)


def test_some_people_find_a_home_alone_but_only_in_their_own_region():
    (world, number), (camp, _) = with_group(10), with_group(10)
    for each in (world, camp):
        each.rules["homes"]["alone"] = 5
    play_year(world)
    play_year(camp, {"Africa": {"actions": [invest("camps", "medium")]}})
    assert world.displaced("Africa") == camp.displaced("Africa") == pytest.approx(9.5)
    assert camp.in_camps("Africa") == pytest.approx(6 * 0.95)
    assert world.players["Africa"]["population"] == pytest.approx(770 * 1.0266)  # nobody goes away
    world.set(f"groups/{number}/at", "Europe", "a test")
    play_year(world)
    assert world.displaced("Europe") == pytest.approx(9.5)


def test_a_group_that_wants_to_go_home_waits_and_a_camp_keeps_its_years():
    world, number = with_group(1.0, wants="to return")
    play_year(world, {"Africa": {"actions": [invest("homes", "large"), invest("camps", "small")]}})
    assert world.displaced("Africa") == 1 and world.in_camps("Africa") == 1
    world.set(f"groups/{number}/wants", "to stay", "a test")
    play_year(world), play_year(world)
    assert "after 1 years in a camp" in public(world, "homes")[0].text
