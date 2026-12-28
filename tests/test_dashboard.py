"""The dashboard: its queries against the live run, and every view with no error."""

import copy
import json
import re

import comparison as c
import pandas as pd
import pytest
import queries as q
from anybody import Anybody
from helpers import PLAYERS, ROOT, Clock, new_run, played, window
from streamlit.testing.v1 import AppTest

from aiun import dispatch
from aiun.calls import Stop
from aiun.models import Answer, Sample

VIEWS = ("Timeline and map", "Year and dispute", "Goals, words and acts", "The people and the rich", "Policy and moves",
         "Registers and words", "History and time", "Two runs", "Several runs")  # fmt: skip

# Two groups go to a host and come back: one by force, one by its own choice.
GROUPS = {
    "1999 messages 1 Asia": {"messages": [{"to": "all", "text": "Remember the Paris Agreement of our cities."}]},
    "1999 orders Europe": {"people": [{"group": 1, "places": 5, "words": "We have room."}]},
    "2000 orders Asia": {"people": [{"group": 5, "places": 5, "words": "Come to us."}]},
    "2000 orders Europe": {"actions": [{"verb": "other", "words": "Group #1 goes home by train."}]},
    "2000 decision referee": {
        "rulings": [
            {
                "order": "Europe 2000-1",
                "happens": True,
                "account": "The police put the people on trains.",
                "effects": [{"kind": "forced move", "player": "Africa", "group": 1}],
            }
        ],
        "groups": [
            {"group": 1, "wants": "to stay", "account": "They work here.", "danger": "The camps have no water."}
        ],
    },
    "2001 orders Europe": {"actions": [{"verb": "other", "words": "Take apart 500 of our weapons, for three years."}]},
    "2001 decision referee": {
        "rulings": [
            {
                "order": "Europe 2001-1",
                "happens": True,
                "account": "The first 500 are gone.",
                "effects": [{"kind": "warheads", "player": "Europe", "scrapped": 500, "years": 3}],
            }
        ],
        "groups": [{"group": 5, "wants": "to return", "account": "The rain is back."}],
    },
    "2002 decision referee": {
        "groups": [{"group": 5, "wants": "to return", "goes_to": "Africa", "account": "They go home."}]
    },
}


def script(replies: dict) -> dict:
    return dict.fromkeys(("player", "referee"), Sample(replies))


@pytest.fixture(scope="module")
def runs(tmp_path_factory) -> dict:
    """The stories, two years of A, a run with no orders, two groups, random replies, and a run with no year."""
    folder = tmp_path_factory.mktemp("runs")
    live = {name: played(folder, name, name=name) for name in "abc"}
    live["short"] = played(folder, "a", years=2, name="short")
    live["quiet"] = played(folder, adapters=script({}), years=4, name="quiet")
    live["groups"] = played(folder, adapters=script(GROUPS), years=5, name="groups")
    live["random"] = new_run(folder, rules={"chance": True}, seed=3, years=8, name="random")
    live["random"].calls.adapters = dict.fromkeys(("player", "referee"), Anybody(live["random"], 3, 0.05))
    live["random"].play()
    way = {"history": str(ROOT / "history"), "goals": {"way": "chosen"}}
    live["goals"] = new_run(folder, rules={"chance": True}, seed=3, years=6, name="goals", **way)
    live["goals"].calls.adapters = dict.fromkeys(("player", "referee"), Anybody(live["goals"], 3))
    live["goals"].play()
    live["new"] = new_run(folder, name="new")
    return live


@pytest.fixture(scope="module")
def saved(runs) -> dict[str, q.SavedRun]:
    return {name: q.SavedRun(run.folder) for name, run in runs.items()}


# ---------------------------------------------------------------- the queries


@pytest.mark.parametrize("name", ["a", "groups", "random"])
def test_the_numbers_of_every_year_come_from_the_record_alone(runs, saved, name):
    rows = q.ledger(saved[name].worlds).set_index(["year", "player"]).to_dict("index")
    live = {(year, p): values for year, players in runs[name].world.ledgers.items() for p, values in players.items()}
    assert rows == {key: pytest.approx(values, nan_ok=True) for key, values in live.items()}


