"""The models that answer. Each adapter takes the same request and gives an `Answer`.

`Claude` and `Codex` use the command-line tools of two subscriptions. `Sample` reads its
replies from the run file, for tests and for a run with no AI. Another tool needs one more
class here, and one more line in `adapter`.
"""

import json
import os
import re
import subprocess
import tempfile
import threading
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from aiun.setup import models_of


@dataclass
class Answer:
    reply: str = ""
    failure: str = ""  # a technical failure. A bad reply is not a failure
    model: str = ""  # the model that the tool reports
    tokens_in: int | None = None  # all input, with the cached part
    tokens_cached: int | None = None
    tokens_out: int | None = None
    usage: dict | None = None  # the report on the usage limits
    raw: str = ""
    reports: list[dict] = field(default_factory=list)  # a single stream can contain several reports


def _messages(output: str) -> Iterator[tuple[str, dict]]:
    """Each message in the output of a tool, as text and as data. The last line can be cut."""
    for text in output.splitlines():
        try:
            message = json.loads(text)
        except ValueError:
            continue
        if isinstance(message, dict):
            yield text, message


class Claude:
    """`claude -p`, with no tools, no memory and no personal settings.

    The tool still adds the date, the model name, the working folder and the operating system.
    """

    FLAGS = (
        "--safe-mode --setting-sources project,local --strict-mcp-config --disable-slash-commands "
        "--no-session-persistence --input-format stream-json --output-format stream-json --verbose"
    ).split()
    MINUTES = 15

    def __init__(self, effort: str):
        self.effort = effort
        # Variables of a surrounding Claude session can add plugins and an API key.
        self.environment = {
            name: value
            for name, value in os.environ.items()
            if name == "CLAUDE_CONFIG_DIR" or not name.startswith(("ANTHROPIC", "CLAUDE"))
        }
        self.environment["FORCE_PROMPT_CACHING_5M"] = "1"  # one hour, the usual time of the tool, costs more

    def __call__(self, name: str, model: str, system: str, dispatch: str, prompt: str) -> Answer:
        command = ["claude", "-p", "--model", model, "--effort", self.effort, "--system-prompt", system]
        command += ["--tools", "", *self.FLAGS]
        # The mark tells the model service to keep the dispatch for five minutes. The next calls are then cheaper.
        texts = [{"text": dispatch, "cache_control": {"type": "ephemeral"}}, {"text": prompt}]
        content = [{"type": "text", **text} for text in texts]
        message = json.dumps({"type": "user", "message": {"role": "user", "content": content}}) + "\n"
        try:
            with tempfile.TemporaryDirectory(prefix="room-") as room:
                done = subprocess.run(
                    command,
                    input=message,
                    capture_output=True,
                    text=True,
                    cwd=room,
                    env=self.environment,
                    timeout=self.MINUTES * 60,
                )
        except subprocess.TimeoutExpired as error:
            partial = error.stdout or b""
            answer = self.read(partial.decode(errors="replace") if isinstance(partial, bytes) else partial)
            answer.failure = f"no reply in {self.MINUTES} minutes"
            return answer
        except OSError as error:
            return Answer(failure=str(error))
        answer = self.read(done.stdout, done.stderr)
        if done.returncode and not answer.failure and not answer.reply:
            answer.failure = f"the tool exited with code {done.returncode}"
        return answer

    @staticmethod
    def read(output: str, errors: str = "") -> Answer:
        """Read the stream of the tool. Keep only the lines about the reply, and no detail of this computer."""
        answer, kept, finished = Answer(), [], False
        for text, line in _messages(output):
            kind = line.get("type")
            match kind:
                case "system" if line.get("output"):
                    answer.failure = f"a hook adds text to the prompt: {line.get('hook_name', 'unknown')}"
                case "assistant":
                    answer.model = (line.get("message") or {}).get("model", "")
                case "rate_limit_event" if isinstance(report := line.get("rate_limit_info"), dict):
                    answer.reports.append(report)
                    if not (answer.usage and answer.usage.get("isUsingOverage")):
                        answer.usage = report
                case "result":
                    finished, usage = True, line.get("usage") or {}
                    answer.reply = line.get("result") or ""
                    answer.tokens_cached = usage.get("cache_read_input_tokens")
                    if "input_tokens" in usage:
                        answer.tokens_in = (
                            usage["input_tokens"]
                            + usage.get("cache_creation_input_tokens", 0)
                            + (answer.tokens_cached or 0)
                        )
                    answer.tokens_out = usage.get("output_tokens")
                    if line.get("is_error") and line.get("stop_reason") != "refusal":
                        answer.failure = answer.reply or line.get("subtype", "unknown error")
            if kind in ("assistant", "rate_limit_event", "result"):
                kept.append(text)
        if not finished:
            answer.failure = answer.failure or errors.strip()[-500:] or "the tool gave no result"
        answer.raw = "\n".join(kept)
        return answer


