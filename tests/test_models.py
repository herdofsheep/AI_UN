"""The GPT adapter with a small fake server, the check of the replies of Muse, and runs with several models."""

import json
import os
import re
import sys
import threading
import time

import pytest
from helpers import FIRST, PLAYERS, Clock, new_run, window

from aiun import setup
from aiun.calls import Stop
from aiun.models import Answer, Codex, Muse, Sample, adapter
from aiun.run import Run

SERVER = """#!{python}
import json, os, sys
if sys.argv[1:] == ["features", "list"]:
    print("shell_tool   stable   true\\nchronicle   under development   false")
    sys.exit()
seen = {{"arguments": sys.argv[1:], "home": os.environ["CODEX_HOME"], "key": os.environ.get("OPENAI_API_KEY"),
        "room": os.listdir(), "asked": []}}
for line in sys.stdin:
    asked = json.loads(line)
    seen["asked"].append(asked)
    if asked["method"] == "thread/start":
        thread = {{"thread": {{"id": "t1"}}, "model": asked["params"]["model"]}}
        print(json.dumps({{"id": asked["id"], "result": thread}}), flush=True)
    if asked["method"] == "turn/start":
        json.dump(seen, open({seen!r}, "w"))
        print({messages!r}, flush=True)
"""


def usage(share: float, credits: bool = False) -> dict:
    week = {"usedPercent": share, "windowDurationMins": 10080, "resetsAt": 1_800_200_000}
    limits = {"primary": week, "secondary": None, "credits": {"hasCredits": credits}}
    return {"method": "account/rateLimits/updated", "params": {"rateLimits": limits}}


def said(text: str) -> dict:
    return {"method": "item/completed", "params": {"item": {"type": "agentMessage", "text": text}}}


def done(**error) -> dict:
    return {"method": "turn/completed", "params": {"turn": {"status": "completed", "error": error or None}}}


TOKENS = {"inputTokens": 1200, "cachedInputTokens": 1000, "outputTokens": 40}
REPLY = [said("{}"), {"method": "thread/tokenUsage/updated", "params": {"tokenUsage": {"total": TOKENS}}}, usage(7)]


def lines(*messages) -> str:
    return "\n".join(map(json.dumps, messages))


def test_a_gpt_call_has_no_tools_no_web_and_no_personal_settings(tmp_path, monkeypatch):
    home, tool, seen = tmp_path / "home", tmp_path / "codex", tmp_path / "seen.json"
    home.mkdir()
    entry = {"slug": "gpt-6-luna", "shell_type": "unified_exec", "tool_mode": "code_mode_only"}
    (home / "models_cache.json").write_text(json.dumps({"models": [entry]}))
    tool.write_text(SERVER.format(python=sys.executable, seen=str(seen), messages=lines(*REPLY, done())))
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("OPENAI_API_KEY", "secret")
    monkeypatch.setattr(Codex, "HOME", home)

    codex = Codex("medium")
    answer = codex("1998 orders Asia", "gpt-6-luna", "the frame", "the dispatch", "the question")
    assert (answer.reply, answer.model, answer.failure) == ("{}", "gpt-6-luna", "")
    assert (answer.tokens_in, answer.tokens_cached, answer.tokens_out) == (1200, 1000, 40)

    seen = json.loads(seen.read_text())
    assert (seen["home"], seen["key"], seen["room"]) == (str(home), None, [])
    command = " ".join(seen["arguments"])
    for part in ('web_search="disabled"', "include_environment_context=false", "--disable shell_tool"):
        assert part in command
    assert "chronicle" not in command
    models = json.loads(open(codex.models.name).read())["models"]
    assert models == [entry | Codex.NO_TOOLS] and codex.models.name in command
    thread, turn = seen["asked"][2]["params"], seen["asked"][3]["params"]
    assert (thread["model"], thread["baseInstructions"], thread["ephemeral"]) == ("gpt-6-luna", "the frame", True)
    assert [part["text"] for part in turn["input"]] == ["the dispatch", "the question"] and turn["effort"] == "medium"


