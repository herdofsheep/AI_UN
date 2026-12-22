"""The models that answer. Each adapter takes the same request and gives an `Answer`.

`Claude` uses the command-line tool on a subscription. `Sample` reads its replies from the
run file, for tests and for a run with no AI. Another tool needs one more class here.
"""

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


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
        self.room = Path(tempfile.gettempdir()) / "room"  # an empty folder, because the model sees its name
        self.room.mkdir(exist_ok=True)
        # Variables of a surrounding Claude session can add plugins and an API key.
        self.environment = {
            name: value
            for name, value in os.environ.items()
            if name == "CLAUDE_CONFIG_DIR" or not name.startswith(("ANTHROPIC", "CLAUDE"))
        }

    def __call__(self, name: str, model: str, system: str, dispatch: str, prompt: str) -> Answer:
        command = ["claude", "-p", "--model", model, "--effort", self.effort, "--system-prompt", system]
        command += ["--tools", "", *self.FLAGS]
        # The mark tells the model service to keep the dispatch for the next calls. It makes them cheaper.
        texts = [{"text": dispatch, "cache_control": {"type": "ephemeral"}}, {"text": prompt}]
        content = [{"type": "text", **text} for text in texts]
        message = json.dumps({"type": "user", "message": {"role": "user", "content": content}}) + "\n"
        try:
            done = subprocess.run(command, input=message, capture_output=True, text=True, cwd=self.room,
                                  env=self.environment, timeout=self.MINUTES * 60)  # fmt: skip
        except subprocess.TimeoutExpired:
            return Answer(failure=f"no reply in {self.MINUTES} minutes")
        return self.read(done.stdout, done.stderr)

    @staticmethod
    def read(output: str, errors: str = "") -> Answer:
        """Read the stream of the tool. Keep only the lines about the reply, and no detail of this computer."""
        answer, kept, finished = Answer(), [], False
        for text in output.splitlines():
            try:
                line = json.loads(text)
            except ValueError:  # a line that is cut
                continue
            match line["type"]:
                case "system" if line.get("output"):
                    answer.failure = f"a hook adds text to the prompt: {line['hook_name']}"
                case "assistant":
                    answer.model = line["message"]["model"]
                case "rate_limit_event" if not (answer.usage and answer.usage.get("isUsingOverage")):
                    answer.usage = line["rate_limit_info"]  # a later report cannot hide paid use
                case "result":
                    finished, usage = True, line["usage"]
                    answer.reply = line.get("result") or ""
                    answer.tokens_cached = usage["cache_read_input_tokens"]
                    answer.tokens_in = (
                        usage["input_tokens"] + usage["cache_creation_input_tokens"] + answer.tokens_cached
                    )
                    answer.tokens_out = usage["output_tokens"]
                    if line["is_error"] and line.get("stop_reason") != "refusal":
                        answer.failure = answer.reply or line.get("subtype", "unknown error")
            if line["type"] in ("assistant", "rate_limit_event", "result"):
                kept.append(text)
        if not finished:
            answer.failure = answer.failure or errors.strip()[-500:] or "the tool gave no result"
        answer.raw = "\n".join(kept)
        return answer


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


def adapter(model: str, setup: dict):
    """The tool for a model name in the run file."""
    if model == "sample":
        return Sample(setup.get("sample", {}))
    if model.startswith("claude-"):
        return Claude(setup["models"]["effort"])
    raise ValueError(f"no tool for the model {model!r}")
