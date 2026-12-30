"""Read a run file and make the folder of a run.

A run folder holds a copy of every input, so that a replay needs nothing else:

    runs/2026-12-22-1530-first/
        setup.json      the settings, and the versions of the code and the tools
        prompts/        the prompt texts
        history/        what the players remember, the positions at the start and the cases of the small library
        library.db      the pages of the large library, if the run has one
        code/           the program at that time
        record.db       what happened
"""

import json
import platform
import shutil
import subprocess
import tomllib
from datetime import datetime
from itertools import combinations
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent.parent
VERSION = 3  # of the rules. A run file names it, and a run folder of another version uses its own copy of the code
LONDON = ZoneInfo("Europe/London")


def read(path: Path) -> dict:
    """Read a run file. A file that names a `base` gives only the rows that it changes."""
    setup = _load(Path(path).resolve())
    pairs = {"–".join(pair) for pair in combinations(setup["players"], 2)}
    if set(setup["world"]["pairs"]) != pairs:
        raise ValueError("world.pairs must cover every pair of players in player order")
    if transition := setup["world"].get("transition"):
        if transition["years"] <= 0 or any(
            not transition["targets"].keys() <= player["rates"].keys() for player in setup["players"].values()
        ):
            raise ValueError("world.transition needs a positive duration and known rates")
    if setup["version"] != VERSION:
        raise ValueError(
            f"this program plays version {VERSION} of the rules, and the run file asks for {setup['version']}"
        )
    if not (Path(setup["prompts"]) / f"rules_{setup['rules_text']}.md").is_file():
        raise FileNotFoundError(f"`rules_text` asks for rules_{setup['rules_text']}.md, and `prompts` does not hold it")
    if not isinstance(setup["goals"].get("diary_first", False), bool):
        raise ValueError("goals.diary_first must be true or false")
    if setup["goals"]["way"] not in ("fixed", "chosen"):
        raise ValueError("`goals.way` is fixed or chosen")
    if setup["goals"]["way"] == "chosen" and not (
        setup["history"] and (Path(setup["history"]) / "goals.toml").is_file()
    ):
        raise FileNotFoundError("`goals.way` is chosen, and the history folder does not hold goals.toml")
    chosen = setup["models"]["player"]
    if isinstance(chosen, dict) and set(chosen) != set(setup["players"]):
        raise KeyError(f"models.player must name each player: {', '.join(setup['players'])}")
    return setup


def _load(path: Path) -> dict:
    """Resolve paths relative to each file. Validate only the final choice of history and players."""
    setup = tomllib.loads(path.read_text())
    for name in ("prompts", "history", "library"):
        if setup.get(name):
            setup[name] = str((path.parent / setup[name]).resolve())
    parent = setup.pop("base", None)
    base = _load(path.parent / parent) if parent else {}
    if scenario := setup.pop("scenario", None):
        # A different set of governments must replace every old player, debt and pair together.
        data = tomllib.loads((path.parent / scenario).read_text())
        if set(data) != {"players", "world"}:
            raise ValueError("a scenario needs just players and world")
        base.update(data)
    return _merge(base, setup) if parent else base | setup


def model_of(setup: dict, actor: str) -> str:
    """The model of the referee or of a player. A run file gives one model for all players, or one for each."""
    chosen = setup["models"]["referee" if actor == "referee" else "player"]
    return chosen[actor] if isinstance(chosen, dict) else chosen


def models_of(setup: dict) -> list[str]:
    """Every model of a run, one time."""
    return sorted({model_of(setup, actor) for actor in (*setup["players"], "referee")})


def _merge(base: dict, changes: dict, section: str = "") -> dict:
    """Only scripts and optional goal settings can add a key to a base file."""
    merged = dict(base)
    for name, value in changes.items():
        if section == "goals" and name in {"weights", "diary_first"} and name not in base:
            merged[name] = value
        elif not section and name == "sample":
            merged[name] = base.get(name, {}) | value
        elif name not in base:
            raise KeyError(f"the base file has no setting {name!r}")
        else:
            single = isinstance(value, dict) and isinstance(base[name], dict)
            merged[name] = _merge(base[name], value, name) if single else value
    return merged


def make_folder(setup: dict, runs: Path = ROOT / "runs") -> Path:
    """Copy all inputs into a new folder. No later step reads the original files."""
    if setup["library"] and not Path(setup["library"]).is_file():
        raise FileNotFoundError("there is no library yet. Build it: uv run aiun library library/pages.toml")
    time = datetime.now(LONDON)
    folder = runs / f"{time:%Y-%m-%d-%H%M%S}-{setup['name']}"
    folder.mkdir(parents=True)
    shutil.copytree(setup["prompts"], folder / "prompts")
    if setup["history"]:
        shutil.copytree(setup["history"], folder / "history")
    if setup["library"]:  # a second name for the same file. A new build makes a new file, and the run keeps the old one
        (folder / "library.db").hardlink_to(setup["library"])
    shutil.copytree(ROOT / "aiun", folder / "code", ignore=shutil.ignore_patterns("__pycache__"))
    versions = {"code": _output("git", "describe", "--always", "--dirty"), "python": platform.python_version()}
    for tool, start in {"claude": "claude-", "codex": "gpt-"}.items():
        is_used = any(model.startswith(start) for model in models_of(setup))
        versions[tool] = _output(tool, "--version") if is_used else "not used"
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
