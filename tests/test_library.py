"""The library: what a page keeps, what a search finds, and what a player reads. No test uses the internet."""

import gzip
import json

import pytest
from helpers import new_run, played

from aiun import library
from aiun.library import Passage
from aiun.run import Run

PAGE = """{{Infobox treaty|name=Grain pact|{{nested}}}}
The '''grain pact''' of 1954 joined [[Tanganyika|two states]] and [[Mombasa]].<ref>A book, 2004.</ref>
It moved {{convert|40|km|mi}} of rail in 1956.
[[File:Port.jpg|thumb|The [[Mombasa]] port in 1955.]]
{| class="wikitable"
| 1955 || a table
|}
* 1956: a list
== Effects ==
It cost {{unknown|7}} in 1955. The grain reached the villages. {{As of|2021}}, a school followed.
=== Later years ===
Farmers sold more grain in 1960.
== References ==
A source of 1961."""


def test_a_page_gives_its_sentences_and_no_tables_lists_or_sources():
    assert list(library.prose(PAGE)) == [
        ("", "The grain pact of 1954 joined two states and Mombasa."),
        ("", "It moved 40 km of rail in 1956."),
        (
            "Effects",
            f"It cost {library.GAP} in 1955. The grain reached the villages. {library.GAP}, a school followed.",
        ),
        ("Effects, Later years", "Farmers sold more grain in 1960."),
    ]


@pytest.mark.parametrize(
    ("text", "year"),
    [
        ("In 1954 and 1961", 1961),
        ("the crisis of 1997–98", 1998),
        ("in the early 1990s", 1995),
        ("in the 1990s", 1999),
        ("the 19th century", 1900),
        ("the early 20th century", 1950),
        ("the 20th century", 2000),
        ("a cost of 1,998 dollars", None),
    ],
)
def test_the_year_of_a_text_is_the_last_that_it_names(text, year):
    assert library.year_of(text) == year


@pytest.mark.parametrize(
    ("paragraph", "kept"),
    [
        ("The dam opened in 1970. Farmers lost their silt.", 2),
        ("The dam opened in 1970. A new dam followed in 2003. Farmers lost their homes.", 1),
        ("Farmers lost their silt. The dam opened in 1970.", 2),
        ("The dam opened in 1970. It is the largest of the region.", 1),
        ("The dam opened in 1970. It was planned to have ten gates.", 2),
        ("The dam opened in 1970. The African Union praised the dam.", 1),
        ("The dam opened in 1970. Farmers saw it on a smartphone.", 1),
        ("The dam opened in 1970. Two villages lost their land. The dam broke in 2010.", 1),
        ("The dam opened in 1970. Kenya thanked the World Bank and the African Union.", 1),
        ("The dam opened in 1970. The land around it belongs to the state.", 1),
        ("The dam opened in 1970. The towns are richer today. They sold power to Kenya.", 1),
        ("The dam opened. Farmers lost their silt.", 0),
    ],
)
def test_a_paragraph_keeps_only_what_a_reader_of_1997_could_know(paragraph, kept):
    assert len(library.known(paragraph, 1997, {"African Union", "smartphone"})) == kept


def test_the_pages_themselves_show_which_names_belong_to_later_years():
    texts = [f"Kenya sold coffee to the African Union in {year}." for year in range(2002, 2008)]
    texts += [f"Kenya sold coffee to the port in {year}." for year in range(1900, 1990)]
    assert library.later_words(texts, 1997) == {"African Union", "African", "Union"}


def test_a_page_about_later_years_gives_no_passage():
    text = " ".join(["The old army of the state lost the war of 1991 and burned the wells."] * 4)
    later = [("", " ".join(f"The Iraq War went on in {year}." for year in range(2003, 2012))), ("Background", text)]
    assert not list(library.passages("Iraq War", later, 1997, set()))
    assert not list(library.passages("Smartphone", [("", text)], 1997, {"smartphone"}))
    assert not list(library.passages("2004 Indian Ocean earthquake", [("Background", text)], 1997, set()))
    assert list(library.passages("Gulf War", [("", "The war began in 1990."), *later], 1997, set()))


