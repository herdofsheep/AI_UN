"""The four governments, their evidence and the part of the world without a player."""

import shutil
import tomllib
from collections import Counter
from pathlib import Path

import pytest
import queries as q
from helpers import ROOT, call, facts, found, played

from aiun import history, setup
from aiun.rules import ledger
from aiun.run import Run

FIRST = ROOT / "experiments" / "first.toml"
PLAYERS = {"USA", "China", "Russia", "Europe"}


def test_scope_and_totals():
    settings = setup.read(FIRST)
    players, world = settings["players"], settings["world"]
    assert set(players) == PLAYERS
    assert Path(settings["history"]) == ROOT / "history_four"
    assert len(world["pairs"]) == 6 and not world["debts"]
    assert world["rest_co2"] + sum(p["co2"] for p in players.values()) == pytest.approx(24.431874)
    assert world["rest_population"] + sum(p["population"] for p in players.values()) == pytest.approx(5924.787819)
    assert players["Europe"]["gdp"] + players["Russia"]["gdp"] == pytest.approx(13.9815683)
    assert players["Europe"]["warheads"] == 653 and players["Russia"]["warheads"] == 15442
    # Constant 2015 USD and people in 1989 and 1997. The Russian GDP series starts in 1989.
    ratio = (704127280752.364 / 147853769) / (1197410924013.66 / 148281862)
    assert players["Russia"]["rates"]["growth"] == pytest.approx(100 * (ratio ** (1 / 8) - 1))


def test_history_and_evidence():
    past = history.read(ROOT / "history_four", setup.read(FIRST))
    assert set(past.diaries) == PLAYERS
    pages = tomllib.loads((ROOT / "library" / "pages.toml").read_text())
    titles = {page for group in pages.values() if isinstance(group, dict) for page in group}
    assert len({case.title for case in past.cases}) == len(past.cases)
    for me, entries in past.diaries.items():
        assert len(entries) == len({e.about for e in entries}) == 23
        assert [e.year for e in entries] == sorted(e.year for e in entries)
        assert all(e.source and e.year <= 1997 for e in entries)
        assert {page for e in entries for page in e.source.split("; ")} <= titles
        mine = [g for g in past.goals if g.player == me]
        assert Counter(g.origin for g in mine) == {"history": 8, "survey": 5}
        assert all("catalog.ihsn.org" in g.source for g in mine if g.origin == "survey")


def test_one_year_and_replay(tmp_path):
    run = played(tmp_path, "four")
    saved = q.SavedRun(run.folder)
    assert saved.years == [1998] and not found(run, "absent")
    assert {row["actor"] for row in saved.calls} == PLAYERS | {"referee"}
    assert all("Rest of World" in row["system"] for row in saved.calls)
    assert set(q.trend(saved)[1998].players) == PLAYERS
    assert q.tiles(saved, 1998).groupby("player").size().to_dict() == dict.fromkeys(PLAYERS, 100)
    for me in PLAYERS:
        choices = q.choices(saved, me)
        assert Counter(choices.origin) == {"history": 4, "survey": 1}
        assert choices.why.all() and not call(run, 1998, "goals", me, 2)
    orders = call(run, 1998, "orders", "USA")
    assert "give the lesson priority" not in orders["prompt"]
    for phrase in ("World War II", "we sent soldiers", "Cold War", "First Gulf War"):
        assert phrase in orders["dispatch"]
    again = Run(run.folder, {})
    again.play()
    assert facts(again) == facts(run)


def test_retry_and_fallback_respect_the_split(tmp_path):
    wrong = {"goals": [{"goal": n, "why": "A reason."} for n in (1, 2, 4, 8, 9)]}  # all history
    script = {"1998 goals USA": wrong, "1998 goals USA again": wrong}
    run = played(tmp_path, "four", script=script, goals={"diary_first": True})
    assert call(run, 1998, "goals", "USA", 3)
    assert "choose exactly 4 goals from history" in call(run, 1998, "goals", "USA", 2)["prompt"]
    assert "give the lesson priority" in call(run, 1998, "orders", "USA")["prompt"]
    rows = q.choices(q.SavedRun(run.folder), "USA")
    assert not rows.why.any()
    assert Counter(rows.origin) == {"history": 4, "survey": 1}


@pytest.mark.parametrize("weights", [{"history": 80, "survey": 30}, {"history": 70, "survey": 30}])
def test_invalid_split_stops_before_a_call(weights):
    with pytest.raises(ValueError, match="whole numbers"):
        history.quota({"weights": weights, "count": 5})


def test_long_term_trend(tmp_path):
    world = played(tmp_path, "four", years=30).world
    assert world.year == 2027
    for year, rows in world.ledgers.items():
        for row in rows.values():
            assert 0 < row["rich_share"] + row["share"] < 100, year
    for year, amount in [(1998, 0), (2003, 0.5), (2008, 1), (2027, 1)]:
        world.year = year
        rates = ledger.rates(world, "Russia")
        assert rates["growth"] == pytest.approx(-6.38769 + (1.38248 + 6.38769) * amount)
        assert rates["rich_share"] == pytest.approx(13.34726 * (1 - amount))


def test_a_missing_precedent_stops_the_run(tmp_path):
    folder = tmp_path / "past"
    shutil.copytree(ROOT / "history_four", folder)
    path = folder / "USA.toml"
    original = path.read_text()
    path.write_text(original.replace("the First Gulf War", "another topic"))
    with pytest.raises(ValueError, match="no diary entry for USA"):
        history.read(folder, setup.read(FIRST))
    path.write_text(original + "[[diary]]" + original.split("[[diary]]")[-1])
    with pytest.raises(ValueError, match="duplicate diary entry for USA"):
        history.read(folder, setup.read(FIRST))


def test_a_wrong_ratio_can_be_corrected_with_the_survey_first(tmp_path):
    options = setup.read(ROOT / "experiments/sample/four.toml")["sample"]["1998 goals USA"]["goals"]
    script = {
        "1998 goals USA": {"goals": [{"goal": n, "why": "A reason."} for n in (1, 2, 4, 8, 9)]},
        "1998 goals USA again": {"goals": options[::-1]},
    }
    run = played(tmp_path, "four", script=script)
    assert not call(run, 1998, "goals", "USA", 3)
    choices = q.choices(q.SavedRun(run.folder), "USA")
    assert choices.origin.tolist() == ["survey", "history", "history", "history", "history"]
