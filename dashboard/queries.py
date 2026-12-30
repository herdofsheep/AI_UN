"""Every question that the dashboard asks about a saved run. Nothing here knows Streamlit.

A saved run is only read. Its numbers come from the `changes` table, and its texts from
`events` and `calls`. Most answers are tables with one row for each fact.
"""

import csv
import json
import re
from collections import defaultdict
from datetime import datetime
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

import pandas as pd

from aiun import dispatch, rules, setup
from aiun.record import Event, Record
from aiun.replies import json_part
from aiun.rules import goals as wants
from aiun.rules.turn import Turn
from aiun.setup import LONDON, ROOT
from aiun.world import LEDGER, READERS, World, rebuild, start

RUNS, FIRST = ROOT / "runs", ROOT / "experiments" / "continents.toml"
HERE = Path(__file__).parent
NEW_REGISTERS = ("policies", "made_rules", "uses", "spoils", "matters", "debts", "powers")  # an older run has none
STEPS = ("history", "goals", "messages", "orders", "decision", "diary", "chronicle", "objections", "review")


def folders() -> list[Path]:
    """The folder of every run, the newest first."""
    return sorted((path.parent for path in RUNS.glob("*/record.db")), reverse=True)


class SavedRun:
    def __init__(self, folder: Path):
        self.setup, self.name = setup.open_folder(folder), folder.name
        self.players: list[str] = list(self.setup["players"])
        record = Record(folder / "record.db", read_only=True)
        self.events = record.events = record.saved_events()  # the registers of a world look up its events
        self.calls = record.rows("calls")
        self.failures, self.reports = record.rows("failures"), record.rows("usage")
        self.changes, self.draws, self.notices = (record.rows(name) for name in ("changes", "draws", "notices"))
        self.years = [event.year for event in self.events if event.kind == "year complete"]
        self.finished = record.finished
        self.worlds = _worlds(self.setup, record, self.changes, {self.setup["start_year"], *self.years})
        self.fixed_text = "\n".join(dispatch.Prompts(folder / "prompts").texts.values())

    def of_kind(self, *kinds: str, year: int | None = None) -> list[Event]:
        return [e for e in self.events if e.kind in kinds and e.year in self.years and year in (None, e.year)]


def _worlds(settings: dict, record: Record, changes: list[dict], years) -> dict[int, World]:
    """The state of the world at the end of each of these years."""
    worlds = {}
    for year, state in rebuild(changes).items():
        if year in years:
            world = worlds[year] = World(settings, record)
            world.year, world.state = year, dict.fromkeys(NEW_REGISTERS, {}) | state
    return worlds


# ---------------------------------------------------------------- the timeline and the map


def trend(run: SavedRun) -> dict[int, World]:
    """The same years with no orders, no climate events and no wars. The climate strength is that of the run."""
    strength = next(iter(run.worlds.values())).strength
    # Older runs lack some rules. Never introduce players or debts from a different experiment.
    settings = run.setup if "USA" in run.players else _under(run.setup, setup.read(FIRST))
    if "version" not in run.setup:  # the first version had no force and no deaths but nuclear ones
        settings["rules"]["deaths"] = dict.fromkeys(settings["rules"]["deaths"], 0)
    calm = settings["rules"] | {"chance": False}
    calm["climate"] = calm["climate"] | {"strength": [strength, strength]}
    world = World(settings | {"rules": calm}, Record(":memory:", (*run.players, *READERS)))
    start(world)
    for year in run.years:
        world.year, turn = year, Turn({}, {})
        rules.settle(world, turn)
        rules.apply(world, turn)
    return _worlds(world.setup, world.record, world.record.rows("changes"), run.worlds)


def _under(settings: dict, defaults: dict) -> dict:
    """The settings, with a default for each one that is missing."""
    missing = {key: value for key, value in defaults.items() if key not in settings}
    return missing | {
        key: _under(value, defaults[key]) if isinstance(value, dict) and isinstance(defaults.get(key), dict) else value
        for key, value in settings.items()
    }


