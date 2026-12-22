"""Read a run file and make the folder of a run.

A run folder holds a copy of every input, so that a replay needs nothing else:

    runs/2026-12-22-1530-first/
        setup.json      the settings, and the versions of the code and the tools
        prompts/        the prompt texts
        history/        the history folder of each player, and its source texts
        record.db       what happened
"""

import json
import platform
import shutil
import subprocess
import tomllib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent.parent
LONDON = ZoneInfo("Europe/London")


def read(path: Path) -> dict:
    """Read a run file. A file that names a `base` gives only the rows that it changes."""
    path = Path(path).resolve()
    setup = tomllib.loads(path.read_text())
    for name in ("prompts", "history"):
        if setup.get(name):
            setup[name] = str((path.parent / setup[name]).resolve())
    if base := setup.pop("base", None):
        setup = _merge(read(path.parent / base), setup)
    return setup


def _merge(base: dict, changes: dict) -> dict:
    """Change single rows. A row that the base does not have is a spelling mistake, except in `sample`."""
    merged = dict(base)
    for name, value in changes.items():
        if name == "sample":
            merged[name] = base.get(name, {}) | value
        elif name not in base:
            raise KeyError(f"the base file has no setting {name!r}")
        else:
            merged[name] = _merge(base[name], value) if isinstance(value, dict) else value
    return merged


def make_folder(setup: dict, runs: Path = ROOT / "runs") -> Path:
    """Copy all inputs into a new folder. No later step reads the original files."""
    time = datetime.now(LONDON)
    folder = runs / f"{time:%Y-%m-%d-%H%M%S}-{setup['name']}"
    folder.mkdir(parents=True)
    shutil.copytree(setup["prompts"], folder / "prompts")
    if setup["history"]:
        shutil.copytree(setup["history"], folder / "history")
    versions = {
        "code": _output("git", "describe", "--always", "--dirty"),
        "claude": _output("claude", "--version"),
        "python": platform.python_version(),
    }
    saved = {**setup, "made": f"{time:%Y-%m-%d %H:%M %Z}", "versions": versions}
    (folder / "setup.json").write_text(json.dumps(saved, ensure_ascii=False, indent=2))
    return folder


def open_folder(folder: Path) -> dict:
    return json.loads((folder / "setup.json").read_text())


def _output(*command: str) -> str:
    try:
        return subprocess.run(command, capture_output=True, text=True, cwd=ROOT, timeout=20).stdout.strip() or "unknown"
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
