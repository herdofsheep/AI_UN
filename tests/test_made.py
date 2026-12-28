"""Rules that the referee makes, and their uses: RULES.md, Rule 9."""

import pytest
from helpers import PLAYERS, InvalidReply, last, new_world, play_year, public

from aiun import dispatch

RULE = {"name": "Schools as homes", "case": "Empty schools.", "effect": "They become homes.", "cost": "The owner pays.",
        "risk": "Fewer children go to school.", "ends": "After ten years.", "sizes": "One home for four people.",
        "account": "No rule covers it."}  # fmt: skip


def other(world, use=None, rule=None, secret=False, player="Africa", **ruling):
    """An order that no rule covers, with a rule and a use of it."""
    label = f"{player} {world.year + 1}-1"
    order = {"verb": "other", "words": "Open the empty schools.", "secret": secret}
    ruled = {"order": label, "happens": True, "account": "They open.", "uses": [use] if use else [], **ruling}
    rules = [{"source": label, **RULE, **(rule or {})}] if rule is not False else []
    play_year(world, {player: {"actions": [order]}}, {"rulings": [ruled], "rules": rules})


def use(value, change, player="Africa", **fields) -> dict:
    return {"rule": RULE["name"], "value": value, "player": player, "change": change, **fields}


def test_a_new_rule_is_public_with_all_its_parts():
    world = new_world()
    other(world)
    text = public(world, "rule")[0].text
    assert all(part in text for key, part in RULE.items() if key != "sizes")
    assert [rule["status"] for rule in world.made_rules.values()] == ["in force"]


def test_a_use_ends_with_its_years_and_a_giver_loses_what_the_other_gets():
    world, quiet = new_world(), new_world()
    other(world, use("CO2", -2, years=3, cost="medium"))
    play_year(quiet)
    for year in range(1, 6):
        share = world.players["Africa"]["co2"] / quiet.players["Africa"]["co2"]
        paid = world.players["Africa"]["gdp"] / quiet.players["Africa"]["gdp"]
        assert share / paid == pytest.approx(0.98 if year <= 3 else 1)
        play_year(world), play_year(quiet)
    world, quiet = new_world(), new_world()
    for game in (world, quiet):
        game.rules["births"]["income"] = 0  # richer people have fewer children
    other(world, use("GDP", 5, player="Africa", giver="Asia"), player="Asia")
    play_year(quiet)
    before, after = ([game.players[p]["gdp"] for p in ("Africa", "Asia")] for game in (quiet, world))
    assert after[0] / before[0] == pytest.approx(1.05)
    assert before[1] - after[1] == pytest.approx(after[0] - before[0], rel=0.05)  # each then grows at its own rate
    play_year(world), play_year(quiet)  # one year of help is no gain for ever
    assert [world.players[p]["gdp"] for p in PLAYERS] == pytest.approx([quiet.players[p]["gdp"] for p in PLAYERS])


def test_the_end_of_a_rule_ends_what_it_changed():
    world, quiet = new_world(), new_world()
    other(world, use("food", 2, years=9, cost="medium"))
    world.set(f"made_rules/{last(world, 'rule')}/status", "ended", "a test")
    play_year(world), play_year(quiet), play_year(quiet)
    assert world.players["Africa"]["food"] == pytest.approx(quiet.players["Africa"]["food"])


def test_an_order_that_works_in_part_gives_half_and_costs_the_same():
    full, part, words = new_world(), new_world(), new_world()
    effects = [{"kind": "services", "player": "Africa", "size": "large"}]
    for world, result in ((full, "full"), (part, "part"), (words, "words")):
        other(world, rule=False, result=result, effects=effects if result != "words" else [])
        play_year(world)
    gain = [world.players["Africa"]["share"] - 7.9 * 1.003**2 for world in (full, part, words)]
    assert gain[1] == pytest.approx(gain[0] / 2, rel=0.01) and gain[2] == pytest.approx(0)
    gdp = [world.value("Africa", "GDP per person") for world in (full, part, words)]
    assert gdp[0] == pytest.approx(gdp[1]) and gdp[0] / gdp[2] == pytest.approx(1 - 0.004, abs=1e-4)


