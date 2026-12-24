"""Offline checks of the experiments in docs/IMPLEMENTATION_PLAN. All four players survive."""

import pytest
import queries
from helpers import PLAYERS, call, played

from aiun import history
from aiun.models import Sample


def sample(tmp_path, years, rounds=2, script=None, **settings):
    tools = dict.fromkeys(("player", "referee"), Sample(script or {}))
    return played(
        tmp_path, adapters=tools, years=years, turn={"message_rounds": rounds}, rules={"chance": True}, **settings
    )


def test_the_pilot_counts_four_history_calls(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "_wikipedia", lambda title: "Source text.")
    run = sample(tmp_path, 3, history="")
    calls = run.record.rows("calls")
    assert len(calls) == 55
    assert sum(c["step"].startswith("history ") for c in calls) == 4


@pytest.mark.parametrize("rounds,expected", [(0, 60), (1, 84), (2, 108), (4, 156)])
def test_each_pace_gives_the_expected_calls_and_shows_the_dispatch(tmp_path, rounds, expected):
    run = sample(tmp_path, 6, rounds)
    saved = queries.SavedRun(run.folder)
    assert len(saved.calls) == expected
    first = "messages 1" if rounds else "orders"
    for player in PLAYERS:
        dispatch = queries.dispatch_of(saved, 1999, player)
        assert dispatch and dispatch == call(run, 1999, first, player)["dispatch"]
    for reader, step in [("player", first), ("referee", "decision")]:
        sizes = queries.sizes(saved, reader)
        for year in saved.years:
            calls = [c for c in saved.calls if c["year"] == year and c["step"] == step]
            words = sum(len(c[key].split()) for c in calls for key in ("system", "dispatch", "prompt"))
            assert sizes[year].sum() == words / len(calls)


def proposals():
    """Each player starts one institution a year and writes a private diary. No messages."""
    script = {}
    for year in range(1998, 2028):
        entries = []
        for player in PLAYERS:
            office = f"{player} Office {year}"
            order = {"verb": "other", "words": f"We open the {office} and give it control of our ports."}
            script[f"{year} orders {player}"] = {"actions": [order]}
            script[f"{year} diary {player}"] = {"diary": " ".join(["Record the new office."] * 25)}
            entries.append({"source": f"{player} {year}-1", "into": "institutions", "name": office})
        script[f"{year} decision referee"] = {"entries": entries}
    return script


@pytest.mark.parametrize("script", [{}, proposals()], ids=["quiet", "offices"])
def test_six_and_thirty_years_start_with_the_same_108_inputs(tmp_path, script):
    short = sample(tmp_path / "short", 6, script=script)
    full = sample(tmp_path / "full", 30, script=script)
    saved = queries.SavedRun(full.folder)
    assert len(saved.calls) == 546
    assert len(full.world.institutions) == (120 if script else 0)

    def inputs(run):
        return {
            (c["year"], c["step"], c["actor"], c["attempt"]): (c["system"], c["dispatch"], c["prompt"])
            for c in run.record.rows("calls")
            if c["year"] <= 2003
        }

    assert len(inputs(short)) == 108
    assert inputs(short) == inputs(full)
    for reader in ("player", "referee"):
        words = queries.sizes(saved, reader).sum()
        print(f"{reader}: {words[2002]:,.0f} to {words[2027]:,.0f} words ({words[2027] / words[2002] - 1:+.1%})")
    print(f"record.db: {(full.folder / 'record.db').stat().st_size / 2**20:.1f} MiB")


def test_the_growth_cap_and_costs_change_the_return_on_extra_actions():
    from helpers import invest, new_world, play_year

    totals = []
    for count in (0, 1, 2):
        world = new_world()
        orders = {p: {"actions": [invest("growth"), invest("networks")][:count]} for p in PLAYERS}
        play_year(world, orders)
        for _ in range(29):
            play_year(world)
        totals.append(sum(world.value(p, "GDP") for p in PLAYERS))
    baseline, one, two = totals
    assert one / baseline == pytest.approx(1.319, abs=0.0005)
    assert 1 < two / baseline < one / baseline


def test_food_shipments_change_shortages_even_with_the_same_trade_agreement():
    from helpers import new_world, play_year, trade

    shortages = []
    for sender in (None, "America"):
        world = new_world()
        orders = {
            1998: {"America": {"actions": [trade("Africa", sender)]}},
            1999: {"Africa": {"answers": [{"offer": "America 1998-1", "accept": True}]}},
        }
        years = []
        for year in range(1998, 2028):
            play_year(world, orders.get(year))
            if world.value("Africa", "food") < world.rules["food"]["enough"]:
                years.append(year)
        shortages.append(years)
    assert shortages == [list(range(1998, 2009)), [1998]]