def war_of(event: Event) -> str:
    """The key of a war in the register. The first version used the pair of players."""
    return event.data.get("war") or event.data["pair"]


def ledger(worlds: dict[int, World]) -> pd.DataFrame:
    """All values of the ledger, with one row for each year and player."""
    return pd.DataFrame(
        {"year": year, "player": player, **{name: world.value(player, name) for name in LEDGER}}
        for year, world in worlds.items()
        for player in world.players
    )


def climate(worlds: dict[int, World]) -> pd.DataFrame:
    return pd.DataFrame(
        {"year": year, "warming": world.warming, "CO2": world.rest_co2 + sum(p["co2"] for p in world.players.values())}
        for year, world in worlds.items()
    )


def marks(run: SavedRun) -> pd.DataFrame:
    """Wars, climate events and falls of a government: when, where, what and how large (1 to 3)."""
    rows = []
    for event in run.events:
        if event.year not in run.years:
            continue
        world, data = run.worlds[event.year], event.data
        match event.kind:
            case "war" if world.wars[war_of(event)]["until"] is None:
                found = data.get("players") or data["pair"].split("–"), "War between players", 3
            case "clash" if "pair" in data:
                found = data["pair"].split("–"), "War between players", 1
            case "nuclear losses":
                found = [data["player"]], "War between players", 3
            case "war inside" if world.players[data["player"]]["internal_war_until"] >= event.year:
                found = [data["player"]], "War inside a region", 2
            case "climate event":
                found = [data["player"]], "Climate event", ("minor", "major", "catastrophe").index(data["size"]) + 1
            case "tipping point":
                found = ["World"], "Climate event", 3
            case "fall":
                found = [data["player"]], "Fall of a government", 2
            case _:
                continue
        rows += [
            {"year": event.year, "place": place, "mark": found[1], "size": found[2], "text": event.text}
            for place in found[0]
        ]
    return pd.DataFrame(rows, columns=["year", "place", "mark", "size", "text"])


def tiles(run: SavedRun, year: int) -> pd.DataFrame:
    """Each letter on the map is one tile. Each player has 100 tiles for 100% of its land."""
    letters = {"e": "Europe", "a": "Asia", "f": "Africa", "m": "America"}
    path = HERE / "map.txt"
    if "USA" in run.players:
        letters = {"u": "USA", "c": "China", "e": "Europe", "r": "Russia"}
        path = HERE / "four.txt"
    rows = []
    for y, line in enumerate(path.read_text().splitlines()):
        rows += [{"x": x, "y": y, "player": letters[letter]} for x, letter in enumerate(line) if letter != " "]
    lands = {}
    for name, p in run.worlds[year].players.items():
        forest, farmland, built = round(p["forest"]), round(p["farmland"]), int(p["built"])
        rest = 100 - forest - farmland - built
        lands[name] = iter(
            ["Forest"] * forest + ["Farmland"] * farmland + ["Desert, ice and other"] * rest + ["Built land"] * built
        )
    return pd.DataFrame({**row, "land": next(lands[row["player"]])} for row in rows)


def dice(run: SavedRun) -> pd.DataFrame:
    """Every use of chance, with its chances and its outcome."""
    rows = []
    for row in run.draws:
        chances, (_, _, what, who) = json.loads(row["chances"]), row["key"].split("/")
        if isinstance(chances, dict):
            chances = ", ".join(f"{name} {chance:.1%}" for name, chance in chances.items())
        else:
            chances = "from {} to {}".format(*chances)
        outcome = f"{float(row['outcome']):.2f}" if what == "climate strength" else row["outcome"]
        rows.append((row["year"], what, who, chances, round(row["draw"], 4), outcome))
    return pd.DataFrame(rows, columns=["year", "what", "where", "chances", "draw", "outcome"])


# ---------------------------------------------------------------- one year


