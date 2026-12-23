"""Memory: the history folders, the library, the last three years and the chronicle."""

import json
from functools import partial
from io import BytesIO
from urllib.error import HTTPError

import pytest
from helpers import FIRST, PLAYERS, call, found, new_run, played

from aiun import checks, history, replies, setup
from aiun.calls import Stop
from aiun.record import Mismatch
from aiun.run import Run

PAGE = (
    "The first line.\nA second line.\n\n\n== Trade ==\nGrain and salt.\nMore words here.\n\n== References ==\nA list."
)
FOLDER = {
    "summary": "A short history.",
    "entries": [
        {"title": "Grain law", "year": 1846, "text": "Britain ended its tax on grain.", "source": "Cold War",
         "subjects": ["grain"]},
    ],
}  # fmt: skip


# ---------------------------------------------------------------- the history folders


def test_the_referee_writes_the_folders_after_turn_1_and_a_later_run_can_use_them(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "_wikipedia", lambda title: PAGE)
    script = {f"1999 history {me} referee": {**FOLDER, "summary": f"History of {me}."} for me in PLAYERS}
    # The first folder of Asia has a late year and a page that is not on its list. The second one is right.
    script["1999 history Asia referee"] = {**FOLDER, "entries": [{**FOLDER["entries"][0], "year": 2008}]}
    script["1999 history Asia referee again"] = {
        **FOLDER,
        "entries": [{**FOLDER["entries"][0], "source": "History of Asia"}],
    }
    run = played(tmp_path, script=script, history="", years=2)

    folder = run.folder / "history"
    assert {path.name for path in folder.glob("*.json")} == {f"{me}.json" for me in PLAYERS}
    assert (folder / "pages" / "Cold War.txt").read_text() == PAGE
    asked = call(run, 1999, "history Asia", "referee")
    assert "# Page: History of Asia" in asked["dispatch"] and "3592 million people" in asked["dispatch"]
    assert "A list." not in asked["dispatch"]
    assert "from 2008, and the last year is 1997" in call(run, 1999, "history Asia", "referee", 2)["prompt"]
    assert "History of" not in call(run, 1998, "orders", "Europe")["system"]
    assert "History of Europe." in call(run, 1999, "orders", "Europe")["system"]

    second = played(tmp_path / "second", script={}, history=str(folder), years=2)
    assert [e.data for e in found(second, "history folder")] == [e.data for e in found(run, "history folder")]
    assert not [row for row in second.record.rows("calls") if row["step"].startswith("history")]
    monkeypatch.setattr(history, "_wikipedia", None)  # a replay reads no page again
    Run(run.folder, {}).play()
    (folder / "pages" / "Cold War.txt").unlink()
    with pytest.raises(Mismatch, match="saved pages"):
        Run(run.folder, {}).play()


def test_a_page_that_is_not_available_stops_the_run(tmp_path, monkeypatch):
    def offline(title):
        raise OSError("no connection")

    monkeypatch.setattr(history, "_wikipedia", offline)
    with pytest.raises(Stop, match="a source page is not available"):
        played(tmp_path, history="", years=2)


def test_a_page_comes_after_a_pause_when_wikipedia_asks_for_one(monkeypatch):
    refusals, pauses = [429, 429], []

    def answer(request, timeout):
        assert request.headers == {"User-agent": "history-reader/1.0"}  # no name and no address of a person
        if refusals:
            raise HTTPError(request.full_url, refusals.pop(0), "Too Many Requests", {}, None)
        return BytesIO(json.dumps({"query": {"pages": {"1": {"extract": PAGE}}}}).encode())

    monkeypatch.setattr(history.urllib.request, "urlopen", answer)
    monkeypatch.setattr(history.time, "sleep", pauses.append)
    assert history._wikipedia("Cold War") == PAGE and pauses == [30, 60]
    refusals.append(404)
    with pytest.raises(HTTPError):
        history._wikipedia("Cold War")
    assert pauses == [30, 60]