def test_a_gpt_reply_reports_the_weekly_limit_and_no_detail_of_this_computer():
    start = {"id": 2, "result": {"model": "gpt-6-luna", "cwd": "/private/place"}}
    answer = Codex.read(lines(start, *REPLY, done()))
    assert answer.usage == {
        "isUsingOverage": False,
        "unifiedWindows": {"chatgpt_seven_day": {"utilization": 0.07, "resetsAt": 1_800_200_000}},
    }
    assert answer.model == "gpt-6-luna" and "/private/place" not in answer.raw
    assert Codex.read(lines(usage(100, credits=True), done())).usage["isUsingOverage"]
    assert not Codex.read(lines(usage(100), done())).usage["isUsingOverage"]


def test_a_gpt_failure_is_not_a_reply_and_a_refusal_is_one():
    assert Codex.read("", "no login").failure == "no login"
    assert Codex.read(lines(*REPLY)).failure == "the tool gave no result"
    assert Codex.read(lines({"id": 2, "error": {"message": "no such model"}})).failure == "no such model"
    assert Codex.read(lines(done(message="too busy", codexErrorInfo="serverOverloaded"))).failure == "too busy"
    refused = Codex.read(lines(done(message="I cannot do this.", codexErrorInfo="bioPolicy")))
    assert (refused.reply, refused.failure) == ("I cannot do this.", "")
    other = {"method": "model/rerouted", "params": {"toModel": "gpt-5"}}
    assert Codex.read(lines({"id": 2, "result": {"model": "gpt-6-luna"}}, other, *REPLY, done())).model == "gpt-5"


# ---------------------------------------------------------------- a model for each player


MIXED = {"Europe": "claude-sonnet-5-6", "Asia": "gpt-6-luna", "Africa": "claude-haiku-5-5", "America": "gpt-6.2-sol"}


def test_a_run_file_can_give_each_player_its_own_model(tmp_path):
    path = tmp_path / "mixed.toml"
    rows = "\n".join(f'{player} = "{model}"' for player, model in MIXED.items())
    path.write_text(f'base = "{FIRST}"\n[models.player]\n{rows}')
    settings = setup.read(path)
    assert [setup.model_of(settings, player) for player in PLAYERS] == list(MIXED.values())
    assert setup.model_of(settings, "referee") == "claude-opus-5-6" and len(setup.models_of(settings)) == 5
    path.write_text(f'base = "{FIRST}"\n[models.player]\nEurope = "claude-sonnet-5-6"')
    with pytest.raises(KeyError, match="each player"):
        setup.read(path)
    with pytest.raises(ValueError, match="no tool for the model 'other'"):
        adapter({"players": {}, "models": {"referee": "other", "player": "other", "effort": "low"}})


class Two:
    """Two subscriptions. A Claude reply reports both of its limits, and a GPT reply only the weekly limit."""

    def __init__(self, clock: Clock):
        self.sample, self.clock, self.asked = None, clock, []
        self.claude = {
            **window("five_hour", 0.1, 5)["unifiedWindows"],
            **window("seven_day", 0.1, 99)["unifiedWindows"],
        }
        self.gpt = window("chatgpt_seven_day", 0.1, 99)["unifiedWindows"]

    def __call__(self, name, model, *texts) -> Answer:
        self.asked.append((name, model))
        answer = self.sample(name, model, *texts)
        windows = self.gpt if model.startswith("gpt-") else self.claude
        answer.usage = {"isUsingOverage": False, "unifiedWindows": windows}
        return answer


def mixed(folder) -> tuple[Run, Two]:
    tool = Two(Clock())
    adapters = dict.fromkeys(("player", "referee"), tool)
    models = {"player": MIXED, "referee": "claude-opus-5-6"}
    run = new_run(folder, "a", adapters=adapters, clock=tool.clock, years=2, models=models)
    tool.sample = Sample(run.world.setup["sample"])
    return run, tool


def test_each_call_goes_to_the_model_of_its_player_and_a_replay_checks_it(tmp_path):
    run, tool = mixed(tmp_path)
    run.play()
    assert tool.asked[0] == ("1998 messages 1 Europe", "claude-sonnet-5-6")  # alone, to show the limits
    for row in run.record.rows("calls"):
        assert row["model"] == MIXED.get(row["actor"], "claude-opus-5-6")
    Run(run.folder, {}).play()


def test_a_chatgpt_limit_stops_the_run_too(tmp_path):
    run, tool = mixed(tmp_path)
    tool.gpt = window("chatgpt_seven_day", 0.9, 99)["unifiedWindows"]
    with pytest.raises(Stop, match="90% of the chatgpt-seven-day limit is used"):
        run.play()
    assert len(tool.asked) == 4


