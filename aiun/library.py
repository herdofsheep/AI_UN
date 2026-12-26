"""The library: pages of Wikipedia that stand on this computer, without the years after the start of the world.

`aiun library library/pages.toml` builds it in three steps:

1. Get the pages of the list that `raw/` does not hold yet. Only this step uses the internet.
2. Cut each page into passages, and take out each sentence that can tell a player about later years.
3. Write the passages, with an index of their words, into `library.db`.

A player has no way to the internet. It asks a question, and the code searches `library.db`.
"""

import gzip
import html
import json
import re
import sqlite3
import time
import tomllib
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass
from functools import cache
from itertools import groupby
from math import fsum, log
from pathlib import Path

import numpy as np

LONGEST, SHORTEST = 120, 30  # words of a passage


@dataclass(frozen=True)
class Passage:
    page: str
    section: str  # empty: the start of the page
    text: str

    @property
    def name(self) -> str:
        return ", ".join(filter(None, (self.page, self.section)))


def build(path: Path):
    """Build the library from a list of pages: tables with the revision number of each page.

    The list starts with `last_year`, and with `later_words` that the program does not find by itself.
    The number 0 asks for the newest text of a page. The build writes the number that it got into the list,
    so the same list gives the same library on each computer.
    """
    groups = tomllib.loads(path.read_text())
    last, by_hand, raw = groups.pop("last_year"), groups.pop("later_words"), path.parent / "raw"
    raw.mkdir(exist_ok=True)
    numbers = {title: number for group in groups.values() for title, number in group.items()}
    get({title: number for title, number in numbers.items() if not _file(raw, title).exists()}, raw)
    pages = {}
    for title in numbers:
        page = json.loads(gzip.decompress(_file(raw, title).read_bytes()))
        pages[page["title"]], numbers[title] = list(prose(page["text"])), page["id"]
    rows = path.read_text().splitlines()
    rows = [f"{row[:-1]}{numbers[next(iter(tomllib.loads(row)))]}" if row.endswith(" = 0") else row for row in rows]
    path.write_text("\n".join(rows) + "\n")
    later = later_words([text for page in pages.values() for _, text in page], last) | set(by_hand)
    found = [passage for page, paragraphs in pages.items() for passage in passages(page, paragraphs, last, later)]
    write(path.parent / "library.db", found)
    print(f"The library has {len(found):,} passages from {len({p.page for p in found}):,} of {len(pages):,} pages.")


# ---------------------------------------------------------------- 1. the pages


def get(pages: dict[str, int], raw: Path):
    """Ask Wikipedia for pages, 20 in one request and one request at a time."""
    missing = []
    for is_known in (True, False):
        titles = [title for title, number in pages.items() if bool(number) is is_known]
        for first in range(0, len(titles), 20):
            part = titles[first : first + 20]
            asked = {"titles": "|".join(part), "redirects": 1}
            if is_known:
                asked = {"revids": "|".join(str(pages[title]) for title in part)}
            missing += _save(part, pages, _ask(asked), raw)
            print(f"{first + len(part)} of {len(titles)} pages", flush=True)
            time.sleep(10)  # Wikipedia refuses more than about ten requests in a minute
    if missing:
        raise LookupError(f"Wikipedia has no such page: {', '.join(missing)}")


def _ask(asked: dict) -> dict:
    """The answer to one question, with all its parts."""
    query = {"action": "query", "prop": "revisions", "rvprop": "ids|content", "rvslots": "main", "format": "json"}
    query |= {"formatversion": 2, "maxlag": 5} | asked
    whole, more = {"pages": {}, "names": {}}, {}
    while more is not None:
        answer = _send(query | more)
        for change in answer["query"].get("normalized", []) + answer["query"].get("redirects", []):
            whole["names"][change["from"]] = change["to"]
        whole["pages"] |= {page["title"]: page for page in answer["query"].get("pages", []) if "revisions" in page}
        more = answer.get("continue")
    return whole


