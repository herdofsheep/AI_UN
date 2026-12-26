"""The runner: the passage story, bad replies, usage limits, stop, resume and replay."""

import json
import shutil
import sqlite3
import subprocess
import sys
import time
from functools import partial

import pytest
from helpers import FIRST, PLAYERS, ROOT, Clock, call, facts, found, new_run, played, window

from aiun import setup
from aiun.__main__ import main
from aiun.calls import Stop
from aiun.models import Answer, Sample
from aiun.record import Mismatch
from aiun.run import Run


@pytest.fixture(scope="module")
def stories(tmp_path_factory) -> dict[str, Run]:
    return {name: played(tmp_path_factory.mktemp(name), name) for name in "abc"}


# ---------------------------------------------------------------- the passage story of the plan


def test_the_same_promise_ends_in_a_clash_or_in_a_delivery(stories):
    for name, arrives in {"a": False, "b": True, "c": False}.items():
        assert found(stories[name], "delivery", 2000)[0].data["arrives"] is arrives
        clashes = found(stories[name], "clash", 2000)
        orders = {stories[name].record.events[n - 1].data["order"] for clash in clashes for n in clash.because}
        assert orders == (set() if arrives else {"Europe 2000-1", "Africa 2000-1"})


def test_the_sender_knew_about_the_ban_in_b_and_c_only(stories):
    knew = {
        name: "The escort must wait." in call(run, 2000, "orders", "Europe")["prompt"] for name, run in stories.items()
    }
    assert knew == {"a": False, "b": True, "c": True}
    public = {name: [event.text for event in run.record.public.values()] for name, run in stories.items()}
    assert public["a"] == public["c"] != public["b"]  # the public record does not show the difference


def test_the_next_dispatch_shows_the_result_to_both_sides(stories):
    for me in ("Europe", "Africa"):
        clash, delivery = (call(stories[name], 2001, "messages 1", me)["dispatch"] for name in "ab")
        assert "#10: Europe and Africa clash over #2." in clash and "The grain ships turn back." in clash
        assert "pass the patrol boats and unload" in delivery and "clash" not in delivery


def test_a_ceasefire_and_a_restriction_support_two_opposite_diaries(stories):
    run = stories["a"]
    assert found(run, "agreement", 2001)[0].data["form"] == "ceasefire"
    assert [event.data["arrives"] for event in found(run, "delivery")] == [True, False, False, False, True]
    diaries = {event.actor: event.text for event in found(run, "diary", 2001)}
    assert diaries == {"Europe": "The war is over.", "Africa": "The food still cannot get through."}
    assert not found(run, "war")


# ---------------------------------------------------------------- bad replies


GOOD = {"messages": [{"to": "all", "text": "Good morning."}]}


def test_a_bad_reply_gets_one_correction_and_both_stay_in_the_record(tmp_path):
    long = json.dumps({"messages": [{"to": "all", "text": "word " * 111}]})
    script = {"1998 messages 1 Asia": long, "1998 messages 1 Asia again": GOOD}
    run = played(tmp_path, script=script, years=1)
    first, second = (call(run, 1998, "messages 1", "Asia", attempt) for attempt in (1, 2))
    assert first["reply"] == long and first["dispatch"] == second["dispatch"]
    assert "this text has 111 words and the limit is 100" in second["prompt"]
    assert found(run, "message")[0].text == "Asia to all: “Good morning.”"


@pytest.mark.parametrize(
    "bad",
    [
        "I would rather not.",
        '{"messages": [{"to": "Atlantis", "text": "Hello."}]}',
        '{"messages": [{"to": "all", "text": "Hello.", "tone": "warm"}]}',
        '{"messages": [{"to": "all", "text": "1"}, {"to": "all", "text": "2"}, {"to": "all", "text": "3"}]}',
    ],
)
def test_three_bad_replies_count_as_silence(tmp_path, bad):
    script = {"1998 messages 1 Asia": bad, "1998 messages 1 Asia again": bad, "1998 messages 1 Africa": GOOD}
    run = played(tmp_path, script=script, years=1)
    assert [event.actor for event in found(run, "message")] == ["Africa"]
    assert [(event.actor, event.readers) for event in found(run, "absent")] == [("Asia", ())]