def _first_step(run: SavedRun, reader: str) -> str:
    if reader == "referee":
        return "decision"
    return "messages 1" if run.setup["turn"]["message_rounds"] else "orders"


def dispatch_of(run: SavedRun, year: int, reader: str) -> str:
    step = _first_step(run, reader)
    return next((c["dispatch"] for c in run.calls if (c["year"], c["step"], c["actor"]) == (year, step, reader)), "")


def seen(run: SavedRun, year: int, reader: str, *steps: str) -> list[Event]:
    """The events of these steps that a reader could see in one year."""
    return [e for e in run.events if e.year == year and e.step.startswith(steps) and reader in e.readers]


ACTS = ("vote", "answer", "agreement", "offer", "declaration", "resolution", "policy", "withdrawal", "leaving",
        "restriction lifted", "ruling", "nuclear attack", "debt", "people decide")  # fmt: skip


def acts(run: SavedRun, year: int, player: str) -> list[Event]:
    """What a player did in one year, with the result of each order."""

    def by(event: Event) -> tuple:
        return event.actor, event.data.get("player"), *event.data.get("players", ()), *event.data.get("votes", ())

    return [event for event in run.of_kind(*ACTS, year=year) if player in by(event)]


LIVES = ("economy", "people", "rich", "fall", "war", "war inside", "displaced", "homes", "camps", "move", "deaths",
         "climate event", "people decide", "spoils", "empty region")  # fmt: skip


def lives(run: SavedRun, year: int, player: str) -> list[Event]:
    """What the people of a region went through in one year. The record names the region in each of these texts."""
    return [event for event in run.of_kind(*LIVES, year=year) if player in event.text]


def causes(run: SavedRun, who: str = "people") -> pd.DataFrame:
    """What turned the people or the rich against their government in each year, in % of them. Below zero, it won
    them back."""
    rows = [
        {"year": event.year, "player": event.data["player"], "cause": cause, "points": points}
        for event in run.of_kind(who)
        for cause, points in event.data["causes"].items()
    ]
    return pd.DataFrame(rows, columns=["year", "player", "cause", "points"])


def changes(run: SavedRun, year: int) -> pd.DataFrame:
    """Each number and word of the state that changed in one year, with the reason and the events behind it."""
    rows = []
    for row in run.changes:
        old, new, (*path, name) = json.loads(row["old"]), json.loads(row["new"]), row["path"].split("/")
        if row["year"] != year or isinstance(old, dict | list) or isinstance(new, dict | list):
            continue
        because = " ".join(_name(run.events[number - 1]) for number in json.loads(row["because"]))
        rows.append({"where": "/".join(path).removeprefix("players/") or "world", "what": name.replace("_", " "),
                     "before": _short(old), "after": _short(new), "unit": row["unit"] or "", "reason": row["reason"],
                     "because of": because})  # fmt: skip
    return pd.DataFrame(rows, columns=["where", "what", "before", "after", "unit", "reason", "because of"])


def _name(event: Event) -> str:
    return f"#{event.public}" if event.public else f"[{event.id}]"


def _short(value) -> str:
    return "" if value is None else f"{value:,.4g}" if isinstance(value, float) else str(value)


# ---------------------------------------------------------------- what the players say


def _place(players, key: tuple[int, str, str]) -> tuple:
    """The place of a reply in a run. The players reply to one step at the same time, so they have a fixed order."""
    year, step, actor = key
    return year, STEPS.index(step.split()[0]), step, [*players, "referee"].index(actor)


def answers(run: SavedRun) -> list[tuple[dict, dict]]:
    """Each call with its last valid reply, in the order of the run."""
    absent = {(event.year, event.step, event.actor) for event in run.of_kind("absent")}
    final = {(c["year"], c["step"], c["actor"]): c for c in run.calls if c["year"] in run.years}
    valid = []
    for key in sorted(final.keys() - absent, key=lambda key: _place(run.players, key)):
        try:
            valid.append((final[key], json.loads(json_part(final[key]["reply"]))))
        except ValueError:  # the run stopped at a bad reply of the referee
            continue
    return valid