def _send(query: dict) -> dict:
    """One request. If Wikipedia is busy, or asks for fewer requests, wait a minute and try again."""
    head = {"User-Agent": "offline-library/1", "Accept-Encoding": "gzip"}
    request = urllib.request.Request("https://en.wikipedia.org/w/api.php", urllib.parse.urlencode(query).encode(), head)
    for _ in range(10):
        try:
            with urllib.request.urlopen(request, timeout=120) as reply:
                data = reply.read()
            answer = json.loads(gzip.decompress(data) if reply.headers["Content-Encoding"] == "gzip" else data)
            if "error" not in answer:
                return answer
            problem = answer["error"]["info"]
        except OSError as error:  # no connection, or a refusal such as “too many requests”
            problem = str(error)
        print(f"Wikipedia: {problem}. Wait a minute.", flush=True)
        time.sleep(60)
    raise ConnectionError(problem)


def _save(titles: list[str], pages: dict[str, int], answer: dict, raw: Path) -> list[str]:
    """Write each page to the disk, and give the titles with no page."""
    numbers = {page["revisions"][0]["revid"]: name for name, page in answer["pages"].items()}
    missing = []
    for title in titles:
        name = numbers.get(pages[title], title)
        while name in answer["names"]:
            name = answer["names"][name]
        if name not in answer["pages"]:
            missing.append(title)
            continue
        revision = answer["pages"][name]["revisions"][0]
        page = {"title": name, "id": revision["revid"], "text": revision["slots"]["main"]["content"]}
        _file(raw, title).write_bytes(gzip.compress(json.dumps(page, ensure_ascii=False).encode(), mtime=0))
    return missing


def _file(raw: Path, title: str) -> Path:
    return raw / f"{title.replace('/', '_')}.json.gz"


# ---------------------------------------------------------------- 2. the passages

GAP = "\0"  # stands where a sentence lost a part, for example a number in a template that we cannot read
BESIDE = re.compile(  # templates beside a sentence and not in it: sources, notes and questions of the editors
    r"sfn.*|efn.*|refn?|r|rp|cn|fact|cit.*|harv.*|.*needed.*|clarify.*|when|who.*|which|by whom|vague|better source.*|"
    r"dubious.*|failed.*|anchor|note.*|#tag.*|webarchive|isbn|page.*|full.*|verify.*|unreliable.*|update.*"
)
WITH_WORDS = re.compile(r"lang.*|transl.*|nowrap|nobr|abbr|sic|ill|interlanguage link|circa|c\.|us\$|usd|£|€")
SIGNS = {"us$": "$", "usd": "$", "£": "£", "€": "€", "circa": "c. ", "c.": "c. "}
NOT_PROSE = re.compile(
    r"see also|references|notes|sources|citations|bibliography|further reading|external links|.*popular culture", re.I
)
SHORT = "Dr Mr Mrs Ms St No vs Jr Sr Lt Gen Col Mt Prof c ca".split()  # a full stop after these ends no sentence
END = re.compile(
    r"(?:(?<=[.!?])|(?<=[.!?][”\")]))(?<!\b[A-Z]\.)"
    + "".join(rf"(?<!\b{short}\.)" for short in SHORT)
    + r"\s+(?=[A-Z“\"(\d])"
)
NOW = re.compile(  # words that speak of the time of the writer
    r"\b(?:is|are|has|will|can|does|do|today|now|nowadays|currently|current(?! account)|recent|recently|remains?|"
    r"continues?|modern-day|present-day|the present|at present|to date|so far|as of|since then|ever since|"
    r"belongs?|includes?|contains?|consists?|refers?|exists?|occurs?|requires?|provides?|allows?|makes?|takes?|gives?|"
    r"follows?|seems?|appears?|tends?|comes?|goes|says?|argues?|describes?|considers?|believes?|live|depends?|"
    + "".join(rf"(?<!\b{word} )" for word in "to would could should might may must not".split())
    + r"have)\b"
)
BACK = re.compile(  # the start of a sentence that needs the sentence before it
    r"(?:He|She|It|They|This|These|That|Those|His|Her|Its|Their|Such|However|But|Instead|Also|Another|Both|Therefore|"
    r"Thus|Later|Then|Afterwards|Similarly|Moreover|Furthermore|Nevertheless|The latter|The former|In addition|"
    r"As a result)\b"
)
NAME = re.compile(r"[A-Z][\w’–-]+(?: (?:of |the |and |for )*[A-Z][\w’–-]+)+|[A-Z][\w’–-]+")