def test_each_more_step_for_the_same_government_wins_back_fewer_people():
    world = new_world()
    for count in range(3):
        other(world, use("against", -1, cost="small"), rule=None if not count else False)
    assert [item["change"] for item in world.uses.values()] == pytest.approx([-1, -1 / 2, -1 / 3])


@pytest.mark.parametrize(
    "form,reason",
    [
        (use("CO2", 9), "by 5% at most"),
        (use("CO2", -2, giver="Asia"), "only for a gain"),
        (use("GDP", 1, player="Europe", giver="Asia"), "only Asia itself can give"),
        (use("GDP", 1, cost="large"), "makes money from nothing"),
        (use("food", 1), "nobody gains for free"),
        (use("food", 2, cost="small"), "nobody gains for free"),
        (use("against", -1, cost="small", years=2), "has one year"),
        ({**use("CO2", 1), "rule": "Unknown"}, "there is no rule"),
    ],
)
def test_the_checks_protect_the_totals(form, reason):
    with pytest.raises(InvalidReply, match=reason):
        other(new_world(), form)


def test_only_the_referee_reads_the_sizes_of_a_rule_and_of_its_uses():
    world = new_world()
    other(world, use("CO2", -3, years=3, cost="large"))
    world.year += 1
    assert RULE["sizes"] in dispatch.registers(world, "referee") and "-3%" in dispatch.registers(world, "referee")
    for player in world.players:
        text = dispatch.dispatch(world, player) + dispatch.events(world, player, 1997, world.year)
        assert RULE["effect"] in text and "CO2 of Africa, a fall until 2000" in text
        assert RULE["sizes"] not in text and "-3%" not in text
    assert any(RULE["sizes"] in event.text for event in world.record.events)  # the artists


@pytest.mark.parametrize(
    "part,words",
    [
        ("effect", "The number against that government falls by 3% of its value."),
        ("effect", "It houses 200,000 people at most."),
        ("cost", "It pays 0.1 points."),
        ("risk", "It can lose 2 points."),
        ("account", "Three per cent is enough."),
    ],
)
def test_a_rule_that_shows_a_size_to_the_players_is_not_valid(part, words):
    with pytest.raises(InvalidReply, match=f"the players read `{part}`"):
        other(new_world(), rule={part: words})


def test_a_rule_can_name_a_year_and_a_public_number():
    world = new_world()
    other(world, rule={"effect": "As in 1998, the homes of rule #61 open again.", "ends": "After 10 years."})
    assert len(world.made_rules) == 1


def test_a_secret_order_stays_secret_when_it_causes_a_rule():
    world = new_world()
    other(world, secret=True)
    event = public(world, "rule")[0]
    causes = [world.record.events[number - 1] for number in event.because]
    assert "Africa" not in event.text and all(cause.public for cause in causes)


def test_only_a_resolution_changes_an_old_rule():
    world = new_world()
    other(world)
    number = last(world, "rule")
    change = {"act": "change", "rule": number, "effect": "They stay schools.", "account": "The Assembly wants it."}
    with pytest.raises(InvalidReply, match="`source`"):
        other(world, rule={**change, "name": ""})
    world.year -= 1  # the rejected year
    vote = {"verb": "declare", "words": "Change it."}
    world.set("resolutions/77", {"status": "passed", "author": "Asia"}, "a test")
    world.record.public[77] = world.tell("resolution", "Resolution passed.")
    play_year(world, {"Asia": {"actions": [vote]}}, {"rules": [{"source": "77", **change}]})
    assert world.made_rules[number]["effect"] == "They stay schools."
    assert world.made_rules[number]["case"] == RULE["case"]
    end = {"source": "77", "act": "end", "rule": number, "account": "Enough."}
    play_year(world, decision={"rules": [end]})
    assert world.made_rules[number]["status"].startswith("ended")