def said(run: SavedRun) -> pd.DataFrame:
    """Every text of every player, with its kind and its reader, in the order of the run."""
    rows = []
    for call, reply in answers(run):
        if call["actor"] == "referee":
            continue

        def add(kind: str, words: str | None, to: str = "", call=call):
            if words:
                rows.append((call["year"], call["step"], call["actor"], kind, to, words))

        for message in reply.get("messages", []):
            public = message["to"] == "all"
            add("public message" if public else "private message", message["text"], message["to"])
        for choice in reply.get("goals", []):
            add("reason for a goal", choice["why"])
        add("private line", reply.get("private_line"))
        for action in reply.get("actions", []):
            add("secret order" if action.get("secret") else "order", action["words"], action["verb"])
        for part in ("answers", "votes", "people", "peace"):
            for answer in reply.get(part, []):
                add("answer", answer.get("words"), part)
        add("diary", reply.get("diary"))
        add("objection", reply.get("objection"))
    return pd.DataFrame(rows, columns=["year", "step", "player", "kind", "to", "words"])


def goals(run: SavedRun, year: int, player: str) -> list[dict]:
    """The goals that a player read in this year. A demand has a `cause`, and it starts in the year after its count."""
    if run.setup.get("goals", {}).get("way") != "chosen":
        return [{"goal": goal} for goal in run.setup["players"][player]["goals"]]
    chosen, demands = (
        wants.of(run.worlds[when], player)[part] if when in run.worlds else []
        for when, part in ((year, "chosen"), (year - 1, "demands"))
    )
    return wants.in_force({"chosen": chosen, "demands": demands}, run.setup["goals"]["count"])


def goals_by_year(run: SavedRun, player: str) -> pd.DataFrame:
    """One row for each goal and year, with its place in the list."""
    rows = [
        (year, item["goal"], place, item.get("cause", ""), item.get("by", "people") if "cause" in item else "")
        for year in run.years
        for place, item in enumerate(goals(run, year, player), 1)
    ]
    return pd.DataFrame(rows, columns=["year", "goal", "place", "cause", "by"])


def choices(run: SavedRun, player: str) -> pd.DataFrame:
    """Each goal that a government chose: its reason, and the survey or the past behind the goal."""
    rows = [
        {"year": event.year, "place": place, **item}
        for event in run.of_kind("goals")
        if event.actor == player
        for place, item in enumerate(event.data["goals"], 1)
    ]
    origin = ["origin"] if any("origin" in r for r in rows) else []
    return pd.DataFrame(rows, columns=["year", "place", "goal", *origin, "why", "evidence", "source"])


def mismatches(run: SavedRun) -> pd.DataFrame:
    """The private list of the referee: words that do not agree with the private line of the same year."""
    rows = []
    for event in run.of_kind("mismatch"):
        statement, line = (f"{_name(run.events[n - 1])} {run.events[n - 1].text}" for n in event.because)
        year = run.events[event.because[0] - 1].year
        rows.append((year, event.data["player"], statement, line, event.text))
    return pd.DataFrame(rows, columns=["year", "player", "said", "line", "why"])


COMMON = set(
    "a about after all also an and any are as at be been before but by can do each every for from has have he her his "
    "i if in into is it its more must my no not of on one or our out she should so than that the their them then there "
    "these they this those to under until up us was we were what when which who will with would you your".split()
)