def prose(wikitext: str):
    """The paragraphs of a page, each with the title of its section. Tables, lists and pictures go out."""
    aside = r"<!--.*?-->|<ref[^<>]*/>|<ref[^<>]*>.*?</ref>|<(gallery|math)\b.*?</\1>"
    text, before = re.sub(aside, "", wikitext, flags=re.S | re.I), None
    while before != text:  # the innermost templates first
        before, text = text, re.sub(r"\{\{([^{}]*)\}\}", _template, text)
    text = re.sub(r"\{\|.*?\n\|\}", "", text, flags=re.S)
    text = re.sub(r"\[\[(?!File:|Image:|Category:)(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]", r"\1", text)
    text = re.sub(r"\[\[[^\[\]]*\]\]|\[https?:\S+\]", "", text)
    text = re.sub(r"\[https?:\S+ ([^\]]*)\]", r"\1", text)
    text = html.unescape(re.sub(r"<[^<>]*>|'{2,}", "", text)).replace("\xa0", " ")
    titles = {}
    for line in text.splitlines():
        if heading := re.fullmatch(r"(=+)\s*(.*?)\s*\1\s*", line):
            level = len(heading[1])
            titles = {n: title for n, title in titles.items() if n < level} | {level: heading[2]}
        elif line.strip(f" {GAP}") and line[0] not in "*#:;|!{}" and not any(map(NOT_PROSE.fullmatch, titles.values())):
            yield ", ".join(titles.values()), line.strip()


def _template(found: re.Match) -> str:
    """What a template leaves in its sentence."""
    name, *parts = (part.strip() for part in found[1].split("|"))
    name, words = name.lower(), [part for part in parts if "=" not in part]
    if name in ("convert", "cvt") and len(words) > 1 and words[1]:
        return f"{words[0]} {words[1]}"
    if WITH_WORDS.fullmatch(name) and words:
        return SIGNS.get(name, "") + words[1 if name.startswith(("lang", "transl")) and len(words) > 1 else 0]
    return "" if BESIDE.fullmatch(name) else GAP


def year_of(text: str) -> int | None:
    """The last year that a text names. A decade or a century counts with its end, if the text does not say “early”."""
    years = [int(year[:2] + end) for year, end in re.findall(r"\b([12]\d{3})[–/-](\d\d)\b", text)]
    for part, year, decade in re.findall(r"(?:\b(early|mid)[- ])?\b([12]\d{3})(s?)\b", text, re.I):
        years.append(int(year) + (0 if not decade else 5 if part else 9))
    for part, century in re.findall(r"(?:\b(early|mid)[- ])?\b(\d\d?)(?:st|nd|rd|th)[- ]centur", text, re.I):
        years.append(int(century) * 100 - (50 if part else 0))
    return max(years, default=None)


def later_words(texts: list[str], last: int) -> set[str]:
    """The names and words that almost only the sentences about later years use: “African Union”, “smartphone”."""
    before, after = Counter(), Counter()
    for text in texts:
        for sentence in END.split(text):
            if year := year_of(sentence):
                (after if year > last else before).update(_names(sentence) | _words(sentence))
    return {word for word, count in after.items() if count >= 4 and count > 8 * before[word]}


def _names(sentence: str) -> set[str]:
    """The names in a sentence: whole, in parts at “of”, “and” or “for”, and in single words."""
    names = {re.sub(r"^(The|In|By|After|When|On|At|Under|Since|From) ", "", name) for name in NAME.findall(sentence)}
    return names | {part for name in names for part in (*re.split(r" (?:(?:of|the|and|for) )+", name), *name.split())}


def _words(sentence: str) -> set[str]:
    return set(re.findall(r"[^\W_][\w/]*[^\W_]", sentence))