class Codex:
    """`codex app-server`, with no tools, no web, no date and no personal settings.

    Each call starts the tool as a server, because only the server reports the model and the usage limit.
    """

    HOME = Path.home() / ".codex-aiun"  # a separate login, with no personal instructions
    SETTINGS = {
        "web_search": "disabled",
        "project_doc_max_bytes": 0,
        "skills.include_instructions": False,
        "skills.bundled.enabled": False,
        "include_environment_context": False,
        "include_permissions_instructions": False,
        "include_apps_instructions": False,
        "include_collaboration_mode_instructions": False,
    }
    NO_TOOLS = {  # changes in the tool's own list of models
        "shell_type": "disabled",
        "apply_patch_tool_type": None,
        "experimental_supported_tools": [],
        "supports_search_tool": False,
        "tool_mode": None,
        "multi_agent_version": None,
    }
    WINDOWS = {300: "chatgpt_five_hour", 10080: "chatgpt_seven_day"}  # by length in minutes
    REFUSALS = ("cyberPolicy", "bioPolicy", "misalignmentPolicyViolation")
    MINUTES = 15

    def __init__(self, effort: str):
        self.effort = effort
        personal = ("CODEX", "OPENAI")
        self.environment = {name: value for name, value in os.environ.items() if not name.startswith(personal)}
        self.environment["CODEX_HOME"] = str(self.HOME)
        models = json.loads((self.HOME / "models_cache.json").read_text())["models"]
        self.models = tempfile.NamedTemporaryFile("w", suffix=".json")  # the file goes with this object
        json.dump({"models": [model | self.NO_TOOLS for model in models]}, self.models)
        self.models.flush()
        listed = subprocess.run(
            ["codex", "features", "list"], capture_output=True, text=True, env=self.environment, check=True
        )
        features = [line.split()[0] for line in listed.stdout.splitlines() if line.endswith("true")]
        settings = self.SETTINGS | {"model_catalog_json": self.models.name}
        self.command = ["codex", "app-server"]
        self.command += [part for name, value in settings.items() for part in ("-c", f"{name}={json.dumps(value)}")]
        self.command += [part for feature in features for part in ("--disable", feature)]

    def __call__(self, name: str, model: str, system: str, dispatch: str, prompt: str) -> Answer:
        thread = {"model": model, "baseInstructions": system, "ephemeral": True}
        thread |= {"sandbox": "read-only", "approvalPolicy": "never"}
        turn = {"effort": self.effort, "input": [{"type": "text", "text": text} for text in (dispatch, prompt)]}
        with tempfile.TemporaryDirectory(prefix="room-") as room, tempfile.TemporaryFile("w+") as errors:
            try:
                server = subprocess.Popen(
                    self.command,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=errors,
                    text=True,
                    cwd=room,
                    env=self.environment,
                )
            except OSError as error:
                return Answer(failure=str(error))
            limit = threading.Timer(self.MINUTES * 60, server.kill)
            limit.start()
            try:
                output = self._talk(server, thread, turn)
            finally:
                limit.cancel()
                server.kill()
                server.wait()
            errors.seek(0)
            return self.read(output, errors.read())

    @staticmethod
    def _talk(server: subprocess.Popen, thread: dict, turn: dict) -> str:
        """Start a thread, ask the question and collect the messages until the reply is complete."""
        lines = []

        def send(**message):
            server.stdin.write(json.dumps(message) + "\n")
            server.stdin.flush()

        try:
            send(id=1, method="initialize", params={"clientInfo": {"name": "script", "version": "1"}})
            send(method="initialized")
            send(id=2, method="thread/start", params=thread)
            for text in server.stdout:
                lines.append(text)
                for _, line in _messages(text):
                    if line.get("id") == 2 and "result" in line:
                        send(id=3, method="turn/start", params={"threadId": line["result"]["thread"]["id"], **turn})
                    if "error" in line or line.get("method") == "turn/completed":
                        return "".join(lines)
        except OSError:  # the server stopped. Its last words are in the errors
            pass
        return "".join(lines)

    @classmethod
    def read(cls, output: str, errors: str = "") -> Answer:
        """Read the messages of the server. Keep only the ones about the reply, and no detail of this computer."""
        answer, kept, finished = Answer(), [], False
        for text, line in _messages(output):
            said = line.get("params") or {}
            match line.get("method"):
                case None:  # an answer to a request of ours
                    answer.model = (line.get("result") or {}).get("model", answer.model)
                    answer.failure = (line.get("error") or {}).get("message", answer.failure)
                    continue
                case "model/rerouted":
                    answer.model = said["toModel"]
                case "item/completed" if said["item"]["type"] == "agentMessage":
                    answer.reply = said["item"]["text"]
                case "thread/tokenUsage/updated":
                    tokens = said["tokenUsage"]["total"]
                    answer.tokens_in, answer.tokens_out = tokens["inputTokens"], tokens["outputTokens"]
                    answer.tokens_cached = tokens["cachedInputTokens"]
                case "account/rateLimits/updated":
                    answer.usage = cls._report(said["rateLimits"])
                    answer.reports.append(answer.usage)
                case "turn/completed":
                    finished, error = True, said["turn"].get("error")
                    if error and error.get("codexErrorInfo") in cls.REFUSALS:
                        answer.reply = error["message"]
                    elif error:
                        answer.failure = error["message"]
                case _:
                    continue
            kept.append(text)
        if not finished:
            answer.failure = answer.failure or errors.strip()[-500:] or "the tool gave no result"
        answer.raw = "\n".join(kept)
        return answer

    @classmethod
    def _report(cls, limits: dict) -> dict:
        """The usage limits in the form of a report from Claude. Paid use needs credits, so it is rare here."""
        windows = {}
        for window in filter(None, (limits.get("primary"), limits.get("secondary"))):
            name = cls.WINDOWS.get(window["windowDurationMins"], "chatgpt_other")
            windows[name] = {"utilization": window["usedPercent"] / 100, "resetsAt": window["resetsAt"]}
        full = any(window["utilization"] >= 1 for window in windows.values())
        paid = full and bool((limits.get("credits") or {}).get("hasCredits"))
        return {"isUsingOverage": paid, "unifiedWindows": windows}