# ---------------------------------------------------------------- Muse

REQUEST = "Rules of the game\n\nThe numbers\n\nGive one JSON object."


def child(*calls, seen=REQUEST, model="muse-ember-1.1") -> str:
    """The log of one child of Muse: its use of tools, what it read, and its tokens."""
    calls = [{"name": name, "args": json.dumps({"path": path})} for name, path in calls]
    events = [
        {"kind": "assistant_tool_calls_committed", "tool_calls": calls},
        {"kind": "tool_result_batch_committed", "results": [{"output": seen}]},
        {"kind": "model_completed", "model": model, "usage": {"input_tokens": 100, "output_tokens": 7}},
        {"kind": "model_completed", "model": model, "usage": {"input_tokens": 150, "output_tokens": 5}},
    ]
    return "\n".join(json.dumps({"payload": {"event": event}}) for event in events)


ASKED, SAID = ("read_file", "rooms/ab12/request.md"), ("write_file", "/work/rooms/ab12/reply.json")


def test_a_reply_of_muse_counts_if_its_child_only_read_the_request_and_wrote_the_reply():
    answer = Muse.read('{"a": 1}', [child(ASKED, SAID, ("submit_result", ""))], "ab12", REQUEST)
    assert (answer.failure, answer.reply, answer.model) == ("", '{"a": 1}', "muse-ember-1.1")
    assert (answer.tokens_in, answer.tokens_out) == (150, 12)
    assert answer.usage["isUsingOverage"] is False


@pytest.mark.parametrize(
    ("logs", "reason"),
    [
        ([child(ASKED, ("web_search", ""), SAID)], "web_search"),
        ([child(ASKED, ("bash", ""), SAID)], "bash"),
        ([child(ASKED, ("read_file", "rooms/cd34/request.md"), SAID)], "read_file"),
        ([child(ASKED, SAID), child(ASKED, ("web_fetch", ""))], "web_fetch"),
        ([child(ASKED, SAID, seen="Rules of the game")], "did not read the whole request"),
        ([], "no log"),
    ],
)
def test_a_reply_of_muse_does_not_count_if_its_child_did_something_else(logs, reason):
    assert reason in Muse.read("{}", logs, "ab12", REQUEST).failure


def test_muse_puts_a_request_in_an_empty_room_and_takes_the_reply(tmp_path, monkeypatch):
    (tmp_path / "next.py").touch()
    monkeypatch.setenv("AIUN_ROOM", str(tmp_path))
    muse = Muse("medium")
    muse.LOGS = tmp_path / "logs"

    def answers():
        while not (found := list(tmp_path.glob("rooms/*/request.md"))):
            time.sleep(0.05)
        room = found[0].parent.name
        log = muse.LOGS / "2026" / "12" / "26" / "chat" / "subagent" / "child" / "session.jsonl"
        log.parent.mkdir(parents=True)
        calls = ("read_file", f"rooms/{room}/request.md"), ("write_file", f"rooms/{room}/reply.json")
        log.write_text(child(*calls, seen=found[0].read_text()) + '\n{"kind": "workflow_child_result_submitted"}')
        (found[0].parent / "reply.json").write_text('{"messages": []}')

    threading.Thread(target=answers).start()
    answer = muse("1998 messages 1 Asia", "muse-ember-1.1", "system", "dispatch", "prompt")
    assert (answer.failure, answer.reply) == ("", '{"messages": []}')
    assert not list(tmp_path.glob("rooms/*"))  # nobody can read the request later


def test_muse_needs_its_room(monkeypatch):
    monkeypatch.delenv("AIUN_ROOM", raising=False)
    with pytest.raises(ValueError, match="AIUN_ROOM"):
        Muse("medium")


def test_the_plan_of_muse_shows_each_line_one_time():
    text = "\n".join(f"{n} " + "é" * (n * 37 % 900) for n in range(400))
    plan = Muse._plan(text)
    lines, seen = (plan + text).split("\n"), []
    for offset, limit in re.findall(r"offset (\d+), limit (\d+)", plan):
        part = lines[int(offset) - 1 : int(offset) - 1 + int(limit)]
        assert len("\n".join(part).encode()) <= Muse.READ
        seen += part
    assert "\n".join(seen) == text