@pytest.fixture
def pages(tmp_path):
    path = tmp_path / "library.db"
    texts = {
        "Land reform in Japan": "Tenants bought the fields of their landlords in 1947, and rents fell.",
        "Suez Canal": "Egypt took the canal company in 1956, and ships stopped at the port.",
        "Marshall Plan": "Dollars bought grain and machines for ports and villages from 1948.",
    }
    found = [Passage(page, "Effects", text) for page, text in texts.items()]
    library.write(path, [*found, Passage("Suez Canal", "Tolls", "Ships paid tolls to the company from 1869.")])
    return path


def test_a_search_gives_one_passage_of_each_page_the_best_first(pages):
    assert [p.page for p in library.search(pages, "Suez Canal, which port lost ships?", 3)] == [
        "Suez Canal",
        "Marshall Plan",
    ]
    assert not library.search(pages, "Volcanoes?", 3)
    assert not library.search(pages, "???", 3)


def test_common_words_do_not_count_and_a_page_in_the_question_comes_first(tmp_path):
    found = [Passage(f"Town {n}", "", "The people of the town had a policy on grain.") for n in range(200)]
    found.append(Passage("Relief trains", "", "Trains ended the famine, and relief followed each famine."))
    found.append(Passage("Famine of 1921", "", "People died, and a policy on grain came late."))
    library.write(tmp_path / "library.db", found)
    answer = library.search(tmp_path / "library.db", "Which policy of the people ended the famine of 1921?", 3)
    assert [p.page for p in answer] == ["Famine of 1921", "Relief trains"]


def test_a_page_that_was_read_comes_last_unless_the_question_names_it(pages):
    for read, new in (("Suez Canal", "Marshall Plan"), ("Marshall Plan", "Suez Canal")):
        assert [p.page for p in library.search(pages, "Port?", 3, frozenset([read]))] == [new, read]
        assert library.search(pages, f"{read}, port?", 3, frozenset([read]))[0].page == read
    # A page that fits less than half as well does not take the first place.
    assert library.search(pages, "Port, ships, canal, company?", 3, frozenset(["Suez Canal"]))[0].page == "Suez Canal"


def test_the_map_finds_the_page_that_speaks_of_the_subject_in_other_words(tmp_path):
    found = [Passage(f"Tax {n}", "", "Workers paid a tax on wages and income.") for n in range(12)]
    found += [Passage(f"Battle {n}", "", "Soldiers of the army and the navy fought.") for n in range(12)]
    found += [Passage(f"Town {n}", "", "The town had a market and a school.") for n in range(24)]
    found += [Passage("Port A", "", "The port had a navy."), Passage("Port B", "", "The port had an income.")]
    library.write(tmp_path / "library.db", found)
    answer = [p.page for p in library.search(tmp_path / "library.db", "Which port paid wages and a tax?", 30)]
    assert answer.index("Port B") < answer.index("Port A")


def test_a_question_can_stay_in_one_page(pages):
    found = library.search(pages, "suez canal: tolls of the company", 3)
    assert [p.name for p in found] == ["Suez Canal, Tolls", "Suez Canal, Effects"]


def test_a_run_with_a_library_keeps_it_and_replays_from_it(tmp_path, pages):
    run = played(tmp_path / "runs", "a", library=str(pages), years=3)
    answers = [event for event in run.record.events if event.kind == "reading"]
    assert answers
    assert all(event.data["pages"] for event in answers)
    assert (run.folder / "library.db").samefile(pages)
    pages.unlink()  # a new build makes a new file
    Run(run.folder, adapters={}).play()  # a replay stops at the first difference


def test_a_run_does_not_start_without_its_library(tmp_path):
    with pytest.raises(FileNotFoundError, match="aiun library"):
        new_run(tmp_path / "runs", library=str(tmp_path / "none.db"))
    assert not (tmp_path / "runs").exists()


def test_a_build_needs_no_internet_when_the_pages_are_here(tmp_path):
    (tmp_path / "raw").mkdir()
    text = "== Effects ==\n" + " ".join(["The grain pact of 1954 moved grain from the port to the villages."] * 4)
    page = {"title": "Grain pact", "id": 7, "text": text}
    library._file(tmp_path / "raw", "Grain pact").write_bytes(gzip.compress(json.dumps(page).encode()))
    (tmp_path / "pages.toml").write_text('last_year = 1997\nlater_words = []\n["farming"]\n"Grain pact" = 0\n')
    library.build(tmp_path / "pages.toml")
    assert '"Grain pact" = 7' in (tmp_path / "pages.toml").read_text()
    assert [p.name for p in library.search(tmp_path / "library.db", "grain", 3)] == ["Grain pact, Effects"]
