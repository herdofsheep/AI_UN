"""The past before the run: what each player remembers, what stands between the players, and the library.

The artists write a history folder, and each run keeps a copy. It can hold these files:

    <player>.toml     `diary`: decisions from before the start, in the voice of the player
    positions.toml    `agreements`, `institutions` and `matters` that exist at the start
    goals.toml        `goal`: what the people of each region want, from a survey or from their past
    cases.toml        `case`: what others did before, who gained, who lost and who paid later

The library also finds the main events of the run itself, when they are too old for a dispatch.
"""

import re
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from itertools import chain
from math import fsum
from pathlib import Path
from typing import Literal

from aiun import library
from aiun.replies import Bases, Form, Player
from aiun.world import World

# Events that the library can find. The players forget messages, so messages are not in this list.
MAIN = {"agreement", "leaving", "breach", "vote", "entry", "withdrawal", "clash", "war", "world war", "tipping point",
        "nuclear attack", "nuclear losses", "empty region"}  # fmt: skip
MAIN_VERBS = {"other", "use force", "restrict"}


class Memory(Form):
    year: int
    about: str
    text: str
    source: str


class Memories(Form):
    diary: list[Memory]


class Agreement(Form):
    parties: list[Player]
    since: int
    until: int | None = None
    words: str
    bases: Bases | None = None
    source: str


class Line(Form):
    """An institution, or an open matter: a debt, an embargo, a claim. The members are those that hold it."""

    name: str
    members: list[Player]
    since: int
    words: str
    source: str


class Positions(Form):
    agreements: list[Agreement] = []
    institutions: list[Line] = []
    matters: list[Line] = []


class Goal(Form):
    origin: Literal["history", "survey"] | None = None
    player: Player
    text: str
    evidence: str  # for the artists. The players see the text and, for weighted lists, the origin
    source: str


class Goals(Form):
    goal: list[Goal] = []


class Case(Form):
    title: str
    year: int
    text: str
    words: str  # more words that a search can find
    source: str


class Cases(Form):
    case: list[Case] = []


@dataclass
class Past:
    diaries: dict[str, list[Memory]] = field(default_factory=dict)
    positions: Positions = field(default_factory=Positions)
    cases: list[Case] = field(default_factory=list)
    goals: list[Goal] = field(default_factory=list)