@pytest.mark.parametrize(
    "change, mistake",
    [
        ({"year": 1998}, "the last year is 1997"),
        ({"source": "My memory"}, "needs one of these sources"),
        ({"text": "word " * 151}, "the limit is 150"),
    ],
)
def test_a_history_entry_needs_a_date_a_source_and_a_short_text(change, mistake):
    settings = setup.read(FIRST)
    context = {"words": settings["words"], "turn": settings["turn"], "players": PLAYERS}
    check = partial(checks.history, history.titles(settings, "Europe"), settings["start_year"])
    reply = {**FOLDER, "entries": [{**FOLDER["entries"][0], **change}]}
    with pytest.raises(ValueError, match=mistake):
        if mistakes := list(check(replies.read(replies.History, json.dumps(reply), context))):
            raise ValueError(mistakes[0])


def test_a_long_page_keeps_the_start_of_every_section():
    assert (
        history.shorten(PAGE, 100) == "The first line.\nA second line.\n== Trade ==\nGrain and salt.\nMore words here."
    )
    assert history.shorten(PAGE, 9) == "The first line.\nA second line.\n== Trade =="


# ---------------------------------------------------------------- the library


def library(run: Run, year: int, me: str) -> str:
    return call(run, year, "messages 1", me)["dispatch"].partition("## From your library")[2]


def test_a_search_gets_its_answer_in_the_next_dispatch(tmp_path):
    script = {"1999 diary Asia": {"diary": "", "searches": ["conference about sovereignty", "volcanoes"]}}
    run = played(tmp_path, script=script, years=3)
    text = library(run, 2000, "Asia")
    assert "You asked for “conference about sovereignty”: L3, L2." in text
    assert "You asked for “volcanoes”: nothing found." in text
    assert "L3. Bandung Conference (1955)." in text
    assert found(run, "reading", 2000)[1].data["entries"][:2] == ["L3", "L2"]
    assert "You asked for" not in library(run, 2000, "Europe")


def test_the_events_of_last_year_choose_the_entries(tmp_path):
    message = {"messages": [{"to": "all", "text": "Two warships wait in the strait."}]}
    run = played(tmp_path, script={"1999 messages 1 America": message}, years=3)
    # Entry L2 has the subjects warship and strait, and L1 has ship and port.
    assert all(library(run, 2000, me).strip().startswith("- L2. Corfu Channel case") for me in PLAYERS)


def test_an_event_of_the_run_becomes_a_precedent_when_it_leaves_the_dispatch(tmp_path):
    run = played(tmp_path, "a", years=6)
    agreement = "Africa and Europe agree on a trade agreement"
    for year in range(2000, 2004):  # the agreement of 1999
        events, names = call(run, year, "messages 1", "Asia")["dispatch"], library(run, year, "Asia")
        last_years = events.partition("## Registers")[0].rpartition("The last 3 years")[2]
        assert (agreement in last_years) is (year < 2003)
        assert (agreement in names) is (year == 2003)


def test_a_dispatch_holds_600_words_of_entries_at_most(tmp_path):
    long = {**FOLDER["entries"][0], "source": history.DATA, "text": "grain " * 149, "subjects": ["grain"]}
    folder = {"summary": "", "entries": [{**long, "title": f"Law {n}"} for n in range(9)]}
    run = new_run(
        tmp_path, script={"1998 messages 1 Asia": {"messages": [{"to": "all", "text": "Send grain."}]}}, years=2
    )
    for me in PLAYERS:
        (run.folder / "history" / f"{me}.json").write_text(json.dumps(folder))
    run.play()
    text = library(run, 1999, "Asia")
    assert [entry in text for entry in ("L1.", "L2.", "L3.", "L4.")] == [True, True, True, False]
    assert len(text.split()) < 600


# ---------------------------------------------------------------- what stays and what goes


