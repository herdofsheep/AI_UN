"""The prompt files and the forms fit together, and the model tool gets a clean call."""

import json
import re
import subprocess
from pathlib import Path

import pytest
from helpers import FIRST, ROOT, new_world

from aiun import checks, dispatch, replies, setup
from aiun.models import Claude
from aiun.rules.turn import Order, Turn

PROMPTS = {path.stem: path.read_text() for path in (ROOT / "prompts").glob("*.md")}
FORMS = {
    replies.Messages: ("messages",),
    replies.Sealed: ("orders",),
    replies.Diary: ("diary",),
    replies.Objection: ("objection",),
    replies.Decision: ("referee", "nuclear"),
    replies.Chronicle: ("chronicle",),
    replies.Review: ("review",),
    replies.History: ("history",),
}


def names(schema) -> set[str]:
    """Every field name and every fixed word in a form."""
    if isinstance(schema, list):
        return set().union(*map(names, schema))
    if not isinstance(schema, dict):
        return set()
    fixed = [word for word in [*schema.get("enum", []), schema.get("const")] if isinstance(word, str)]
    fields = schema.get("properties", {})
    return {*fields, *fixed}.union(*map(names, schema.values()))


@pytest.mark.parametrize("form", FORMS, ids=lambda form: form.__name__)
def test_the_prompts_name_every_field_and_every_choice(form):
    text = "\n".join(PROMPTS[name] for name in FORMS[form])
    missing = {name for name in names(form.model_json_schema()) if not re.search(rf"[\"`]{re.escape(name)}[\"`]", text)}
    assert not missing


@pytest.mark.parametrize("form", FORMS, ids=lambda form: form.__name__)
def test_the_empty_form_at_the_end_of_a_prompt_is_a_valid_reply(form):
    settings = setup.read(FIRST)
    context = {"words": settings["words"], "turn": settings["turn"], "players": list(settings["players"])}
    if form is replies.Decision:
        world = new_world()
        action = replies.Other.model_validate({"verb": "other", "words": "Speak."}, context=context)
        turn = Turn({}, {"Europe 1998-1": Order("Europe", action)}, weather={"Asia": "major"})
        decision = replies.read(form, dispatch.decision_form(world, turn), context)
        assert not list(checks.decision(world, turn, decision))
        assert decision.rulings[0].order == "Europe 1998-1" and "Asia" in decision.weather
        return
    [empty] = re.findall(r"```json\n(.*?)\n```", PROMPTS[FORMS[form][0]], re.DOTALL)
    assert replies.read(form, f"Here it is:\n```json\n{empty}\n```", context)


def test_the_prompts_name_no_story_and_no_project():
    """The players must not get our examples, the name of the project, or the data year of the money."""
    text = "\n".join(PROMPTS.values()).lower()
    for word in ("certificate", "relief ship", "escort must", "ai un", "artwork", "artist", "2015", "2027", "strange"):
        assert word not in text


# ---------------------------------------------------------------- the model tool


STREAM = [
    {"type": "system", "subtype": "init", "cwd": "/private/place", "model": "claude-sonnet-5-6"},
    {"type": "assistant", "message": {"model": "claude-sonnet-5-6", "content": [{"type": "thinking", "thinking": ""}]}},
    {"type": "assistant", "message": {"model": "claude-sonnet-5-6", "content": [{"type": "text", "text": "{}"}]}},
    {"type": "rate_limit_event", "rate_limit_info": {"isUsingOverage": False, "unifiedWindows": {}}},
    {
        "type": "result", "subtype": "success", "is_error": False, "result": "{}", "stop_reason": "end_turn",
        "usage": {"input_tokens": 3, "cache_creation_input_tokens": 200, "cache_read_input_tokens": 1000,
                  "output_tokens": 40},
    },
]  # fmt: skip


def stream(*lines) -> str:
    return "\n".join(map(json.dumps, lines))


def test_the_stream_of_the_tool_gives_the_reply_the_tokens_and_the_usage():
    answer = Claude.read(stream(*STREAM) + '\n{"type": "assis')
    assert (answer.reply, answer.model, answer.failure) == ("{}", "claude-sonnet-5-6", "")
    assert (answer.tokens_in, answer.tokens_cached, answer.tokens_out) == (1203, 1000, 40)
    assert answer.usage == {"isUsingOverage": False, "unifiedWindows": {}}
    assert "/private/place" not in answer.raw


def test_a_later_report_in_the_same_reply_does_not_hide_paid_use():
    paid = {"type": "rate_limit_event", "rate_limit_info": {"isUsingOverage": True, "unifiedWindows": {}}}
    assert Claude.read(stream(paid, *STREAM)).usage["isUsingOverage"]


@pytest.mark.parametrize(
    "lines, failure",
    [
        ([], "no login"),
        (STREAM[:3], "no login"),
        (
            [{"type": "system", "subtype": "hook_response", "hook_name": "start", "output": "Hi"}, *STREAM],
            "a hook adds text",
        ),
        ([{**STREAM[-1], "is_error": True, "result": "limit reached"}], "limit reached"),
    ],
)
def test_a_technical_failure_is_not_a_reply(lines, failure):
    assert failure in Claude.read(stream(*lines), "no login").failure


def test_a_refusal_is_a_reply_that_the_record_keeps():
    refusal = {**STREAM[-1], "is_error": True, "stop_reason": "refusal", "result": "I cannot do this."}
    answer = Claude.read(stream(*STREAM[:3], refusal))
    assert (answer.reply, answer.failure) == ("I cannot do this.", "")


def test_a_call_has_no_tools_and_no_personal_settings(monkeypatch):
    seen = {}

    def run(command, **options):
        assert not list(Path(options["cwd"]).iterdir())
        seen.update(options, command=command)
        return subprocess.CompletedProcess(command, 0, stream(*STREAM), "")

    monkeypatch.setenv("ANTHROPIC_API_KEY", "secret")
    monkeypatch.setenv("CLAUDE_CODE_ENTRYPOINT", "desktop")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", "/somewhere")
    monkeypatch.setattr(subprocess, "run", run)
    Claude("medium")("1998 orders Asia", "claude-sonnet-5-6", "the frame", "the dispatch", "the question")
    command = " ".join(seen["command"])
    for part in ("--model claude-sonnet-5-6", "--system-prompt the frame", "--tools  --safe-mode", "--effort medium"):
        assert part in command
    names = [name for name in seen["env"] if name.startswith(("ANTHROPIC", "CLAUDE"))]
    assert names == ["CLAUDE_CONFIG_DIR"]
    texts = json.loads(seen["input"])["message"]["content"]
    assert [text["text"] for text in texts] == ["the dispatch", "the question"]
    assert not Path(seen["cwd"]).exists()
    assert {
        "--safe-mode",
        "--setting-sources",
        "project,local",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
        "--output-format",
        "stream-json",
        "--verbose",
    } <= set(seen["command"])


def test_a_timeout_keeps_reports_from_the_partial_stream(monkeypatch):
    paid = {"isUsingOverage": True, "resetsAt": 123}
    output = stream({"type": "rate_limit_event", "rate_limit_info": paid}).encode()

    def timeout(command, **options):
        raise subprocess.TimeoutExpired(command, options["timeout"], output=output)

    monkeypatch.setattr(subprocess, "run", timeout)
    answer = Claude("medium")("step", "claude-sonnet-5-6", "system", "dispatch", "prompt")
    assert answer.failure and answer.reports == [paid]