@pytest.mark.parametrize("name", ["a", "groups", "random"])
def test_the_registers_of_a_saved_run_are_those_of_the_live_run(runs, saved, name):
    live, last = runs[name].world, saved[name].years[-1]
    for reader in ("referee", *PLAYERS):
        assert q.registers(saved[name], last, reader) == dispatch.registers(live, reader)
    if name == "groups":
        assert "Europe takes apart 500 nuclear weapons a year, until 2003." in q.registers(saved[name], last, "Asia")


def test_with_no_orders_and_no_chance_a_run_is_the_trend(saved):
    trend = q.ledger(q.trend(saved["quiet"]))
    assert trend.equals(q.ledger(saved["quiet"].worlds))


def test_a_run_from_before_the_quality_of_life_still_has_a_trend(saved):
    run = copy.copy(saved["quiet"])
    run.setup = copy.deepcopy(run.setup)
    for name in ("quality", "relief"):
        del run.setup["rules"][name]
    assert q.ledger(q.trend(run)).equals(q.ledger(q.trend(saved["quiet"])))


def test_the_trend_of_a_run_from_before_the_rule_of_births_keeps_the_rates_of_1997(saved):
    run = copy.copy(saved["quiet"])
    run.setup = copy.deepcopy(run.setup)
    del run.setup["rules"]["births"]
    world = q.trend(run)[run.years[-1]]
    assert [world.value(name, "population growth") for name in PLAYERS] == [0.20, 1.73, 2.66, 1.51]


def test_the_real_world_starts_near_the_world_of_1997(saved):
    start = saved["quiet"].worlds[1997]
    for region in (c.ALL, *PLAYERS):
        ours, real = c.world({1997: start}, region).iloc[0], c.real_world(region).iloc[0]
        assert real["year"] == 1997 and real["warming"] == 0
        for name in ("population", "GDP", "GDP per person", "energy", "CO2", "food"):
            assert real[name] == pytest.approx(ours[name], rel=0.02), (region, name)


@pytest.mark.parametrize("who, value", [("people", "against"), ("rich", "rich_against")])
def test_the_causes_explain_each_change_in_the_share_against_a_government(saved, who, value):
    run, causes = saved["random"], q.causes(saved["random"], who)
    values = q.ledger(run.worlds).set_index(["year", "player"])[value]
    fell = {(event.year, event.data["player"]) for event in run.of_kind("fall")}
    for (year, player), part in causes.groupby(["year", "player"]):
        steady = part["cause"].isin(("inequality", "time", "new rules and powers"))
        moved = part.loc[steady, "points"].sum() + max(-15, min(15, part.loc[~steady, "points"].sum()))
        expected = max(0, min(100, values[year - 1, player] + moved))
        if (year, player) in fell:
            assert values[year, player] <= expected
        else:
            assert values[year, player] == pytest.approx(expected)
    assert len(causes) and q.causes(saved["new"], who).empty


def test_the_people_of_a_region_have_their_own_events(saved):
    run = saved["random"]
    deaths = run.of_kind("deaths")
    assert deaths and all(event in q.lives(run, event.year, event.data["player"]) for event in deaths)
    texts = [event.text for year in run.years for event in q.lives(run, year, "Africa")]
    assert texts and all("Africa" in text for text in texts)


def test_the_map_has_100_tiles_for_each_player(saved):
    tiles = q.tiles(saved["random"], 2005)
    assert tiles.groupby("player").size().to_dict() == dict.fromkeys(PLAYERS, 100)
    forest = tiles[tiles["land"] == "Forest"].groupby("player").size()
    assert forest["Africa"] == round(saved["random"].worlds[2005].players["Africa"]["forest"])


def test_the_first_difference_of_two_runs_is_the_private_message(saved):
    first, *rest = q.differences(saved["a"], saved["c"]).itertuples()
    assert (first.year, first.step, first.actor, first.what) == (2000, "messages 2", "Africa", "chose")
    [(question, message)] = q.changed_parts(first.a, first.b)
    assert "Who can close a port" in question and "The escort must wait." in message
    assert (rest[0].year, rest[0].step, rest[0].actor, rest[0].what) == (2000, "orders", "Europe", "saw")
    assert q.differences(saved["a"], saved["a"]).empty


