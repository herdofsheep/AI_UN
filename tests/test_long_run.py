"""Thirty years in which every player does anything that the rules permit."""

import json
from math import fsum, isclose

import pytest
from anybody import Anybody
from helpers import PLAYERS, ROOT, found, new_run

from aiun.run import Run
from aiun.world import LAND, rebuild

RATES = {"Europe": 0.20, "Asia": 1.73, "Africa": 2.66, "America": 1.51}


@pytest.fixture(scope="module", params=[(5, 0), (2, 0), (8, 0.04)], ids=["one", "two", "with attacks"])
def run(request, tmp_path_factory) -> Run:
    seed, attacks = request.param
    folder, history = tmp_path_factory.mktemp("long"), str(ROOT / "history")
    run = new_run(folder, rules={"chance": True}, seed=seed, years=30, history=history,
                  goals={"way": "chosen"})  # fmt: skip
    run.calls.adapters = dict.fromkeys(("player", "referee"), Anybody(run, seed, attacks))
    run.play()
    return run


def test_the_long_run_is_complete_and_a_replay_gives_it_again(run):
    assert run.record.finished and run.world.year == 2027
    again = Run(run.folder, {})
    again.play()
    assert again.world.ledgers == run.world.ledgers
    assert again.world.state == run.world.state
    assert again.record.events == run.record.events


def test_the_record_gives_every_state(run):
    years = rebuild(run.record.rows("changes"))
    assert years[2027] == run.world.state
    assert list(years) == list(range(1997, 2028))


def test_the_land_is_always_100_percent_and_no_number_is_below_zero(run):
    for state in rebuild(run.record.rows("changes")).values():
        for name in PLAYERS:
            p = state["players"][name]
            assert isclose(sum(p[land] for land in LAND), 100, abs_tol=1e-9)
            assert all(p[key] >= -1e-12 for key in (*LAND, "population", "gdp", "energy", "co2", "warheads"))
            assert p["lost_land"] <= p["other"] + 1e-9
            assert 0 < p["share"] < 50 and 0 < p["rich_share"] < 100 - p["share"]
            assert 0 <= p["against"] <= 100 and 0 <= p["rich_against"] <= 100
            if p["population"]:
                assert 0 <= p["food"] <= run.world.rules["food"]["most"]
            else:
                assert p["food"] is None
            residents = fsum(group["size"] for group in state["groups"].values() if group["at"] == name)
            assert residents <= p["population"] + 1e-9
        assert all(group["size"] >= 0 for group in state["groups"].values())


def test_only_births_and_deaths_change_the_number_of_people(run):
    years = rebuild(run.record.rows("changes"))
    dead = {year: fsum(p["deaths"] for p in state["players"].values()) for year, state in years.items()}
    people = [row for row in run.record.rows("changes") if row["path"].endswith("/population")]
    grown = [row for row in people if row["reason"] == "trend"]
    for row in grown:
        rate = RATES[row["path"].split("/")[1]] / 100
        assert isclose(float(row["new"]), float(row["old"]) * (1 + rate), rel_tol=1e-9)
    for year in range(1998, 2028):
        before, now = (fsum(years[y]["players"][name]["population"] for name in PLAYERS) for y in (year - 1, year))
        born = fsum(float(row["new"]) - float(row["old"]) for row in grown if row["year"] == year)
        assert isclose(now, before + born - dead[year], rel_tol=1e-9, abs_tol=0.02)  # also the last 10,000 of a region


def test_every_clash_and_war_leads_back_to_orders(run):
    events = run.record.events
    for event in found(run, "clash") + found(run, "war"):
        starts = "clash over" in event.text or "are at war" in event.text or "joins the war" in event.text
        causes = {events[number - 1].kind for number in event.because}
        assert causes <= {"ruling", "nuclear attack"} and (causes or not starts)


def test_the_script_exercises_all_verbs_and_the_expected_events(run):
    verbs = {event.data["form"]["verb"] for event in found(run, "order")}
    assert len(verbs) == 11
    kinds = {event.kind for event in run.record.events}
    expected = {
        "agreement", "answer", "breach", "clash", "climate event", "declaration", "delivery", "displaced", "entry",
        "leaving", "move", "offer", "policy", "promise", "request", "resolution", "restriction lifted", "vote", "war",
        "war inside", "withdrawal", "work", "chronicle", "objection", "mismatch", "absent", "reading", "deaths",
        "policy ended", "rule", "spoils", "past", "position", "people", "rich", "economy", "fall", "goals", "demands",
        "debt", "homes", "camps",
    }  # fmt: skip
    assert expected <= kinds
    assert ("nuclear attack" in kinds) == (run.world.setup["seed"] == 8)
    data = json.dumps([event.data for event in run.record.events])
    assert "NaN" not in data and "Infinity" not in data