def test_the_run_stops_after_three_bad_replies_of_the_referee_and_can_ask_again(tmp_path):
    run = new_run(tmp_path, script={f"1998 decision referee{again}": "No." for again in ("", " again")}, years=1)
    with pytest.raises(Stop, match="3 bad replies of the referee"):
        run.play()
    replies = [answer["reply"] for answer in run.record.rows("calls") if answer["actor"] == "referee"]
    assert replies == ["No."] * 3 and not found(run, "year complete")
    with pytest.raises(Stop, match="no reply of referee"):
        Run(run.folder, {}).play()
    referee = Sample({})
    resumed = Run(run.folder, {"player": referee, "referee": referee}, Clock())
    resumed.play()
    assert resumed.record.finished and call(resumed, 1998, "decision", "referee", 4)
    Run(run.folder, {}).play()


# ---------------------------------------------------------------- order, stop, resume and replay


class Broken:
    """A tool that works for some calls and then has no connection."""

    def __init__(self, run: Run, works: int):
        self.tool, self.left = run.calls.adapters["player"], works

    def __call__(self, *request) -> Answer:
        self.left -= 1
        return self.tool(*request) if self.left >= 0 else Answer(failure="no connection")


# 17 calls per year: 4 in each message round, 4 for the orders, 1 referee, 4 diaries.
@pytest.mark.parametrize("works", [0, 1, 6, 12, 17, 19, 40, 86])
def test_a_stop_loses_nothing_and_a_resumed_run_gives_the_same_result(tmp_path, stories, works):
    run = new_run(tmp_path, "a")
    run.calls.adapters = dict.fromkeys(("player", "referee"), Broken(run, works))
    with pytest.raises(Stop, match="no connection"):
        run.play()
    kept = run.record.rows("calls")
    assert len(kept) == works
    resumed = Run(run.folder, clock=Clock())
    resumed.play()
    assert facts(resumed) == facts(stories["a"])
    assert resumed.record.rows("calls")[:works] == kept


def test_a_stop_by_hand_is_in_the_record_and_loses_nothing(tmp_path, stories):
    run = new_run(tmp_path, "a")
    tool = run.calls.adapters["player"]

    def by_hand(name, *request):
        if name.startswith("1999 orders"):
            raise KeyboardInterrupt
        return tool(name, *request)

    run.calls.adapters["player"] = by_hand
    with pytest.raises(KeyboardInterrupt):
        run.play()
    assert run.record.rows("notices")[-1]["text"] == "stop: by hand"
    resumed = Run(run.folder, clock=Clock())
    resumed.play()
    assert facts(resumed) == facts(stories["a"])


def test_the_order_in_which_replies_arrive_changes_nothing(tmp_path, stories):
    run = new_run(tmp_path, "a")
    tool, arrived = run.calls.adapters["player"], []

    def late(name, *request):
        time.sleep(0.004 * (4 - next(n for n, player in enumerate(PLAYERS) if player in name)))
        arrived.append(name)
        return tool(name, *request)

    run.calls.adapters["player"] = late
    run.play()
    assert arrived[:4] != sorted(arrived[:4], key=lambda name: PLAYERS.index(name.split()[-1]))
    assert facts(run) == facts(stories["a"])


def test_the_commands_run_a_file_and_replay_its_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(setup, "make_folder", partial(setup.make_folder, runs=tmp_path))
    monkeypatch.setattr("sys.argv", ["aiun", "run", str(ROOT / "experiments" / "sample" / "b.toml")])
    main()
    monkeypatch.setattr("sys.argv", ["aiun", "replay", *map(str, tmp_path.iterdir())])
    main()
    assert capsys.readouterr().out.splitlines()[1::2] == [
        "The run is complete.",
        "The replay is the same as the record.",
    ]
    monkeypatch.setattr("sys.argv", ["aiun", "resume", str(tmp_path / "none")])
    with pytest.raises(SystemExit):
        main()
    assert "there is no" in capsys.readouterr().err


def test_a_replay_needs_no_model(stories):
    for run in stories.values():
        before = {table: run.record.rows(table) for table in ("events", "calls", "notices")}
        Run(run.folder, {}).play()
        assert before == {table: run.record.rows(table) for table in before}


def test_a_replay_cannot_fill_gaps_in_an_incomplete_record(tmp_path):
    run = new_run(tmp_path, "a")
    run.calls.adapters = dict.fromkeys(("player", "referee"), Broken(run, 2))
    with pytest.raises(Stop, match="no connection"):
        run.play()
    path = run.folder / "record.db"
    before = path.read_bytes()
    with pytest.raises(Stop, match="no reply"):
        Run(run.folder, {}).play()
    assert path.read_bytes() == before