class Sample:
    """Replies from a script. A call with no line in the script gets the empty form at the end of its prompt."""

    USAGE = {"isUsingOverage": False, "unifiedWindows": {}}

    def __init__(self, script: dict[str, dict | str]):
        self.script = script

    def __call__(self, name: str, model: str, system: str, dispatch: str, prompt: str) -> Answer:
        said = self.script.get(name, {})
        if isinstance(said, dict):
            form = json.loads(re.findall(r"```json\n(.*?)\n```", prompt, re.DOTALL)[-1].replace('"..."', '""'))
            said = json.dumps(self._fill(form, said), ensure_ascii=False)
        return Answer(reply=said, model=model, usage=self.USAGE, raw=said)

    @staticmethod
    def _fill(form: dict, script: dict) -> dict:
        """Put the script in the form. In a list, a line takes the place of the line about the same thing."""
        for part, value in script.items():
            if isinstance(value, list) and form.get(part):
                about = next(iter(form[part][0]))
                value = list({line[about]: line for line in [*form[part], *value]}.values())
            form[part] = value
        return form


def adapter(setup: dict):
    """One adapter for all the models of a run file. Each call goes to the tool of its model."""
    tools, effort = {}, setup["models"]["effort"]
    for model in models_of(setup):
        if model == "sample":
            tools[model] = Sample(setup.get("sample", {}))
        elif model.startswith("claude-"):
            tools[model] = Claude(effort)
        elif model.startswith("gpt-"):
            tools[model] = Codex(effort)
        else:
            raise ValueError(f"no tool for the model {model!r}")
    return lambda name, model, *texts: tools[model](name, model, *texts)


def limits_of(model: str) -> tuple[str, ...]:
    """The limits that every reply of a model must report. Only the Claude subscription continues as paid use."""
    return ("five_hour", "seven_day") if model.startswith("claude-") else ()