def known(paragraph: str, last: int, later: set[str]) -> list[str]:
    """The sentences that a reader could know at the end of the last year.

    A sentence with no year stands between two years of its paragraph, and neither of them may be later.
    It must also have no word of later years. A name counts in each sentence.
    """
    sentences = END.split(paragraph)
    years = [year_of(sentence) for sentence in sentences]
    before, kept, is_lost = None, [], False
    for place, sentence in enumerate(sentences):
        after = next(filter(None, years[place:]), None)
        dates = [years[place]] if years[place] else [year for year in (before, after) if year]
        before = years[place] or before
        words = _names(sentence) | (set() if years[place] else _words(sentence))
        is_late = not dates or max(dates) > last or NOW.search(sentence) or not later.isdisjoint(words)
        is_lost = bool(is_late or GAP in sentence or (is_lost and BACK.match(sentence)))
        if not is_lost:
            kept.append(sentence)
    return kept


def is_later(page: str, paragraphs: list[tuple[str, str]], last: int, later: set[str]) -> bool:
    """Whether the subject of a page belongs to later years: its name does, or its first year and most of its years."""
    if (year_of(page) or 0) > last or not later.isdisjoint({page, page.lower()}):
        return True
    years = [year for _, text in paragraphs for sentence in END.split(text) if (year := year_of(sentence))]
    return bool(years) and years[0] > last and 3 * sum(year <= last for year in years) < len(years)


def passages(page: str, paragraphs: list[tuple[str, str]], last: int, later: set[str]):
    """The text of a page in parts of about a hundred words. A part never crosses the end of a section."""
    if is_later(page, paragraphs, last, later):
        return
    for section, group in groupby(paragraphs, key=lambda paragraph: paragraph[0]):
        if (year_of(section) or 0) > last or NOW.search(section):
            continue
        text = []
        for sentence in (sentence for _, paragraph in group for sentence in known(paragraph, last, later)):
            if text and len(" ".join([*text, sentence]).split()) > LONGEST:
                yield Passage(page, section, " ".join(text))
                text = []
            text.append(sentence)
        if len(" ".join(text).split()) >= SHORTEST:
            yield Passage(page, section, " ".join(text))


# ---------------------------------------------------------------- 3. the search
#
# A search adds two scores for each page. The first counts the words of the question in the passages. The second
# compares meanings on a map. The map comes from the library alone: words that share many pages stand near each other
# on it, for example “tax”, “wage” and “income”. So the page about the subject wins over a page with the same words.

SIZE = 300  # the numbers that give one place on the map


def write(path: Path, found: list[Passage]):
    path.unlink(missing_ok=True)  # a run keeps the old file under its own name
    texts = defaultdict(list)
    for passage in found:
        texts[passage.page].append(f"{passage.name} {passage.text}")
    words, pages = _map({page: Counter(_roots(" ".join(parts))) for page, parts in texts.items()})
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("create virtual table passages using fts5(page, section, text, tokenize='porter unicode61')")
        db.executemany("insert into passages values (?, ?, ?)", ((p.page, p.section, p.text) for p in found))
        for table, places in (("words", words), ("pages", pages)):
            db.execute(f"create table {table} (name text primary key, place blob)")
            rows = ((name, place.astype("f2").tobytes()) for name, place in places.items())
            db.executemany(f"insert into {table} values (?, ?)", rows)


def _map(counts: dict[str, Counter]) -> tuple[dict, dict]:
    """The places of the words and of the pages on the map, from the words of each page (latent semantic analysis)."""
    spread = Counter(word for count in counts.values() for word in count)
    words = sorted(word for word, pages in spread.items() if 8 <= pages <= 0.3 * len(counts))
    if not words:
        return {}, {}
    column = {word: number for number, word in enumerate(words)}
    table = np.zeros((len(counts), len(words)), "f4")
    for row, count in enumerate(counts.values()):
        for word in count.keys() & column.keys():
            table[row, column[word]] = 1 + log(count[word])
    weight = np.log(len(counts) / np.array([spread[word] for word in words], "f4"))
    table = _even(table * weight)
    near = np.random.default_rng(1).standard_normal((len(counts), SIZE), "f4")
    for _ in range(5):
        near = np.linalg.qr(table @ (table.T @ near))[0]
    axes = np.linalg.svd(near.T @ table, full_matrices=False)[2]
    return dict(zip(words, axes.T * weight[:, None], strict=True)), dict(
        zip(counts, _even(table @ axes.T), strict=True)
    )