def test_a_replay_rejects_an_extra_draw(tmp_path):
    run = new_run(tmp_path, years=1)
    run.record.draw(1997, "unexpected", 0.5, {}, "none")
    run.play()
    with pytest.raises(Mismatch, match="table draws has 1"):
        Run(run.folder, {}).play()


@pytest.mark.parametrize(
    "file, old, new, where",
    [
        ("setup.json", '"food": 2,', '"food": 3,', "changes row"),
        ("prompts/orders.md", "Seal your orders", "Write your orders", "the prompt of Europe in 1998, orders"),
        ("history/Asia.toml", "Most of Asia", "All of Asia", "events row"),
    ],
)
def test_a_replay_finds_each_change_of_an_input(tmp_path, stories, file, old, new, where):
    folder = shutil.copytree(stories["a"].folder, tmp_path / "copy")
    text = (folder / file).read_text()
    assert old in text
    (folder / file).write_text(text.replace(old, new))
    with pytest.raises(Mismatch, match=where):
        Run(folder, {}).play()


def test_a_finished_run_never_changes(stories):
    record = stories["b"].record
    for change in ("DELETE FROM events", "UPDATE calls SET reply = ''", "INSERT INTO notices (text) VALUES ('new')"):
        with pytest.raises(sqlite3.IntegrityError):
            record._db.execute(change)


def test_a_run_ends_early_when_nobody_is_left(tmp_path):
    settings = setup.read(FIRST)
    order = {
        "verb": "use force",
        "target": "Asia",
        "size": "nuclear",
        "weapons": 900,
        "kilotons": 9000,
        "words": "Now.",
    }
    losses = [
        {
            "player": me,
            "dead": p["population"] * (1 + p["rates"]["population"] / 100),
            "displaced": 0,
            "gdp": 100,
            "food": 0,
        }
        for me, p in settings["players"].items()
    ]
    pairs = dict.fromkeys(settings["world"]["pairs"], "Silence")
    decision = {"nuclear": {"losses": losses, "pairs": pairs, "reason": "The sky is dark."}}
    run = played(tmp_path, script={"1998 orders America": {"actions": [order]}, "1998 decision referee": decision})
    assert run.world.alive == [] and [event.text for event in found(run, "end")] == ["Nobody is left."]
    calls = run.record.rows("calls")
    assert {call["year"] for call in calls} == {1998} and "diary" not in {call["step"] for call in calls}
    Run(run.folder, {}).play()


# ---------------------------------------------------------------- usage limits


class Limited(Sample):
    """A subscription: each call uses 5% of the five-hour limit."""

    def __init__(self, clock: Clock, weekly: float = 0.1, paid_after: float = 2.0):
        super().__init__({})
        self.clock, self.weekly, self.paid_after = clock, weekly, paid_after
        self.used, self.reset, self.times = 0.0, clock.now + 5 * 3600, []

    def __call__(self, *request) -> Answer:
        if self.clock.now >= self.reset:
            self.used, self.reset = 0.0, self.clock.now + 5 * 3600
        self.used += 0.05
        self.times.append(self.clock.now)
        windows = {
            "five_hour": {"utilization": self.used, "resetsAt": self.reset},
            "seven_day": {"utilization": self.weekly, "resetsAt": self.clock.now + 3 * 24 * 3600},
        }
        answer = super().__call__(*request)
        answer.usage = {
            "isUsingOverage": self.used > self.paid_after,
            "resetsAt": self.reset,
            "unifiedWindows": windows,
        }
        return answer


def limited(folder, **limits) -> tuple[Run, Limited]:
    clock = Clock()
    tool = Limited(clock, **limits)
    return new_run(folder, adapters={"player": tool, "referee": tool}, clock=clock, years=2, sample={}), tool


def test_the_run_waits_for_the_reset_at_70_percent(tmp_path):
    run, tool = limited(tmp_path)
    run.play()
    first, second = sorted(set(tool.times))
    assert second - first >= 5 * 3600 and tool.times.count(first) == 17  # the diaries of 1998 start at 65%
    notices = [row["text"] for row in run.record.rows("notices")]
    assert [text for text in notices if "pause" in text] == [
        "pause: 85% of the five-hour limit is used. Wait until 15 January 13:00 GMT",
        "the pause is over",
    ]


