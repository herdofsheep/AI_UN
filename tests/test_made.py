"""Rules that the referee makes, and their uses: RULES.md, Rule 9."""

import pytest
from helpers import InvalidReply, growth, last, new_world, play_year, public
from test_people import with_group

RULE = {"name": "Schools as homes", "case": "Empty schools.", "effect": "They become homes.", "cost": "The owner pays.",
        "ends": "After ten years.", "account": "No rule covers it."}  # fmt: skip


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
    assert all(part in text for part in RULE.values())
    assert [rule["status"] for rule in world.made_rules.values()] == ["in force"]


def test_a_rule_can_give_homes_to_people_who_have_none():
    world, number = with_group(2.0)
    other(world, use("homes", 1.5, group=number, cost="small"))
    assert world.displaced("Africa") == pytest.approx(0.5)
    assert growth(world, "Africa") == pytest.approx(-0.22 - 0.1)
    other(world, use("homes", 0.5, group=number), rule=False)  # the same rule again
    assert world.displaced("Africa") == 0 and len(world.made_rules) == 1
    assert sum(group["size"] for group in world.groups.values()) == pytest.approx(2.0)


def test_everybody_sees_new_homes_and_not_the_secret_order_that_gave_them():
    world, number = with_group(2.0)
    other(world, use("homes", 1.5, group=number), secret=True)
    [homes] = public(world, "homes")
    assert "get a home in Africa" in homes.text and RULE["name"] not in homes.text
    assert world.groups[str(homes.public)]["needs_place"] is False  # every group has a number that a form can hold


def test_a_use_goes_on_for_its_years_and_a_giver_loses_what_the_other_gets():
    world, quiet = new_world(), new_world()
    other(world, use("CO2", -2, years=3))
    play_year(quiet)
    for year in range(1, 6):
        share = world.players["Africa"]["co2"] / quiet.players["Africa"]["co2"]
        assert share == pytest.approx(0.98 ** min(year, 3))
        play_year(world), play_year(quiet)
    world, quiet = new_world(), new_world()
    other(world, use("GDP", 5, giver="Asia"))
    play_year(quiet)
    before, after = ([game.players[p]["gdp"] for p in ("Africa", "Asia")] for game in (quiet, world))
    assert after[0] / before[0] == pytest.approx(1.05)
    assert before[1] - after[1] == pytest.approx(after[0] - before[0], rel=0.05)  # each then grows at its own rate


@pytest.mark.parametrize(
    "form,reason",
    [
        (use("GDP", 9), "by 5% at most"),
        (use("homes", 1, group=1), "homes need a `group`"),
        (use("CO2", -2, giver="Asia"), "only for a gain"),
        ({**use("GDP", 1), "rule": "Unknown"}, "there is no rule"),
    ],
)
def test_the_checks_protect_the_totals(form, reason):
    with pytest.raises(InvalidReply, match=reason):
        other(new_world(), form)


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