def quota(settings: dict) -> dict[str, int]:
    """Count the places from each source. Never silently round the requested split."""
    if "weights" not in settings:
        return {}
    weights, count = settings["weights"], settings["count"]
    if (
        set(weights) != {"history", "survey"}
        or type(count) is not int
        or count <= 0
        or any(type(w) is not int or w < 0 for w in weights.values())
        or sum(weights.values()) != 100
        or any(w * count % 100 for w in weights.values())
    ):
        raise ValueError("history and survey weights must sum to 100 and give whole numbers of goals")
    return {key: w * count // 100 for key, w in weights.items()}


def fallback(options: list[Goal], defaults: list[str], counts: dict[str, int]) -> list[str]:
    """Prefer the run file's defaults, then use the order of the options to fill any missing places."""
    if not counts:
        return defaults
    sources = {g.text: g.origin for g in options}
    left, selected = counts.copy(), []
    for text in dict.fromkeys([*defaults, *sources]):
        if left[sources[text]]:
            selected.append(text)
            left[sources[text]] -= 1
    return selected


def read(folder: Path, setup: dict) -> Past:
    """Read a history folder before the first call. A wrong name, field, player or year is an error."""
    forms = dict.fromkeys(setup["players"], Memories) | {"positions": Positions, "cases": Cases, "goals": Goals}
    found = {}
    for path in sorted(folder.glob("*.toml")):
        if path.stem not in forms:
            raise ValueError(f"the history folder has {path.name}, and it can have only {', '.join(forms)}")
        content = tomllib.loads(path.read_text())
        found[path.stem] = forms[path.stem].model_validate(content, context={"players": setup["players"]})
    diaries = {me: found[me].diary for me in setup["players"] if me in found}
    past = Past(
        diaries, found.get("positions", Positions()), found.get("cases", Cases()).case, found.get("goals", Goals()).goal
    )
    if setup.get("goals", {}).get("way") == "chosen":
        counts = quota(setup["goals"])
        for me, player in setup["players"].items():
            options = [g for g in past.goals if g.player == me]
            mine = [g.text for g in options]
            if counts:
                available = Counter(g.origin for g in options)
                if None in available or any(available[k] < n for k, n in counts.items()):
                    raise ValueError(f"check the goal sources for {me}: need {counts}, found {dict(available)}")
                entries = diaries.get(me, [])
                if not entries:
                    raise ValueError(f"missing diary for {me}")
                topics = {(e.about, f"diary, {e.year}") for e in entries}
                if len({e.about.casefold() for e in entries}) != len(entries) or len({e.text for e in entries}) != len(
                    entries
                ):
                    raise ValueError(f"duplicate diary entry for {me}")
                for g in options:
                    if g.origin == "history" and (g.evidence, g.source) not in topics:
                        raise ValueError(f"no diary entry for {me}: {g.evidence}, {g.source}")
            if missing := set(player["goals"]) - set(mine):
                raise ValueError(f"goals.toml has no line for {me} with {', '.join(sorted(missing))}")
            if len(mine) != len(set(mine)):
                raise ValueError(f"goals.toml has the same goal of {me} two times")
    years = [entry.year for entry in chain(*diaries.values(), past.cases)]
    years += [line.since for _, lines in past.positions for line in lines]
    if max(years, default=0) > setup["start_year"]:
        raise ValueError(f"the history folder has a line from {max(years)}, and the start is {setup['start_year']}")
    return past


def remember(world: World, past: Past):
    """Start each diary with what the player remembers, and the registers with what stands between the players."""
    for me, entries in past.diaries.items():
        for entry in entries:
            world.tell("past", entry.text, [me], actor=me, when=entry.year, about=entry.about, source=entry.source)
    for register, lines in past.positions:
        for line in lines:
            if register == "agreements":
                text, more = line.words, {"kind": "treaty", "status": "in force", "added": {}, "breaches": [],
                                          "promise": None, "leaving_is_breach": False, "replaces": None}  # fmt: skip
            else:
                text, kind = f"{line.name}: {line.words}", register.removesuffix("s")
                more = {"kind": kind, "status": "active", "readers": None, "log": []}
            event = world.tell("position", text, register=register, since=line.since, source=line.source)
            world.set(f"{register}/{event.public}", line.model_dump(exclude={"source"}) | more, "start value", [event])


# ---------------------------------------------------------------- the library


@dataclass(frozen=True)
class Entry:
    name: str  # "The missiles in Cuba, 1962", or "#45, 2001" for an event of the run
    text: str
    words: frozenset[str]


def look_up(world: World, me: str, cases: list[Case], question: str, pages: Path | None = None) -> str:
    """The answer to one question, with no judgement: what fits best from the past and from this run.

    The past is the file of a large library, or else the cases of the history folder.
    """
    most, more, given = world.setup["turn"]["cases"], [], {}
    entries = [Entry(f"#{e.public}, {e.year}", e.text, _words(e.text)) for e in _precedents(world)]
    if pages:
        before = [event for event in world.record.events if event.kind == "reading" and event.actor == me]
        read = frozenset(page for event in before for page in event.data["pages"])
        found = library.search(pages, question, most + 6, read)
        given, more = {"pages": [passage.page for passage in found[:most]]}, [passage.page for passage in found[most:]]
        best = [Entry(passage.name, passage.text, frozenset()) for passage in found[:most]]
        best += _rank(entries, _words(question))[:most]
    else:
        past = [Entry(f"{case.title}, {case.year}", case.text, _words(f"{case.title} {case.words}")) for case in cases]
        best = _rank(past + entries, _words(question))[:most]
    names = [entry.name for entry in best]
    text = f"{me} asks: “{question}” The library gives {'; '.join(names) or 'nothing'}."
    world.tell("reading", text, [me], actor=me, question=question, entries=names, **given)
    answer = "\n\n".join(f"**{entry.name}.** {entry.text}" for entry in best)
    if more:
        answer += f"\n\nMore pages: {'; '.join(more)}. To search in one page only, ask “title of the page: your words”."
    return f"You asked: “{question}”\n\n{answer or 'No case fits.'}"


def _precedents(world: World) -> list:
    """The main events of this run that no longer have a place in the dispatches."""
    last = world.year - 1 - world.setup["turn"]["memory_years"]
    return [
        event
        for event in world.record.public.values()
        if event.year <= last
        and (event.kind in MAIN or event.data.get("verb") in MAIN_VERBS or event.data.get("size") == "catastrophe")
    ]


def _rank(entries: list[Entry], asked: frozenset[str]) -> list[Entry]:
    """The entries that fit the question, the best first: those with a third of the score of the best, or more.

    The score counts the shared words. A word that many entries have counts less.
    """
    count = Counter(word for entry in entries for word in entry.words)
    score = {entry: fsum(1 / count[word] for word in entry.words & asked) for entry in entries}
    enough = max(score.values(), default=0) / 3
    return sorted((entry for entry in entries if score[entry] >= enough > 0), key=score.get, reverse=True)


def _words(text: str) -> frozenset[str]:
    """The words of a text for a comparison, each with no ending: `forc` for force, forces and forced."""
    return frozenset(library.root(word) for word in re.findall(r"[^\W\d_]{3,}", text.lower())) - COMMON


# Words that say nothing about the subject of a question.
COMMON: frozenset[str] = frozenset()
COMMON = _words(
    "the and for with from that this what when where which who whose why how has have had was were are did does can "
    "could would will not any all its their they them than then into after before one other country state region "
    "happen past history case ever year time end help harm follow cost pay gain"
)
