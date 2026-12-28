"""Memory: the past before the run, the library, the last three years and the chronicle."""

import re
import shutil
import tomllib

import pytest
from helpers import FIRST, PLAYERS, ROOT, call, found, new_run, played

from aiun import checks, history, replies, setup
from aiun.calls import Stop
from aiun.rules import war
from aiun.run import Run

HISTORY = ROOT / "history"


# ---------------------------------------------------------------- the past before the run


def test_the_history_of_the_artists_is_complete():
    past = history.read(HISTORY, setup.read(FIRST))
    questions = [sorted(entry.about for entry in past.diaries[me]) for me in PLAYERS]
    assert len(set(questions[0])) == len(questions[0]) == 32 and all(other == questions[0] for other in questions)
    for entries in past.diaries.values():
        assert [entry.year for entry in entries] == sorted(entry.year for entry in entries)
        assert all(entry.source and 40 <= len(entry.text.split()) <= 100 for entry in entries)
    assert all(case.source and len(case.text.split()) <= 100 for case in past.cases)
    assert len({case.title for case in past.cases}) == len(past.cases) >= 30


def test_a_player_reads_its_past_as_the_start_of_its_diary(tmp_path):
    run = played(tmp_path, script={"1998 diary Asia": {"diary": "The first year."}}, history=str(HISTORY), years=2)
    first, second = (call(run, year, "messages 1", "Asia") for year in (1998, 1999))
    diary = second["dispatch"].partition("## Your diary")[2].partition("## The last 3 years")[0]
    entries = tomllib.loads((HISTORY / "Asia.toml").read_text())["diary"]
    assert [line.split(". ")[0] for line in diary.strip().split("\n\n")] == [str(e["year"]) for e in entries] + ["1998"]
    assert diary.strip().endswith("1998. The first year.")
    assert "Your diary starts long before" in first["system"]
    assert not [text for text in run.prompts.texts if "history" in text and text != "history_note"]


def test_the_registers_hold_what_stands_between_the_players_in_1997(tmp_path):
    run = played(tmp_path, history=str(HISTORY), years=1)
    text, world = call(run, 1998, "messages 1", "Africa")["dispatch"], run.world
    assert "treaty of America and Europe, since 1949: “The North Atlantic Treaty" in text
    assert "matter “The debt of Africa” of Europe and America, since 1996, active: “The states south" in text
    assert "The North Atlantic Treaty" not in text.partition("The last 3 years")[2].partition("## Registers")[0]
    assert war.power(world, "America", "Africa") == pytest.approx(world.players["America"]["force"] * 0.7, rel=0.05)
    assert [event.public for event in found(run, "position")] == list(range(1, len(found(run, "position")) + 1))


def test_a_player_can_use_and_end_an_old_line(tmp_path):
    past = history.read(HISTORY, setup.read(FIRST))
    lines = [line for _, register in past.positions for line in register]
    debt = next(n for n, line in enumerate(lines, 1) if getattr(line, "name", "") == "The debt of Africa")
    script = {
        "1998 orders Europe": {"actions": [{"verb": "treaty", "leave": 1, "words": "We leave the alliance."},
                                           {"verb": "other", "words": f"We cancel our part of #{debt}."}]},
        "1998 decision referee": {"entries": [
            {"source": "Europe 1998-2", "into": "matters", "act": "leave", "entry": str(debt)}]},
    }  # fmt: skip
    world = played(tmp_path, script=script, history=str(HISTORY), years=1).world
    assert world.agreements["1"]["status"] != "in force"
    assert world.matters[str(debt)]["members"] == ["America"]
    assert war.power(world, "America", "Africa") == pytest.approx(world.players["America"]["force"] * 0.6, rel=0.05)


@pytest.mark.parametrize(
    "file, old, new, mistake",
    [
        ("Asia.toml", "year = 1997", "year = 2008", "the start is 1997"),
        ("Asia.toml", "about =", "abuot =", "abuot"),
        ("positions.toml", '["America", "Europe"]', '["America", "Atlantis"]', "'Atlantis' is not a player"),
        ("positions.toml", "[[matters]]", "[[claims]]", "claims"),
    ],
)
def test_a_mistake_in_a_history_file_stops_the_run_before_any_call(tmp_path, file, old, new, mistake):
    folder = shutil.copytree(HISTORY, tmp_path / "history")
    text = (folder / file).read_text()
    assert old in text
    (folder / file).write_text(text.replace(old, new, 1))
    with pytest.raises(ValueError, match=mistake):
        new_run(tmp_path, history=str(folder))