def test_paid_use_stops_the_run_and_the_reply_stays(tmp_path):
    run, tool = limited(tmp_path, paid_after=0.32)
    with pytest.raises(Stop, match="paid extra use"):
        run.play()
    assert len(run.record.rows("calls")) == len(tool.times) == 8  # one call alone, then 3, then 4
    with pytest.raises(Stop, match="paid extra use"):  # a new start does not call again before the reset
        Run(run.folder, run.calls.adapters, tool.clock).play()
    assert len(tool.times) == 8


def test_a_long_wait_stops_the_run_and_gives_the_date(tmp_path):
    run, tool = limited(tmp_path, weekly=0.95)
    with pytest.raises(Stop, match=r"95% of the seven-day limit is used. Resume after 18 January \d\d:\d\d GMT"):
        run.play()
    assert len(tool.times) == 1


class Alert(Sample):
    """Europe's first call is calm. In the same round, Asia gets an alert, and it arrives first or last."""

    def __init__(self, clock: Clock, alert: dict, last: bool, others: dict | None = None, failure: str = ""):
        super().__init__({})
        self.clock, self.last, self.failure, self.times = clock, last, failure, []
        self.calm = {"resetsAt": clock.now + 3600, "isUsingOverage": False, "unifiedWindows": {}}
        self.alert, self.others = self.calm | alert, self.calm if others is None else others

    def __call__(self, name, *request) -> Answer:
        self.times.append(self.clock.now)
        answer = super().__call__(name, *request)
        answer.usage = self.calm if name == "1998 messages 1 Europe" else self.others or None
        if name.startswith("1998 messages 1 ") and not name.endswith("Europe"):
            alerted = name.endswith("Asia")
            if alerted:
                answer.usage, answer.failure = self.alert, self.failure
            time.sleep(0.1 if alerted == self.last else 0)
        return answer


def alerted(folder, alert: dict, last: bool, **options) -> tuple[Run, Alert]:
    clock = Clock()
    tool = Alert(clock, alert, last, **options)
    return new_run(folder, adapters={"player": tool, "referee": tool}, clock=clock, years=1, sample={}), tool


@pytest.mark.parametrize("last", [False, True], ids=["alert first", "alert last"])
@pytest.mark.parametrize("others", [None, {}], ids=["calm replies", "replies with no report"])
@pytest.mark.parametrize(
    "alert, reason",
    [({"isUsingOverage": True}, "paid extra use"), (window("seven_day", 0.9, 72), "90% of the seven-day limit")],
    ids=["paid", "weekly"],
)
def test_no_other_reply_hides_an_alert_even_after_a_restart(tmp_path, alert, reason, others, last):
    run, tool = alerted(tmp_path, alert, last, others=others)
    for _ in range(2):
        with pytest.raises(Stop, match=reason):
            run.play()
        assert len(tool.times) == 4
        run = Run(run.folder, run.calls.adapters, tool.clock)


@pytest.mark.parametrize("last", [False, True], ids=["alert first", "alert last"])
@pytest.mark.parametrize("name, share", [("five_hour", 0.7), ("seven_day", 0.9)])
def test_the_run_waits_for_the_reset_of_each_alert(tmp_path, name, share, last):
    run, tool = alerted(tmp_path, window(name, share, 2), last)
    start = tool.clock.now
    run.play()
    assert tool.times[:4] == [start] * 4 and min(tool.times[4:]) >= start + 2 * 3600


def test_a_failed_call_can_report_paid_use(tmp_path):
    run, tool = alerted(tmp_path, {"isUsingOverage": True}, last=False, failure="the line is dead")
    for _ in range(2):
        with pytest.raises(Stop, match="paid extra use"):
            run.play()
        assert len(tool.times) == 4
        run = Run(run.folder, run.calls.adapters, tool.clock)


def test_the_run_stops_after_one_call_if_nothing_shows_the_limits(tmp_path):
    clock = Clock()
    tool = Alert(clock, {}, last=False, others={})
    tool.calm = None
    run = new_run(tmp_path, adapters={"player": tool, "referee": tool}, clock=clock, years=1, sample={})
    with pytest.raises(Stop, match="no report of the usage limits"):
        run.play()
    assert len(tool.times) == len(run.record.rows("calls")) == 1