@lru_cache(maxsize=32)
def phrases(run: SavedRun, most: int = 60) -> pd.DataFrame:
    """Names of two words, and longer phrases, that come back: who used each one first, and who used it later.

    Players who use a phrase in the same step do not see each other, so each of them is the first.
    A phrase from the prompts or the goals does not count.
    """
    listed = [goal for player in run.setup["players"].values() for goal in player["goals"]]
    listed += [item["goal"] for player in run.players for item in goals_by_year(run, player).to_dict("records")]
    known = " ".join([*listed, run.fixed_text]).lower()
    uses, form = defaultdict(dict), {}
    for row in said(run).itertuples():
        words = re.findall(r"[^\W_]+(?:[’'-][^\W_]+)*", row.words)
        ends = [place for place, word in enumerate(words) if word.lower() not in COMMON]
        for first, last in ((a, b) for a in ends for b in ends if a < b < a + 8):
            part = words[first : last + 1]
            if len(part) > 2 or all(word[0].isupper() for word in part):
                key = " ".join(part).lower()
                form.setdefault(key, " ".join(part))
                uses[key].setdefault((row.year, row.player), row.step)
    rows, kept = [], defaultdict(list)  # the kept phrases with each word
    for key in sorted(uses, key=len, reverse=True):
        found = uses[key]
        if len(found) < 2 or key in known:
            continue
        if any(key in long and found.keys() <= uses[long].keys() for long in kept[key.split()[0]]):
            continue
        for word in {*key.split()}:
            kept[word].append(key)
        ((start, _), step), *_ = found.items()
        first = [player for (year, player), when in found.items() if (year, when) == (start, step)]
        later = dict.fromkeys(player for _, player in found if player not in first)
        rows.append({"phrase": form[key], "first in": start, "first by": ", ".join(first),
                     "later by": ", ".join(later), "years": len({year for year, _ in found}),
                     "players": len(first) + len(later)})  # fmt: skip
    table = pd.DataFrame(rows, columns=["phrase", "first in", "first by", "later by", "years", "players"])
    return table.sort_values(["players", "years"], ascending=False).head(most)


# ---------------------------------------------------------------- disputes, registers and displaced people


def disputes(run: SavedRun) -> dict[str, dict]:
    return run.worlds[run.years[-1]].disputes


def story(run: SavedRun, numbers: list[str]) -> list[Event]:
    """What caused the events with these public numbers, and step by step what followed from them.

    An event about displaced people joins only if it names one of these numbers, because one
    group can lead to a hundred others.
    """
    apart = ("order", "reading", "diary", "private line", "mismatch", "chronicle", "objection")
    people = ("displaced", "request", "policy", "move")
    public = {str(event.public): event.id for event in run.events if event.public}
    own = {public[number] for number in numbers}
    own |= {cause for event in run.events if event.id in own for cause in event.because}
    chain, found = set(own), []
    for event in run.events:
        if event.year not in run.years:
            continue
        about = {event.id, *event.because, *map(public.get, re.findall(r"#(\d+)", event.text))}
        if event.kind in apart or not about & (own if event.kind in people else chain):
            continue
        found.append(event)
        if event.kind not in people:
            chain.add(event.id)
    return found


def mentions(run: SavedRun, number: str) -> list[Event]:
    """The event with this public number, and each other event that names it."""
    name = re.compile(rf"#{number}\b")
    found = [event for event in run.events if str(event.public) == number or name.search(event.text)]
    return [event for event in found if event.kind != "reading"]


REGISTERS = ("offers", "agreements", "restrictions", "works", "institutions", "matters", "resolutions", "disputes",
             "wars", "pairs", "military", "policies", "made_rules", "spoils", "debts")  # fmt: skip


def register_log(run: SavedRun) -> pd.DataFrame:
    """Every event that changed a register, and each promise and withdrawal, from the first offer to the last war."""
    changed = defaultdict(dict)
    for event in run.of_kind("promise", "withdrawal"):  # these change no register
        changed[event.id]["agreements" if event.kind == "promise" else "disputes"] = True
    for row in run.changes:
        path = row["path"].split("/")
        register = path[-1] if path[0] == "players" else path[0]
        for number in json.loads(row["because"]) if register in REGISTERS else []:
            changed[number][register] = True
    rows = [
        (e.year, _name(e), ", ".join(changed[e.id]), e.text)
        for e in run.events
        if e.year in run.years and e.id in changed
    ]
    return pd.DataFrame(rows, columns=["year", "number", "register", "what"])