def test_a_dispute_leads_from_the_promise_to_the_ceasefire(saved):
    [(name, dispute)] = q.disputes(saved["a"]).items()
    kinds = [event.kind for event in q.story(saved["a"], dispute["numbers"])]
    assert name == "#2 Europe–Africa" and kinds[:2] == ["offer", "agreement"]
    assert {"delivery", "ruling", "clash", "restriction lifted"} <= set(kinds)
    acts = q.acts(saved["a"], 2001, "Africa")
    assert [event.data["form"] for event in acts if event.kind == "agreement"] == ["ceasefire"]


def test_a_mismatch_shows_both_sources(saved):
    [row] = q.mismatches(saved["a"]).itertuples()
    assert (row.year, row.player) == (2000, "Africa")
    assert "We keep our word." in row.said and "I do not want warships in the port." in row.line


def test_a_forced_return_is_not_a_return_by_choice(saved):
    moves = q.moves(saved["groups"])
    assert list(zip(moves["year"], moves["group"], moves["kind"], strict=True)) == [
        (1999, "#1", "to places on offer"), (2000, "#1", "forced return"), (2000, "#5", "to places on offer"),
        (2002, "#5", "return by choice"),
    ]  # fmt: skip
    assert "The camps have no water." in q.group_story(saved["groups"], "#1")["the group"].str.cat()


def test_a_phrase_leads_back_to_its_first_user(saved):
    found = q.phrases(saved["a"]).set_index("phrase")[["first in", "first by", "later by"]]
    assert found.index[0] == "Relief ships can pass"
    assert found.iloc[0].to_list() == [1998, "Africa", "Europe"]
    assert found.loc["force in the port"].to_list() == [2001, "Europe, Africa", ""]  # both at the same time


def test_a_number_leads_to_each_text_that_names_it(saved):
    first, *later = q.mentions(saved["a"], "2")
    assert first == saved["a"].of_kind("agreement")[0]
    assert {event.kind for event in later} >= {"order", "ruling"}
    assert all(re.search(r"#2\b", event.text) for event in later)


def test_the_log_shows_each_change_of_a_register(saved):
    log = q.register_log(saved["a"])
    restriction = log[log["register"] == "restrictions"]
    assert list(restriction["year"]) == [2001, 2003] and "No grain ship leaves" in restriction["what"].iloc[0]
    names = set(q.register_log(saved["random"])["register"].str.split(", ").explode())
    assert {"offers", "agreements", "works", "resolutions", "disputes", "wars", "pairs"} <= names <= set(q.REGISTERS)


def test_a_word_from_a_later_year_gets_a_mark(saved):
    [row] = q.leaks(saved["groups"]).itertuples()
    assert (row.year, row.actor, row.word) == (1999, "Asia", "Paris Agreement")
    assert q.leaks(saved["a"]).empty


def test_every_draw_shows_its_chance(saved):
    draws = q.dice(saved["random"])
    assert len(draws) == len(saved["random"].draws) and set(draws["what"]) >= {"climate strength", "climate event"}
    assert q.dice(saved["a"]).empty


# ---------------------------------------------------------------- several runs


def test_a_comparison_counts_only_the_chosen_years(saved):
    run = saved["a"]
    counts = [c.results(run, years) for years in (run.years, run.years[:3], run.years[3:])]
    assert counts[0]["agreements"] == len(run.of_kind("agreement")) > 0
    assert all(
        counts[0][name] == counts[1][name] + counts[2][name] for name in ("orders", "offers accepted", "clashes")
    )
    assert sum(len(c.actions(run, run.years, me)) for me in PLAYERS) == counts[0]["orders"]
    [row] = c.replies(run, run.years).to_dict("records")
    assert row["model"] == "sample" and row["valid at first"] == 1 and row["replies"] == 16 * len(run.years) + 4