def test_a_file_with_a_wrong_name_is_an_error(tmp_path):
    folder = shutil.copytree(HISTORY, tmp_path / "history")
    (folder / "Asia.toml").rename(folder / "Asai.toml")
    with pytest.raises(ValueError, match="Asai.toml"):
        new_run(tmp_path, history=str(folder))


def test_a_run_with_no_history_starts_with_empty_registers(tmp_path):
    run = played(tmp_path, history="", years=1)
    first = call(run, 1998, "messages 1", "Asia")
    assert "Your diary" not in first["dispatch"] and "Your diary starts" not in first["system"]
    assert not run.world.agreements and not run.world.matters


# ---------------------------------------------------------------- the library


def library(run: Run, year: int, me: str, step: str = "orders") -> str:
    """The answers of this year. They stand between the events of the year and the instructions."""
    answers = call(run, year, step, me)["prompt"].partition("## From your library")[2]
    return re.split(r"\n\n(?=Write up to|Seal your orders|### The people)", answers)[0]


def ask(question: str) -> dict:
    return {"messages": [], "question": question}


def test_an_answer_comes_after_the_round_and_stays_for_the_year(tmp_path):
    script = {
        "1998 messages 1 Asia": ask("Which conference asked for sovereignty?"),
        "1998 messages 2 Asia": ask("Volcanoes?"),
    }
    run = played(tmp_path, script=script, years=2)
    assert not library(run, 1998, "Asia", "messages 1")
    second, orders = library(run, 1998, "Asia", "messages 2"), library(run, 1998, "Asia")
    assert "You asked: “Which conference asked for sovereignty?”" in second
    assert second.index("**The conference at Bandung, 1955.**") < second.index("**The Corfu Channel case, 1949.**")
    assert orders.startswith(second) and orders.endswith("You asked: “Volcanoes?”\n\nNo case fits.")
    assert library(run, 1998, "Asia", "diary") == orders
    assert not library(run, 1999, "Asia") and not library(run, 1998, "Europe")
    steps = ("messages 1", "messages 2", "orders", "diary")  # a text that changes cannot come from the cache
    assert len({call(run, 1998, step, "Asia")["dispatch"] for step in steps}) == 1
    assert found(run, "reading")[0].data["entries"][0] == "The conference at Bandung, 1955"


def test_an_event_of_the_run_becomes_a_case_when_it_leaves_the_dispatch(tmp_path):
    script = {f"{year} messages 1 Asia": ask("Who made a trade agreement?") for year in range(2000, 2004)}
    run = played(tmp_path, "a", script=script, years=6)
    agreement = "Africa and Europe agree on a trade agreement"
    for year in range(2000, 2004):  # the agreement of 1999
        dispatch = call(run, year, "orders", "Asia")["dispatch"]
        last_years = dispatch.partition("## Registers")[0].rpartition("The last 3 years")[2]
        assert (agreement in last_years) is (year < 2003)
        assert (agreement in library(run, year, "Asia")) is (year == 2003)


def test_the_library_gives_the_cases_that_fit():
    cases = history.read(HISTORY, setup.read(FIRST)).cases
    entries = [history.Entry(case.title, case.text, history._words(f"{case.title} {case.words}")) for case in cases]
    for question, title in {
        "What happened to states that conquered a neighbour for its oil?": "The war for Kuwait",
        "Has an embargo ever forced a government to change its policy?": "The embargo on Rhodesia",
        "When a rich country cancelled the debts of a poor one, who gained?": "The Brady plan for old debts",
        "What followed when refugees were turned back at the border?": "The conference of Évian",
        "How did past nuclear arms reductions get verified?": "The treaty on missiles of middle range",
        "What happened when a great power guaranteed a weaker state and did nothing?": "The promise to Poland",
        "When have military bases abroad become a burden for the host?": "The American bases in the Philippines",
    }.items():
        best = history._rank(entries, history._words(question))
        assert title in [entry.name for entry in best[:3]], question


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