def test_the_first_year_leaves_the_dispatch_at_turn_5(tmp_path):
    say = {
        f"{year} messages 1 Asia": {"messages": [{"to": "all", "text": f"Word-of-{year}."}]}
        for year in range(1998, 2004)
    }
    keep = {f"{year} diary Asia": {"diary": f"Diary-of-{year}."} for year in range(1998, 2004)}
    run = played(tmp_path, script=say | keep, years=5)
    for year in range(1999, 2003):
        text = call(run, year, "messages 1", "Asia")["dispatch"]
        assert [f"Word-of-{y}" in text for y in range(1998, year)] == [y >= year - 3 for y in range(1998, year)]
        assert all(f"Diary-of-{y}" in text for y in range(1998, year))


def test_every_player_reads_the_chronicle_and_the_objections_from_then_on(tmp_path):
    run = played(tmp_path, "a", years=6)
    chronicle, objection = found(run, "chronicle")[0], found(run, "objection")[0]
    for me in PLAYERS:
        text = call(run, 2003, "orders", me)["dispatch"]
        assert chronicle.text in text and objection.text in text
        assert text.index(chronicle.text) < text.index(objection.text)
    cited = {run.record.events[number - 1].public for number in chronicle.because}
    assert cited == {2, 7, 8, 10, 14, 15}


@pytest.mark.parametrize("line", [{"text": "Peace.", "cites": [99]}, {"text": "Peace.", "cites": []}])
def test_a_chronicle_needs_public_numbers_that_exist(tmp_path, line):
    script = {f"2002 chronicle referee{again}": {"lines": [line]} for again in ("", " again")}
    with pytest.raises(Stop, match="3 bad replies of the referee"):
        played(tmp_path, script=script)


def test_two_readings_of_one_old_case_stay_in_the_record_and_change_no_number(tmp_path):
    """Both sides cite the case of 1949 in run A. With other words and the same orders, the ledger is the same."""
    other = {f"2001 messages 1 {me}": {"messages": [{"to": "all", "text": "We wait."}]} for me in ("Europe", "Africa")}
    cited, plain = played(tmp_path / "1", "a"), played(tmp_path / "2", "a", script=other)
    claims = [event.text for event in found(cited, "message", 2001)]
    assert len(claims) == 2 and all("1949" in text for text in claims)
    assert cited.world.ledgers == plain.world.ledgers


@pytest.mark.parametrize(
    "change, reason",
    [({"year": 2008}, "last year is 1997"), ({"source": "An invented book"}, "needs one of these sources")],
)
def test_reused_history_must_pass_the_same_checks_before_any_call(tmp_path, change, reason):
    run = new_run(tmp_path)
    path = run.folder / "history" / "Asia.json"
    content = json.loads(path.read_text())
    content["entries"][0].update(change)
    path.write_text(json.dumps(content))
    with pytest.raises(Mismatch, match=reason):
        run.play()
    assert run.record.rows("calls") == []


def test_a_search_cannot_claim_that_a_missing_entry_was_supplied(tmp_path):
    script = {"1998 diary Asia": {"searches": ["Bandung Conference"]}}
    run = played(tmp_path, years=2, words={"entries": 2}, script=script)
    assert "no entry fits" in library(run, 1999, "Asia")
    assert found(run, "reading")[1].data["entries"] == []


@pytest.mark.parametrize("wrong", ["year", "kind", "window"])
def test_a_mismatch_needs_a_message_and_its_own_years_private_line(wrong):
    from helpers import new_world

    world = new_world()
    world.year = 1998 if wrong == "window" else 2003
    statement = world.tell("declaration" if wrong == "kind" else "message", "Open.", actor="Europe")
    world.year += int(wrong == "year")
    line = world.tell("private line", "Close.", ["Europe", "review"], actor="Europe")
    item = replies.Mismatch.model_construct(
        player="Europe", statement=statement.id, private_line=line.id, why="Opposite."
    )
    assert list(checks.review(world, 2003, replies.Review(mismatches=[item])))