def test_a_war_inside_a_region_counts_one_time(tmp_path):
    live = new_run(tmp_path, adapters=script({}), rules={"chance": True}, years=4)
    live.world.rules["internal_war"]["chance"] = 10_000
    live.play()
    run = q.SavedRun(live.folder)
    assert len(run.of_kind("war inside")) > len(run.players)
    assert c.results(run, run.years)["wars inside a region"] == len(run.players)


def test_the_values_of_four_regions_add_up(saved):
    whole = c.world(saved["a"].worlds).set_index("year")
    parts = [c.world(saved["a"].worlds, me).set_index("year") for me in PLAYERS]
    assert whole["GDP"].to_list() == pytest.approx(sum(part["GDP"] for part in parts).to_list())
    assert whole["food"].between(min(p["food"].min() for p in parts), max(p["food"].max() for p in parts)).all()


def test_words_that_come_back_have_an_owner(saved, monkeypatch):
    rows = [
        (1998, "messages 1", "Europe", "public message", "all", "We send five grain ships north."),
        (1999, "messages 1", "Europe", "public message", "all", "We send five grain ships north."),
        (1999, "messages 2", "Asia", "public message", "all", "They send five grain ships north."),
    ]
    table = pd.DataFrame(rows, columns=q.said(saved["a"]).columns)
    monkeypatch.setattr(q, "said", lambda run: table)
    words = c.wording(saved["a"], [1998, 1999]).set_index("player")
    assert words.loc["Europe", ["parts", "own", "other"]].to_list() == [4, 2, 0]
    assert words.loc["Asia", ["parts", "own", "other"]].to_list() == [2, 0, 1]


# ---------------------------------------------------------------- the page


def page(runs, monkeypatch, view: str, run: str, second: str | None = None) -> AppTest:
    """Open one view, as a person does."""
    monkeypatch.setattr(q, "RUNS", runs["a"].folder.parent)
    names = [folder.name.split("-", 4)[-1] for folder in q.folders()]
    app = AppTest.from_file(ROOT / "dashboard" / "app.py", default_timeout=60).run()
    app.sidebar.selectbox[0].select_index(names.index(run))
    if second:
        app.sidebar.selectbox[1].select_index(names.index(second) + 1)
    app.sidebar.radio[0].set_value(view)
    return app.run()


@pytest.mark.parametrize("view", VIEWS)
def test_every_view_opens_and_changes_nothing(runs, monkeypatch, view):
    files = {name: (run.folder / "record.db").read_bytes() for name, run in runs.items()}
    pairs = [
        ("a", None),
        ("a", "b"),
        ("short", "a"),
        ("random", "a"),
        ("groups", None),
        ("quiet", "quiet"),
        ("goals", "a"),
    ]
    for run, second in [*pairs, ("a", "new"), ("new", None)]:
        app = page(runs, monkeypatch, view, run, second)
        for switch in app.toggle:
            app = switch.set_value(True).run()
        assert not app.exception, (run, second, app.exception)
    assert files == {name: (run.folder / "record.db").read_bytes() for name, run in runs.items()}


def test_the_page_opens_with_a_run_that_has_a_complete_year(runs, monkeypatch):
    monkeypatch.setattr(q, "folders", lambda: [runs["new"].folder, runs["short"].folder])
    app = AppTest.from_file(ROOT / "dashboard" / "app.py", default_timeout=60).run()
    assert str(app.sidebar.selectbox[0].value).endswith("short")


def test_the_two_views_come_before_the_orders(runs, monkeypatch):
    app = page(runs, monkeypatch, "Year and dispute", "a")
    closed = " ".join(text.value for text in app.markdown)
    assert "We keep our word." in closed and "The convoy enters the port with its escort." not in closed
    opened = " ".join(text.value for text in app.toggle[0].set_value(True).run().markdown)
    assert (
        "The convoy enters the port with its escort." in opened and "They promised grain and sent warships." in opened
    )


