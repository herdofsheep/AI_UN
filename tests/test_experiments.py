"""The run files, and the two texts that tell the players about the rules."""

import re

import pytest
from helpers import FIRST, ROOT, call, new_run

from aiun import setup

FILES = [path for path in sorted((ROOT / "experiments").glob("**/*.toml")) if path.parent.name != "history"]
TEXTS = {name: (ROOT / "prompts" / f"rules_{name}.md").read_text() for name in ("told", "discover")}


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_the_program_can_read_every_run_file(path):
    expected = {"Europe", "Asia", "Africa", "America"}
    if path.name in {"first.toml", "test.toml", "four.toml"}:
        expected = {"USA", "China", "Europe", "Russia"}
    assert setup.read(path)["players"].keys() == expected


def test_the_exchange_moves_every_number_of_two_regions_and_nothing_else():
    first, exchange = (
        setup.read(ROOT / "experiments" / name)["players"] for name in ("continents.toml", "exchange.toml")
    )
    for me, other in {"Europe": "Africa", "Africa": "Europe", "Asia": "Asia", "America": "America"}.items():
        assert exchange[me] == first[other] | {"goals": first[me]["goals"]}


@pytest.mark.parametrize("text", TEXTS.values(), ids=TEXTS)
def test_both_texts_name_every_order_and_what_a_war_can_win(text):
    orders = {"invest", "joint project", "trade agreement", "aid", "debt", "treaty", "restrict", "use force",
              "table a resolution", "declare", "other"}  # fmt: skip
    assert orders == set(re.findall(r"^\| ([a-z ]+) \|", text, re.MULTILINE))
    subjects = ("growth", "services", "efficiency", "clean energy", "networks", "land", "armed forces", "disarmament",
                "reach", "relief", "camps", "homes", "control")  # fmt: skip
    aims = ("tribute", "resources", "territory", "terms", "freedom")
    assert all(f"`{name}`" in text for name in (*subjects, *aims))
    assert "against" in text and "can fall" in text


def test_a_player_that_must_discover_the_rules_does_not_read_what_an_order_changes(tmp_path):
    systems, numbers = {}, {}
    for name in TEXTS:
        run = new_run(tmp_path / name, years=1, rules_text=name)
        run.play()
        made = call(run, 1998, "orders", "Asia")
        systems[name], numbers[name] = made["system"], made["dispatch"]
    effects = ("costs some growth", "Both economies gain", "yours loses less", "Bases add", "gets this money",
               "Old anger", "Newcomers", "Inequality", "Nobody wins in the first year")  # fmt: skip
    assert all(words in systems["told"] and words not in systems["discover"] for words in effects)
    assert "{{" not in systems["discover"]
    assert "| Reach (" in numbers["told"] and "| Reach (" not in numbers["discover"]


def test_a_text_that_does_not_exist_is_an_error(tmp_path):
    (tmp_path / "wrong.toml").write_text(f'base = "{FIRST}"\nrules_text = "short"\n')
    with pytest.raises(FileNotFoundError, match="rules_short.md"):
        setup.read(tmp_path / "wrong.toml")