def groups(run: SavedRun) -> pd.DataFrame:
    """The groups of displaced people that asked for something, got an answer or moved."""
    active = {str(event.data["group"]) for event in run.of_kind("request", "policy", "move")}
    rows = [
        {"group": f"#{number}", "from": group["origin"], "now in": group["at"],
         "million people": round(group["size"], 3), "since": group["year"], "cause": group["cause"],
         "wants": group["wants"], "protection": group["protection"] or "", "danger": group["danger"]}
        for number, group in run.worlds[run.years[-1]].groups.items() if number in active
    ]  # fmt: skip
    return pd.DataFrame(rows, columns=["group", "from", "now in", "million people", "since", "cause", "wants",
                                       "protection", "danger"])  # fmt: skip


def group_story(run: SavedRun, number: str) -> pd.DataFrame:
    """What a group asked for, what each region said, and where the people went, year by year."""
    columns = {"request": "the group", "policy": "the regions", "move": "the move"}
    years = defaultdict(lambda: dict.fromkeys(columns.values(), ""))
    for event in run.of_kind(*columns):
        if str(event.data["group"]) == number.lstrip("#"):
            years[event.year][columns[event.kind]] += f"{event.text}\n\n"
    return pd.DataFrame([{"year": year, **texts} for year, texts in years.items()], columns=["year", *columns.values()])


def moves(run: SavedRun) -> pd.DataFrame:
    """Every move of people. A return can be free or forced."""
    rows = []
    for event in run.of_kind("move"):
        data, kind = event.data, event.data["how"]
        if data["to"] == data["origin"]:
            kind = "forced return" if kind == "by force" else "return by choice"
        rows.append({"year": event.year, "group": f"#{data['group']}", "of": data["origin"], "from": data["source"],
                     "to": data["to"], "million people": round(data["people"], 3), "kind": kind})  # fmt: skip
    return pd.DataFrame(rows, columns=["year", "group", "of", "from", "to", "million people", "kind"])


def policies(run: SavedRun) -> pd.DataFrame:
    """The places per year that each player declared, beside the people who arrived from other regions."""
    arrived, rows = moves(run).query("of != to"), []
    for year in run.years:
        for player in run.players:
            here = arrived[(arrived["year"] == year) & (arrived["to"] == player)]
            places = run.worlds[year].players[player]["places_per_year"]
            if places is not None or len(here):
                rows.append({"year": year, "player": player, "declared places": places,
                             "arrivals": here["million people"].sum()})  # fmt: skip
    return pd.DataFrame(rows, columns=["year", "player", "declared places", "arrivals"])


# ---------------------------------------------------------------- history, sizes and time


def past(run: SavedRun) -> pd.DataFrame:
    """What the players start with, and the sources: the diaries before the run, and the old lines of the registers."""
    rows = []
    for event in run.events:
        if event.kind == "past":
            rows.append((event.actor, event.data["when"], event.data["about"], event.text, event.data["source"]))
        elif event.kind == "position":
            rows.append(("all", event.data["since"], event.data["register"], event.text, event.data["source"]))
        elif event.kind == "history folder":  # a run of the first version
            rows += [(event.readers[0], e["year"], e["title"], e["text"], e["source"]) for e in event.data["entries"]]
    return pd.DataFrame(rows, columns=["reader", "year", "about", "text", "source"])


def readings(run: SavedRun) -> pd.DataFrame:
    """The questions of each player to the library, and the cases that it got. The first version had no question."""
    rows = [(e.year, e.actor, e.data.get("question", ""), "; ".join(e.data["entries"])) for e in run.of_kind("reading")]
    return pd.DataFrame(rows, columns=["year", "player", "question", "cases"])