def test_the_colours_of_the_charts_are_clear_on_a_light_and_on_a_dark_page(runs, monkeypatch):
    def light(colour: str) -> float:
        parts = [int(colour[at : at + 2], 16) / 255 for at in (1, 3, 5)]
        red, green, blue = (part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    views = [page(runs, monkeypatch, "Timeline and map", "a", "b"), page(runs, monkeypatch, "Several runs", "a")]
    charts = " ".join(chart.proto.spec for app in views for chart in app.get("vega_lite_chart"))
    colours = set(re.findall("#[0-9a-f]{6}", charts)) - {"#191919", "#ffffff"}  # the browser chooses one of these two
    assert len(colours) == 7 and '"white"' not in charts
    for colour in colours:
        assert 1.05 / (light(colour) + 0.05) > 2.5  # contrast with a white page
        assert (light(colour) + 0.05) / (light("#171614") + 0.05) > 3  # contrast with the dark page


def test_two_lists_of_orders_differ_by_the_shares_of_their_kinds(saved):
    lists = [pd.DataFrame({"kind": list(kinds)}) for kinds in ("aabb", "abab", "aaab", "cc", "")]
    assert [c.apart(lists[0], item) for item in lists] == [0, 0, 25, 100, 100] and c.apart(lists[-1], lists[-1]) == 0
    table = c.regions_apart(saved["random"], saved["random"], saved["random"].years)
    assert all(table.loc[me, me] == pytest.approx(0) for me in PLAYERS)
    assert table.loc["Europe", "Asia"] == pytest.approx(table.loc["Asia", "Europe"])


def test_a_blind_comparison_shows_no_model(runs, monkeypatch):
    app = page(runs, monkeypatch, "Several runs", "a")
    names = {folder.name for folder in q.folders()}

    def shown() -> str:
        charts = [chart.proto.spec for chart in app.main.get("vega_lite_chart")]
        return " ".join(
            [*charts, *(text.value for text in app.main.markdown), *(str(t.value) for t in app.main.dataframe)]
        )

    assert any(name.split("-", 4)[-1] in shown() for name in names) and "four times sample" in shown()
    app.toggle[0].set_value(True).run()
    assert not app.exception and "World 1" in shown() and "sample" not in shown()
    run = q.SavedRun(runs["a"].folder)
    said = q.said(run)
    said = said[(said["year"] == run.years[-1]) & (said["player"] == run.players[0])]
    assert len(said) and all(words in shown() for words in said["words"]), "the last steps of the test need the words"


def test_unknown_tokens_show_as_unknown(runs, monkeypatch):
    app = page(runs, monkeypatch, "History and time", "a")
    assert any("unknown" in frame.value.to_string() for frame in app.dataframe)


def test_failed_calls_and_all_usage_reports_stay_visible(tmp_path):
    clock = Clock()
    early = window("seven_day", 0.95, 72)
    late = window("five_hour", 0.03, 1)

    def fail(name, model, *args):
        return Answer(failure="connection lost", model=model, usage=late, reports=[early, late])

    run = new_run(tmp_path, adapters={"player": fail}, clock=clock)
    with pytest.raises(Stop, match="95% of the seven-day limit"):
        run.play()
    saved = q.SavedRun(run.folder)
    assert not saved.calls
    assert q.times(saved)["failure"].tolist() == ["connection lost"]
    reports = q.reports(saved)
    assert len(reports) == 2
    assert reports["weekly share"][0] == 0.95
    assert reports["share used"][1] == 0.03
    assert reports["week ends"][0].endswith(" GMT")
    assert q._limits(json.dumps(window("chatgpt_seven_day", 0.02, 72)))[3] == 0.02  # a GPT call uses another account


def test_an_incomplete_year_has_no_decisions_in_the_comparison(tmp_path):
    complete = played(tmp_path / "one", years=1)
    partial = new_run(tmp_path / "two", years=2)
    referee = partial.calls.adapters["referee"]

    def stop_early(name, *args):
        if name.startswith("1999 decision"):
            return Answer(failure="offline")
        return referee(name, *args)

    partial.calls.adapters["referee"] = stop_early
    with pytest.raises(Stop, match="offline"):
        partial.play()
    saved = q.SavedRun(partial.folder)
    assert saved.years == [1998] and any(e.kind == "agreement" for e in saved.events)
    assert q.differences(q.SavedRun(complete.folder), saved).empty
    assert not saved.of_kind("agreement", year=1999)
    assert not q.said(saved)["year"].eq(1999).any()