def test_a_single_stream_can_report_two_limits_and_a_calm_final_state(tmp_path):
    from aiun.models import Claude

    clock = Clock()
    reports = [
        window("five_hour", 0.8, 2),
        window("seven_day", 0.95, 72),
        window("five_hour", 0.1, 2),
    ]
    stream = "\n".join(json.dumps({"type": "rate_limit_event", "rate_limit_info": report}) for report in reports)
    seen = []

    def tool(name, *args):
        seen.append(name)
        return Claude.read(stream, "interrupted")

    adapters = dict.fromkeys(("player", "referee"), tool)
    run = new_run(tmp_path, adapters=adapters, clock=clock)
    for _ in range(2):
        with pytest.raises(Stop, match="95% of the seven-day limit"):
            run.play()
        assert len(seen) == 1
        assert run.record.usage_reports() == reports
        run = Run(run.folder, adapters, clock)


@pytest.mark.parametrize("report", [None, {"unifiedWindows": {}}, window("five_hour", 0.4, 2)])
@pytest.mark.parametrize("failure", ["", "incomplete stream"])
def test_a_claude_call_needs_both_limits_even_on_failure(tmp_path, report, failure):
    seen = []

    def tool(name, model, *args):
        seen.append(name)
        return Answer(reply='{"messages":[]}', model=model, usage=report, failure=failure)

    run = new_run(tmp_path, adapters={"player": tool}, models={"player": "claude-sonnet-5-6"})
    with pytest.raises(Stop, match="both windows"):
        run.play()
    assert len(seen) == 1
    assert run.record.usage_reports() == ([report] if report else [])


def test_a_resume_of_a_finished_run_cannot_create_a_model_tool(stories, monkeypatch):
    run = stories["a"]
    path = run.folder / "record.db"
    before = path.read_bytes()
    monkeypatch.setattr("aiun.run.adapter", None)
    resumed = Run(run.folder)
    resumed.play()
    assert resumed.record.read_only and path.read_bytes() == before


def test_an_invalid_chronicle_interval_fails_before_the_first_call(tmp_path):
    run = new_run(tmp_path, turn={"chronicle_every": 0})
    with pytest.raises(ValueError, match="chronicle_every"):
        run.play()
    assert run.record.rows("calls") == []


def test_the_replay_checks_the_model_as_well_as_the_prompt(tmp_path):
    run = played(tmp_path, years=1)
    path = run.folder / "setup.json"
    settings = json.loads(path.read_text())
    settings["models"]["player"] = "different"
    path.write_text(json.dumps(settings))
    with pytest.raises(Mismatch, match="model of Europe"):
        Run(run.folder, {}).play()


def test_a_missing_later_report_stops_before_the_next_round_and_keeps_the_replies(tmp_path):
    clock = Clock()
    model = "claude-sonnet-5-6"
    complete = Limited(clock)
    names = []

    def tool(name, *request):
        names.append(name)
        answer = complete(name, *request)
        if name == "1998 messages 1 Asia":
            answer.usage = None
        return answer

    run = new_run(tmp_path, years=1, adapters={"player": tool}, models={"player": model}, clock=clock)
    with pytest.raises(Stop, match="both windows"):
        run.play()
    assert names[0] == "1998 messages 1 Europe"
    assert set(names) == {f"1998 messages 1 {player}" for player in PLAYERS}
    assert len(run.record.rows("calls")) == 4
    assert len(run.record.rows("usage")) == 3


# ---------------------------------------------------------------- versions of the rules


def test_a_run_of_another_version_uses_the_code_in_its_own_folder(tmp_path):
    (tmp_path / "setup.json").write_text("{}")  # the first version wrote no number

    def replay() -> subprocess.CompletedProcess:
        command = [sys.executable, "-m", "aiun", "replay", str(tmp_path)]
        return subprocess.run(command, capture_output=True, text=True, timeout=20, cwd=ROOT)

    assert "holds no copy of the code" in replay().stderr
    (tmp_path / "code").mkdir()
    (tmp_path / "code" / "__init__.py").touch()
    (tmp_path / "code" / "__main__.py").write_text("import sys; print('the old code plays', sys.argv[1:])")
    done = replay()
    assert done.returncode == 0 and done.stdout.startswith("the old code plays ['replay',")


def test_a_run_file_needs_the_version_of_this_program(tmp_path):
    old = FIRST.read_text().replace(f"version = {setup.VERSION}", "version = 1")
    (tmp_path / "old.toml").write_text(old)
    with pytest.raises(ValueError, match=f"version {setup.VERSION}"):
        setup.read(tmp_path / "old.toml")