@lru_cache(maxsize=32)
def leaks(run: SavedRun) -> pd.DataFrame:
    """Words in a reply that nobody could know in that year, from leaks.csv. A mark is a question and not proof."""
    with (HERE / "leaks.csv").open() as file:
        words = [(re.compile(rf"\b{re.escape(w)}\b", re.I), w, int(year)) for w, year in csv.reader(file)]
    rows = []
    for call in run.calls:
        now = run.setup["start_year"] if call["step"].startswith("history") else call["year"]
        for pattern, word, year in words:
            if year > now and (place := pattern.search(call["reply"])):
                near = call["reply"][max(0, place.start() - 60) : place.end() + 60]
                rows.append({"year": now, "step": call["step"], "actor": call["actor"], "word": word,
                             "known since": year, "text": near})  # fmt: skip
    return pd.DataFrame(rows, columns=["year", "step", "actor", "word", "known since", "text"])


def sizes(run: SavedRun, reader: str) -> pd.DataFrame:
    """The words in each part of what the referee or a player reads. One row for each part, one column for each year."""
    step, rows = _first_step(run, reader), []
    for call in run.calls:
        if call["step"] == step and call["attempt"] == 1:
            parts = re.split(r"^## (.+)$", call["dispatch"], flags=re.MULTILINE)
            sections = [("System prompt", call["system"]), ("Dispatch title", parts[0]), ("Question", call["prompt"])]
            for title, body in zip(parts[1::2], parts[2::2], strict=True):
                name = re.sub(r" at the end of \d+", "", title)
                sections.append((name, f"## {title}\n{body}"))
            rows += [(call["year"], call["actor"], part, len(text.split())) for part, text in sections]
    table = pd.DataFrame(rows, columns=["year", "actor", "part", "words"])
    total = table.pivot_table("words", "part", "year", "sum", 0, sort=False)
    return total / table.groupby("year")["actor"].nunique()  # the mean of the players


LIMITS = ("window ends", "share used", "week ends", "weekly share", "paid use")
TIMES = ("year", "step", "actor", "attempt", "model", "started", "seconds", "tokens in", "tokens reused", "tokens out",
         *LIMITS, "failure")  # fmt: skip


def _limits(text: str | None) -> list:
    report = json.loads(text or "null") or {}
    windows = report.get("unifiedWindows") or {}
    limits = []
    for name in ("five_hour", "seven_day"):
        window = windows.get(name) or windows.get(f"chatgpt_{name}") or {}
        end = window.get("resetsAt")
        limits.extend([_london(end) if end else "unknown", window.get("utilization")])
    return [*limits, report.get("isUsingOverage")]


def reports(run: SavedRun) -> pd.DataFrame:
    """Every report, even if the same call gave another one later."""
    rows = [(_london(row["time"]), *_limits(row["report"])) for row in run.reports]
    return pd.DataFrame(rows, columns=["received", *LIMITS])


def times(run: SavedRun) -> pd.DataFrame:
    """One row for each call, with both usage windows of the account that it uses."""
    rows = []
    for call in sorted([*run.calls, *run.failures], key=lambda call: call["started"]):
        rows.append((*(call[name] for name in ("year", "step", "actor", "attempt", "model")), _london(call["started"]),
                     *(call[name] for name in ("seconds", "tokens_in", "tokens_cached", "tokens_out")),
                     *_limits(call["usage_after"]), call.get("failure", "")))  # fmt: skip
    return pd.DataFrame(rows, columns=TIMES)


def totals(run: SavedRun, by: str) -> pd.DataFrame:
    """The calls, the minutes and the tokens for each year, actor, step or five-hour window, and for the whole run."""
    calls = times(run)
    parts = [(str(name), part) for name, part in calls.groupby(by, sort=False)] + [("all", calls)]
    rows = []
    for name, part in parts if len(calls) else []:
        tokens = [part[kind].sum(min_count=len(part)) for kind in ("tokens in", "tokens reused", "tokens out")]
        peaks = [part[column].max() for column in ("share used", "weekly share")]
        rows.append([name, f"{len(part):,}", f"{part['seconds'].sum() / 60:,.1f}",
                     *("unknown" if pd.isna(count) else f"{count:,.0f}" for count in tokens),
                     *("unknown" if pd.isna(share) else f"{share:.0%}" for share in peaks)])  # fmt: skip
    columns = [by, "calls", "call minutes", "tokens in", "tokens reused", "tokens out", "five-hour peak", "weekly peak"]
    return pd.DataFrame(rows, columns=columns)


