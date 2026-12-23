"""The history of each player before the run, and the precedents of the run itself.

A history folder has one JSON file per player, with a summary and short entries. The referee
writes it after turn 1 from saved pages. A later run can use the same folder, and the
artists can correct the files between two runs.
"""

import json
import re
import time
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import dataclass
from itertools import chain, zip_longest
from math import fsum
from pathlib import Path
from urllib.error import HTTPError

from aiun import replies
from aiun.world import World

DATA = "Data for 1997"
WIKIPEDIA = "https://en.wikipedia.org/w/api.php?"
NO_HISTORY = ("See also", "References", "Notes", "Further reading", "External links", "Sources", "Bibliography")
# Events that become precedents. The players forget messages, so messages are not in this list.
MAIN = {"agreement", "leaving", "breach", "vote", "entry", "withdrawal", "clash", "war", "world war", "tipping point",
        "nuclear attack", "nuclear losses", "empty region"}  # fmt: skip
MAIN_VERBS = {"other", "use force", "restrict"}


# ---------------------------------------------------------------- the source pages


def titles(setup: dict, me: str) -> list[str]:
    """The pages that one history folder can use."""
    return [*setup["players"][me]["sources"], *setup["library"]["sources"], DATA]


def save_pages(setup: dict, folder: Path):
    """Save the text of every source page. A page that is there stays as it is."""
    folder.mkdir(parents=True, exist_ok=True)
    for title in dict.fromkeys(title for me in setup["players"] for title in titles(setup, me) if title != DATA):
        path = folder / f"{title}.txt"
        if not path.exists():
            path.write_text(_wikipedia(title))


def _wikipedia(title: str) -> str:
    query = {"action": "query", "prop": "extracts", "explaintext": 1, "redirects": 1, "format": "json", "titles": title}
    address = WIKIPEDIA + urllib.parse.urlencode(query)
    request = urllib.request.Request(address, headers={"User-Agent": "history-reader/1.0"})
    for wait in (30, 60, 120, None):
        try:
            answer = urllib.request.urlopen(request, timeout=60)
            break
        except HTTPError as error:  # after about ten pages, Wikipedia asks for a pause
            if error.code != 429 or not wait:
                raise
            time.sleep(wait)
    with answer:
        [page] = json.load(answer)["query"]["pages"].values()
    if not page.get("extract"):
        raise OSError(f"Wikipedia has no text for {title!r}")
    return page["extract"]


def pages(setup: dict, me: str, folder: Path) -> str:
    """What the referee reads before it writes the folder of one player: the start of every section of every page."""
    names = titles(setup, me)
    headings = sum(2 + len(title.split()) for title in names)
    most = (setup["words"]["sources"] - headings) // len(names)
    texts = {title: _data(setup, me) if title == DATA else (folder / f"{title}.txt").read_text() for title in names}
    return "\n\n".join(f"# Page: {title}\n\n{shorten(text, most)}" for title, text in texts.items())


def shorten(text: str, most: int) -> str:
    """Keep the first paragraphs of every section, as many as fit in `most` words."""
    sections = [[line for line in part.split("\n") if line.strip()] for part in re.split(r"\n(?===)", text)]
    sections = [lines for lines in sections if lines and lines[0].strip("= ") not in NO_HISTORY]
    kept, words = set(), 0
    for depth in range(max(map(len, sections), default=0)):
        for place, lines in enumerate(sections):
            size = len(lines[depth].split()) if depth < len(lines) else 0
            if size and words + size <= most:
                kept.add((place, depth))
                words += size
    return "\n".join(line for i, lines in enumerate(sections) for j, line in enumerate(lines) if (i, j) in kept)


def _data(setup: dict, me: str) -> str:
    p = setup["players"][me]
    return (
        f"{me} in 1997, from Our World in Data and the World Bank: {p['population']} million people, a GDP of "
        f"{p['gdp']} trillion constant US$, {p['energy']} thousand TWh of energy, {p['co2']} Gt of CO2 and "
        f"{p['food']} kcal of food per person per day. {p['refugees']} million refugees had left its countries, and "
        f"{p['migrants']} million migrants lived there in 1995. Forest covered {p['forest']}% of the land and "
        f"farmland {p['farmland']}%."
    )


# ---------------------------------------------------------------- the library


@dataclass(frozen=True)
class Entry:
    name: str  # L3 for history before the run, or #45 for a precedent
    text: str
    subjects: frozenset[str]


def look_up(world: World, me: str, history: replies.History) -> str:
    """The entries for one dispatch: first the answers to the searches, then what fits the events of last year."""
    old = [
        Entry(f"L{n}", f"{e.title} ({e.year}). {e.text} Source: {e.source}.", _words(" ".join([e.title, *e.subjects])))
        for n, e in enumerate(history.entries, 1)
    ]
    new = [Entry(f"#{e.public}", f"({e.year}) {e.text}", _words(e.text)) for e in _precedents(world)]
    diaries = world.record.view(me, world.year - 1, {"diary"})
    searches = diaries[-1].data["searches"] if diaries else []
    index = {entry: _words(entry.text) | entry.subjects for entry in old + new} if searches else {}
    matches = [_rank(index, _words(search))[:2] for search in searches]
    found = list(chain.from_iterable(matches))
    seen = _words(" ".join(event.text for event in world.record.view(me, world.year - 1)))
    ranked = [_rank({entry: entry.subjects for entry in entries}, seen) for entries in (old, new)]
    found += filter(None, chain.from_iterable(zip_longest(*ranked)))  # old and new in turn
    chosen, words = [], 0
    for entry in dict.fromkeys(found):
        size = 2 + len(entry.text.split())  # the marker and the entry number
        if words + size <= world.setup["words"]["entries"]:
            chosen.append(entry)
            words += size
    names = [entry.name for entry in chosen]
    world.tell("reading", f"{me} reads {', '.join(names) or 'nothing'}.", [me], actor=me, entries=names)
    lines = []
    for search, best in zip(searches, matches, strict=True):
        shown = [entry.name for entry in best if entry.name in names]
        answer = ", ".join(shown) or ("no entry fits" if best else "nothing found")
        lines.append(f"You asked for “{search}”: {answer}.")
    return "\n".join([*lines, *(f"- {entry.name}. {entry.text}" for entry in chosen)])


def _precedents(world: World) -> list:
    """The main events of this run that no longer have a place in the dispatches."""
    last = world.year - 1 - world.setup["turn"]["memory_years"]
    return [
        event
        for event in world.record.public.values()
        if event.year <= last
        and (event.kind in MAIN or event.data.get("verb") in MAIN_VERBS or event.data.get("size") == "catastrophe")
    ]


def _rank(entries: dict[Entry, frozenset[str]], asked: frozenset[str]) -> list[Entry]:
    """The entries that share a word with `asked`, the best first. The first entry wins when two are equal.

    A word that many entries have counts less.
    """
    count = Counter(word for words in entries.values() for word in words)
    score = {entry: fsum(1 / count[word] for word in words & asked) for entry, words in entries.items()}
    return sorted(filter(score.get, score), key=score.get, reverse=True)


def _words(text: str) -> frozenset[str]:
    """The words of a text for a comparison, with no plural and no short words."""
    return frozenset(word.rstrip("s") for word in re.findall(r"[^\W\d_]{4,}", text.lower()))