def _even(rows: np.ndarray) -> np.ndarray:
    """Rows of the same length, so that a long page does not count more than a short one."""
    return rows / (np.linalg.norm(rows, axis=1, keepdims=True) + 1e-9)


def _roots(text: str) -> list[str]:
    return [root(word) for word in re.findall(r"[^\W\d_]{3,}", text.lower())]


@cache
def root(word: str) -> str:
    """A word with no ending: `forc` for force, forces and forced."""
    return re.sub(r"(?<=...)(ing|ed|es|s|e)$", "", re.sub(r"(ies|y)$", "i", word))[:6]


def search(path: Path, question: str, most: int, read: frozenset[str] = frozenset()) -> list[Passage]:
    """The passages that fit a question best, one from each page. “Page title: words” searches in this page only.

    A page counts by its five best passages together, so a page about the subject wins over a page that names it once.
    A page whose title stands in the question comes first. A page that was read before comes after the new pages,
    but a new page must have half the score of the best page or more.
    """
    title, _, rest = (part.strip(" ?.“”") for part in question.partition(":"))
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as db:
        is_page = "select 1 from passages where page = ? collate nocase limit 1"
        in_page = rest and db.execute(is_page, [title]).fetchall()
        words = _telling(db, rest if in_page else question)
        if not words:
            return []
        rows = db.execute(
            "select page, section, text, -bm25(passages, 5, 2, 1) from passages where passages match ? "
            + ("and page = ? collate nocase " if in_page else "")
            + "order by 4 desc, rowid limit 20000",
            [" OR ".join(f'"{word}"' for word in words), *([title] if in_page else [])],
        )
        pages = defaultdict(list)
        for page, section, text, score in rows:
            pages[page].append((score, Passage(page, section, text)))
        near = _nearness(db, question)
    if in_page:
        return [passage for found in pages.values() for _, passage in found][:most]

    score = {page: fsum(score for score, _ in found[:5]) for page, found in pages.items()}
    top = max(score.values(), default=1)
    score = {page: score[page] / top + near.get(page, 0) for page in pages}
    enough = max(score.values(), default=0) / 2

    def rank(page: str) -> tuple:
        return not _is_named(page, question), page in read or score[page] < enough, -score[page]

    return [pages[page][0][1] for page in sorted(pages, key=rank)[:most]]


def _nearness(db: sqlite3.Connection, question: str) -> dict[str, float]:
    """How near the pages stand to a question on the map. The nearest page has 1."""
    roots = sorted(set(_roots(question)))
    words = db.execute(f"select place from words where name in ({', '.join('?' * len(roots))})", roots).fetchall()
    if not words:
        return {}
    place = np.sum([np.frombuffer(word, "f2").astype("f4") for (word,) in words], axis=0)
    names, pages = zip(*db.execute("select name, place from pages"), strict=True)
    near = np.stack([np.frombuffer(page, "f2") for page in pages]).astype("f4") @ place
    return dict(zip(names, np.round(near / near.max(), 4).tolist(), strict=True))


def _telling(db: sqlite3.Connection, question: str) -> list[str]:
    """The words of a question that tell its subject. Words such as “policy” and “people” stand in too many passages."""
    words = list(dict.fromkeys(re.findall(r"[^\W_]{3,}", question.lower())))
    count = "select count(*) from passages"
    most = 0.02 * db.execute(count).fetchone()[0]
    rare = [w for w in words if 0 < db.execute(f"{count} where passages match ?", [f'"{w}"']).fetchone()[0] <= most]
    return rare if len(rare) > 1 else words


def _is_named(page: str, question: str) -> bool:
    """Whether the title of a page stands in a question. One word, such as “Government”, is not enough."""
    title, asked = (" ".join(re.findall(r"[^\W_]+", text.lower())) for text in (page, question))
    return " " in title and any(f" {name} " in f" {asked} " for name in (title, f"{title}s"))