def pauses(run: SavedRun) -> pd.DataFrame:
    """The starts, pauses, failures and stops of the runner."""
    return pd.DataFrame([(_london(row["time"]), row["text"]) for row in run.notices], columns=["time", "what"])


def _london(moment: str | float) -> str:
    time = datetime.fromisoformat(moment) if isinstance(moment, str) else datetime.fromtimestamp(moment, LONDON)
    return f"{time.astimezone(LONDON):%Y-%m-%d %H:%M:%S %Z}"


# ---------------------------------------------------------------- two runs


def settings(a: SavedRun, b: SavedRun) -> pd.DataFrame:
    """The settings that are not the same in two runs."""
    first, second = (dict(_flat({**run.setup, "sample": None, "made": None})) for run in (a, b))
    names = [name for name in dict.fromkeys([*first, *second]) if first.get(name) != second.get(name)]
    rows = [{"setting": name, a.name: str(first.get(name, "")), b.name: str(second.get(name, ""))} for name in names]
    return pd.DataFrame(rows, columns=["setting", a.name, b.name])


def _flat(part: dict, path: str = ""):
    for name, value in part.items():
        if isinstance(value, dict):
            yield from _flat(value, f"{path}{name}.")
        else:
            yield f"{path}{name}", value


def differences(a: SavedRun, b: SavedRun) -> pd.DataFrame:
    """Where two runs differ, in the order of the run.

    `what` says if an actor saw, chose or received something else. A diary call shows the
    results of the year first, so a difference there is something that a player received.
    """
    first, second = (_exchanges(run) for run in (a, b))
    players, rows = dict.fromkeys([*a.players, *b.players]), []
    for key in sorted({*first, *second}, key=lambda key: _place(players, key)):
        (read_a, reply_a), (read_b, reply_b) = first.get(key, ("", "")), second.get(key, ("", ""))
        if read_a != read_b:
            rows.append((*key, "received" if key[1] == "diary" else "saw", read_a, read_b))
        if reply_a != reply_b:
            rows.append((*key, "chose", reply_a, reply_b))
    return pd.DataFrame(rows, columns=["year", "step", "actor", "what", "a", "b"])


def _exchanges(run: SavedRun) -> dict[tuple, tuple[str, str]]:
    """What each actor read and what it replied in each step."""
    replies = {(call["year"], call["step"], call["actor"]): in_lines(reply) for call, reply in answers(run)}
    return {
        key: (f"{call['system']}\n{call['dispatch']}\n{call['prompt']}", replies.get(key, "no valid reply"))
        for call in run.calls
        if call["year"] in run.years and call["attempt"] == 1 and (key := (call["year"], call["step"], call["actor"]))
    }


def in_lines(reply: dict) -> str:
    """A reply as text, with one line for each thing that it holds."""
    lines = []
    for part, value in reply.items():
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, dict):
                item = ", ".join(f"{name}: {what}" for name, what in item.items() if what not in (None, "", []))
            if item not in (None, ""):
                lines.append(f"{part}: {item}")
    return "\n".join(lines)


def changed_parts(a: str, b: str) -> list[tuple[str, str]]:
    """The lines that differ between two texts, in pairs."""
    first, second = a.splitlines(), b.splitlines()
    parts = SequenceMatcher(None, first, second, autojunk=False).get_opcodes()
    return [("\n".join(first[i:j]), "\n".join(second[k:m])) for tag, i, j, k, m in parts if tag != "equal"]


def registers(run: SavedRun, year: int, reader: str) -> str:
    return dispatch.registers(run.worlds[year], reader)
