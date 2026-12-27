"""The people, the rich and their government: RULES.md, Rule 11."""

import json

import pytest
from helpers import PLAYERS, InvalidReply, growth, invest, new_world, play_year

from aiun import dispatch
from aiun.rules import government, people
from aiun.world import World

WAR = {"verb": "use force", "target": "Africa", "size": "large", "aims": [{"aim": "tribute"}], "words": "War."}


def act(world, player, *actions, ruling=None, **parts):
    """One year in which one player acts. `ruling` adds to the ruling of its first action."""
    ruled = [{"order": f"{player} {world.year + 1}-1", "happens": True, "account": "done", **ruling}] if ruling else []
    play_year(world, {player: {"actions": list(actions), **parts}}, {"rulings": ruled})


def other(words, **fields) -> dict:
    return {"verb": "other", "words": words, **fields}


def newest(world, kind, name):
    """The newest event of a kind about one region."""
    return [event for event in world.record.events if event.kind == kind and event.data.get("player") == name][-1]


def causes_of(world, name, who="people") -> dict:
    return newest(world, who, name).data["causes"]


def against(world, name="Europe") -> float:
    return world.players[name]["against"]


def group_of(world, million, origin="Africa") -> int:
    people.displace(world, origin, million, "a flood")
    return int(list(world.groups)[-1])


# ---------------------------------------------------------------- the poorer half and the rich


def test_the_start_values_hold_still_on_the_trend_of_1997():
    world = new_world()
    start = {me: {**world.players[me]} for me in PLAYERS}
    play_year(world)
    for me in PLAYERS:
        rates = world.setup["players"][me]["rates"]
        for who, income, share in (
            ("against", "poorer income", "share"),
            ("rich_against", "rich income", "rich_share"),
        ):
            assert world.players[me][who] == pytest.approx(start[me][who], abs=0.5)
            then, now = (values[me][income] for values in world.ledgers.values())
            assert 100 * (now / then - 1) == pytest.approx(rates["growth"] + rates[share], abs=0.05)


def test_the_income_of_each_side_is_its_share_of_the_gdp():
    world = new_world()
    person = world.value("Africa", "GDP per person")
    assert world.value("Africa", "poorer income") == pytest.approx(person * 7.9 / 50)
    assert world.value("Africa", "rich income") == pytest.approx(person * 22.1)


@pytest.mark.parametrize(
    "into, share, rich_share",
    [("services", 0.4 * (50 - 15.6), 0.4 * (1 - 12.4)), ("growth", -0.1 * (50 - 15.6), -0.1 * (1 - 12.4)),
     ("reach", 0.4 * (1 - 15.6), 0.4 * (90 - 12.4)), ("networks", 0, 0)],
)  # fmt: skip
def test_who_gets_the_money_of_a_policy(into, share, rich_share):
    world = new_world()
    play_year(world, {"Europe": {"actions": [invest(into)]}})
    p = world.players["Europe"]
    assert p["share"] == pytest.approx(15.6 * (1 - 0.0171) + share / 100, abs=0.002)
    assert p["rich_share"] == pytest.approx(12.4 * (1 + 0.0214) + rich_share / 100, abs=0.002)


def test_weapons_make_the_rich_richer_and_disarmament_does_the_opposite():
    shares = {}
    for into in ("armed forces", "networks", "disarmament"):
        world = new_world()
        play_year(world, {"America": {"actions": [invest(into)]}})
        shares[into] = [world.players["America"][share] for share in ("rich_share", "share")]
    rich, poorer = zip(*shares.values(), strict=True)
    assert rich[0] > rich[1] > rich[2] and poorer[0] < poorer[1] < poorer[2]


def test_more_equality_means_fewer_people_against_the_government():
    world, level = new_world(), government.People().level
    assert level(world, "Africa") == pytest.approx(60 - 2 * 7.9)
    assert level(world, "Europe") < level(world, "America") < level(world, "Africa")


@pytest.mark.parametrize("change, points", [(-20, 15), (0, 1.97), (1.38, 0), (10, -5)])
def test_only_their_income_counts_for_the_rich_and_they_want_it_to_grow(change, points):
    world = new_world()
    world.set("players/America/gdp", world.players["America"]["gdp"] * (1 + change / 100), "a test")
    world.set("players/America/food_total", world.players["America"]["food_total"] * 0.8, "a test")
    play_year(world)
    assert causes_of(world, "America", "rich").get("their income", 0) == pytest.approx(points, abs=0.05)
    assert set(causes_of(world, "America", "rich")) <= {"their income", "time"}


def test_a_dollar_of_the_rich_counts_three_times_in_the_pressure_on_a_government():
    world = new_world()
    assert world.value("Africa", "pressure") == pytest.approx((3 * 0.221 * 54 + 0.779 * 44) / (3 * 0.221 + 0.779))
    world.set("players/Africa/rich_share", 50, "a test")
    assert world.value("Africa", "pressure") == pytest.approx((3 * 54 + 44) / 4)
    del world.rules["rich"]["weight"]  # a run of version 3
    assert world.value("Africa", "pressure") == pytest.approx((54 + 44) / 2)


def test_the_referee_can_give_services_and_change_both_values_with_a_rule():
    world, name = new_world(), "Land for those who work it"
    parts = dict.fromkeys(("case", "effect", "cost", "risk", "ends", "sizes"), "The land of the state.")
    rule = {"source": "Africa 1998-1", "name": name, "account": "No rule covers it.", **parts}
    uses = [{"rule": name, "value": value, "player": "Africa", "change": change, "cost": "large"}
            for value, change in (("share", 4), ("against", -4))]  # fmt: skip
    effects = [{"kind": "services", "player": "Africa", "size": "large"}]
    ruling = {"order": "Africa 1998-1", "happens": True, "account": "done", "effects": effects, "uses": uses}
    orders = {"Africa": {"actions": [other("We share out the land.")]}}
    play_year(world, orders, {"rulings": [ruling], "rules": [rule]})
    with_rule = 7.9 * 1.04 * 1.003
    with_both = with_rule + 0.4 * (50 - with_rule) / 100
    assert world.players["Africa"]["share"] == pytest.approx(with_both)
    assert against(world, "Africa") < 44
    play_year(world)  # the use had one year, and what the services gave stays
    assert world.players["Africa"]["share"] == pytest.approx(with_both / 1.04 * 1.003)


# ---------------------------------------------------------------- the quality of life


def test_the_quality_of_life_of_1997():
    values = {me: new_world().value(me, "quality") for me in PLAYERS}
    assert values == pytest.approx({"Europe": 75.7, "Asia": 39.4, "Africa": 20.6, "America": 69.9}, abs=0.1)


def test_a_rich_region_does_not_forgive_a_loss_that_leaves_it_with_enough():
    """Europe has more food after the loss than Asia had before it, and its people are as angry as those of Asia."""
    world = new_world()
    world.set("players/Europe/food_total", world.players["Europe"]["food_total"] * 0.9, "a test")
    play_year(world)
    assert world.players["Europe"]["food"] > world.setup["players"]["Asia"]["food"]
    assert causes_of(world, "Europe")["the quality of life"] == 15 and not causes_of(world, "Europe").get("hunger")


def test_the_same_loss_of_income_weighs_the_same_in_a_rich_and_in_a_poor_region():
    points = {}
    for name in ("America", "Asia"):
        world = new_world()
        rates, start = world.setup["players"][name]["rates"], world.players[name]["gdp"]
        world.set(f"players/{name}/gdp", start * 0.95 / (1 + (rates["growth"] + rates["share"]) / 100), "a test")
        rates["food"] = 0
        play_year(world)
        points[name] = causes_of(world, name)["the quality of life"]
    assert points == pytest.approx({"America": 7.4, "Asia": 7.4}, abs=0.1)


def test_a_good_year_does_not_undo_a_bad_one():
    calm, world = new_world(), new_world()
    for factor in (0.9, 1 / 0.9, 1):
        world.set("players/Europe/food_total", world.players["Europe"]["food_total"] * factor, "a test")
        play_year(calm), play_year(world)
    assert world.value("Europe", "quality") == pytest.approx(calm.value("Europe", "quality"))
    assert against(world) > against(calm) + 5


def test_people_blame_the_attacker_too_in_the_first_year_of_a_war_at_home():
    world = new_world()
    act(world, "America", WAR)
    assert causes_of(world, "Africa")["the quality of life"] == 5
    play_year(world)
    assert "the quality of life" in causes_of(world, "Africa")
    assert 44 < world.ledgers[1998]["Africa"]["against"] < 50


# ---------------------------------------------------------------- relief


def hungry(name, relief=None, year=0) -> World:
    """Two years with a loss of food in the first one, and with relief in one of them."""
    world = new_world()
    world.set(f"players/{name}/food_total", world.players[name]["food_total"] * 0.9, "a test")
    for count in range(2):
        act(world, name, *([invest("relief", relief)] if relief and count == year else []))
    return world


@pytest.mark.parametrize("year", [0, 1], ids=["in the bad year", "one year later"])
def test_relief_does_more_in_a_rich_region_and_never_takes_away_all_the_anger(year):
    eased = {me: -causes_of_year(hungry(me, "large", year), me, 1998 + year)["relief"] for me in PLAYERS}
    assert eased["Europe"] == pytest.approx(9, abs=0.3) and eased["America"] == pytest.approx(9, abs=0.3)  # 60% of 15
    assert eased["Asia"] < 2 and eased["Africa"] < 1
    assert eased["Africa"] < eased["Asia"] < eased["Europe"]


def causes_of_year(world, name, year) -> dict:
    [event] = [e for e in world.record.events if e.kind == "people" and (e.year, e.data["player"]) == (year, name)]
    return event.data["causes"]


def test_a_larger_relief_does_more_and_its_debt_costs_growth_for_five_years():
    calm = hungry("Europe")
    results = [hungry("Europe", size) for size in ("small", "medium", "large")]
    assert against(calm) > against(results[0]) > against(results[1]) > against(results[2])
    calm, world = new_world(), new_world()
    act(world, "Europe", invest("relief"))
    play_year(calm)
    assert growth(world, "Europe") == pytest.approx(growth(calm, "Europe"))
    for _ in range(5):
        play_year(calm), play_year(world)
        assert growth(world, "Europe") == pytest.approx(growth(calm, "Europe") - 0.25)
    play_year(calm), play_year(world)
    assert growth(world, "Europe") == pytest.approx(growth(calm, "Europe"))


def test_relief_without_a_loss_does_nothing_and_there_is_no_second_one_before_the_debt_ends():
    world = new_world()
    act(world, "America", invest("relief"))
    assert not causes_of(world, "America").get("relief")
    assert not world.policies_of("America")
    assert "You pay for your last relief until 2003." in dispatch.dispatch(world, "America")
    for _ in range(4):
        with pytest.raises(InvalidReply, match="until 2003"):
            act(world, "America", invest("relief", "small"))
        world.year -= 1  # the reply was invalid, so the year did not happen
        play_year(world)
    act(world, "America", invest("relief", "small"))
    assert world.players["America"]["debt_until"] == 2008


@pytest.mark.parametrize("wrong", [{"size": "none"}, {"secret": True}])
def test_relief_is_public_and_happens_once(wrong):
    with pytest.raises(InvalidReply, match="happens once"):
        act(new_world(), "Europe", invest("relief") | wrong)


def test_a_new_government_starts_with_no_anger_that_relief_could_take_away():
    world = falling()
    world.set("players/Africa/food_total", world.players["Africa"]["food_total"] * 0.9, "a test")
    play_year(world)
    assert newest(world, "fall", "Africa") and world.players["Africa"]["anger"] == 0


@pytest.mark.parametrize(
    "player, alone, helped",
    [("Europe", (27, 42, 35, 34, 33, 33), (27, 33, 28, 29, 29, 30)),
     ("Asia", (22, 40, 34, 32, 30, 29), (22, 38, 33, 31, 29, 28)),
     ("Africa", (44, 59, 52, 50, 49, 48), (44, 58, 51, 50, 49, 48)),
     ("America", (36, 52, 44, 42, 41, 40), (36, 43, 37, 37, 37, 36))],
)  # fmt: skip
def test_the_examples_of_relief_in_the_rules_document(player, alone, helped):
    for expected, actions in ((alone, []), (helped, [invest("relief")])):
        world, factors = new_world(), (0.9, 1 / 0.9, 1, 1, 1)
        for year, factor in enumerate(factors):
            world.set(f"players/{player}/food_total", world.players[player]["food_total"] * factor, "a test")
            act(world, player, *(actions if year == 0 else []))
        assert tuple(round(world.ledgers[year][player]["against"]) for year in range(1997, 2003)) == expected


# ---------------------------------------------------------------- what turns people away


def test_newcomers_turn_people_against_their_government_and_later_they_work():
    calm, world = new_world(), new_world()
    number = group_of(world, 7.3)
    act(world, "Europe", people=[{"group": number, "places": 7.3}])
    play_year(calm)
    share = 100 * 7.3 / world.players["Europe"]["population"]
    first = against(world) - against(calm)
    assert causes_of(world, "Europe")["newcomers"] == pytest.approx(10 * share)
    assert first > 10 * share + 1  # they also share the income and the food
    assert "More because of: the quality of life, newcomers." in newest(world, "people", "Europe").text
    lost = world.value("Europe", "GDP per person") / calm.value("Europe", "GDP per person")
    for _ in range(5):
        play_year(calm), play_year(world)
    assert world.value("Europe", "GDP per person") / calm.value("Europe", "GDP per person") > lost + 0.8 * share / 100


def test_people_who_come_home_are_no_newcomers():
    world = new_world()
    number = group_of(world, 5)
    act(world, "Europe", people=[{"group": number, "places": 5}])
    number = next(int(key) for key, group in world.groups.items() if group["at"] == "Europe")
    asks = {"group": number, "wants": "to return", "account": "They want to go home."}
    play_year(world, decision={"groups": [asks]})
    play_year(world, decision={"groups": [asks | {"goes_to": "Africa"}]})
    assert world.groups[str(number)]["at"] == "Africa"
    assert "newcomers" not in causes_of(world, "Africa")


def test_people_without_protection_do_not_work_and_stay_a_burden():
    causes = {}
    for answer in ("grant", "refuse"):
        world = new_world()
        number = group_of(world, 7.3)
        comes = {"group": number, "wants": "a place", "goes_to": "Europe", "account": "They come."}
        play_year(world, decision={"groups": [comes]})
        act(world, "Europe", people=[{"group": number, "protection": answer}])
        causes[answer] = causes_of(world, "Europe")
        assert bool(world.effects) is (answer == "grant")
    assert "people with no home" in causes["refuse"] and "people with no home" not in causes["grant"]


def test_a_war_brings_people_together_and_then_makes_them_tired():
    calm, world = new_world(), new_world()
    seen = []
    for year in range(4):
        play_year(calm)
        play_year(world, {"America": {"actions": [WAR]}} if year == 0 else {})
        seen.append(against(world, "America") - against(calm, "America"))
    assert seen[0] == pytest.approx(-5, abs=0.2)
    assert seen[0] < seen[1] < seen[2] < seen[3]
    texts = [event.text for event in world.record.events if event.kind == "people" and "America" in event.text]
    assert "Fewer because of: the quality of life, the start of a war." in texts[0]
    assert "More because of: a long war, inequality." in texts[1]


@pytest.mark.parametrize("gives_up, winner, loser", [("Africa", "America", "Africa"), ("America", "Africa", "America")])
def test_a_victory_helps_a_government_and_a_lost_war_hurts_it(gives_up, winner, loser):
    world = new_world()
    act(world, "America", WAR)
    act(world, gives_up, peace=[{"to": winner, "act": "surrender", "words": "It is over."}])
    assert causes_of(world, winner)["a victory"] == -5 and causes_of(world, loser)["a lost war"] == 10
    play_year(world)
    assert causes_of(world, loser).get("the rule of others", 0) == (5 if loser == "Africa" else 0)


def test_hunger_and_a_weak_economy_turn_people_away():
    world = new_world()
    world.set("players/Africa/food_total", world.players["Africa"]["food_total"] * 0.9, "a test")
    world.set("players/Africa/gdp", world.players["Africa"]["gdp"] * 0.97, "a test")
    play_year(world)
    causes = causes_of(world, "Africa")
    assert causes["hunger"] == pytest.approx(2 * 2350 * (1 - 0.9 * 1.0054) / 100)
    assert causes["the quality of life"] == 15  # the most of one year


def test_one_year_changes_the_share_by_a_limited_part():
    world = new_world()
    world.set("players/Africa/gdp", world.players["Africa"]["gdp"] * 0.4, "a test")
    play_year(world)
    assert against(world, "Africa") == pytest.approx(44 + 15, abs=0.3)


# ---------------------------------------------------------------- what follows


def falling(share=90, rich=54, **changes):
    world = new_world(chance=True, **changes)
    world.rules["people"] |= {"fall": 100}
    world.rules["climate"]["event_most"] = world.rules["internal_war"]["chance"] = 0
    world.set("players/Africa/against", share, "a test")
    world.set("players/Africa/rich_against", rich, "a test")
    return world


@pytest.mark.parametrize("share, rich, by", [(90, 20, "people"), (40, 100, "rich"), (90, 60, "people")])
def test_a_side_brings_down_a_government_and_the_next_one_starts_with_no_policies(share, rich, by):
    world = falling(share, rich)
    act(world, "Africa", invest("growth"), invest("services"))
    event = newest(world, "fall", "Africa")
    said = f"The {by} of Africa bring down their government. A new one takes over, and the old policies end."
    assert event.text == said and event.data["by"] == by
    assert event.public and world.record.events[event.because[0] - 1].kind == by
    assert not world.policies_of("Africa")
    for side in government.SIDES:
        assert world.players["Africa"][side.against] <= side.level(world, "Africa") + 1e-9
    assert "Africa: growth" not in dispatch.registers(world, "Africa")


def test_a_government_with_a_pressure_below_half_cannot_fall():
    world = falling(share=49, rich=40)
    play_year(world)
    assert not [e for e in world.record.events if e.kind == "fall"]


def test_a_policy_that_a_winner_set_outlasts_a_fall():
    world = falling()
    terms = {"aim": "terms", "into": "clean energy", "size": "small"}
    act(world, "America", {**WAR, "aims": [terms]})
    world.set("players/Africa/against", 90, "a test")
    act(world, "Africa", peace=[{"to": "America", "act": "surrender", "words": "It is over."}])
    assert newest(world, "fall", "Africa") and list(world.policies_of("Africa")) == ["Africa: clean energy"]


@pytest.mark.parametrize("share, chance", [(20, 0.016), (40, 0.064), (80, 0.256)])
def test_a_war_inside_is_more_likely_when_more_people_are_against_the_government(share, chance):
    world = new_world(chance=True)
    world.set("players/Asia/against", share, "a test")
    play_year(world)
    draws = {row["key"]: json.loads(row["chances"]) for row in world.record.rows("draws")}
    [found] = [given["yes"] for key, given in draws.items() if "war inside the region" in key and "Asia" in key]
    assert found == pytest.approx(chance)


def stop(player, to, how) -> dict:
    return {player: {"peace": [{"to": to, "act": how, "words": "We stop."}]}}


def pays_for(player, into) -> dict:
    return {1998: {player: {"actions": [invest(into)]}}}


def beaten_by_america(player) -> dict:
    """America attacks in 1998, and the other side surrenders in the third year."""
    return {1998: {"America": {"actions": [WAR | {"target": player}]}}, 2000: stop(player, "America", "surrender")}


@pytest.mark.parametrize(
    "side, player, orders, expected",
    [
        ("against", "Europe", {}, (27, 27, 28, 28, 29, 29, 30, 32)),
        ("against", "Europe", pays_for("Europe", "services"), (27, 27, 27, 27, 27, 27, 27, 28)),
        ("against", "Europe", 2, (27, 31, 31, 31, 31, 31, 31, 32)),
        ("against", "Europe", 12, (27, 42, 40, 38, 36, 35, 34, 33)),
        ("against", "America", beaten_by_america("Africa"), (36, 31, 37, 31, 32, 33, 33, 35)),
        ("against", "America", {1998: {"America": {"actions": [WAR]}}, 2004: stop("America", "Africa", "withdraw")},
         (36, 31, 37, 41, 45, 48, 51, 42)),
        ("against", "Africa", beaten_by_america("Africa"), (44, 49, 63, 71, 72, 73, 73, 73)),
        ("rich_against", "America", {}, (40, 40, 40, 40, 40, 40, 40, 40)),
        ("rich_against", "America", pays_for("America", "services"), (40, 41, 42, 43, 43, 44, 44, 45)),
        ("rich_against", "America", pays_for("America", "growth"), (40, 40, 40, 40, 39, 38, 37, 34)),
        ("rich_against", "America", beaten_by_america("Asia"), (40, 41, 42, 38, 35, 33, 31, 30)),
    ],
    ids=["no orders", "services", "2 million", "12 million", "a victory", "a long war", "a lost war",
         "the rich: no orders", "the rich: services", "the rich: growth", "the rich: a victory"],
)  # fmt: skip
def test_the_examples_of_the_rules_document(side, player, orders, expected):
    """The tables at the end of Rule 11. A number in place of orders gives a home to so many million people."""
    world = new_world()
    if isinstance(orders, int):
        number = group_of(world, orders)
        orders = {1998: {player: {"people": [{"group": number, "places": orders}]}}}
    for year in range(1998, 2008):
        play_year(world, orders.get(year))
    seen = {year: world.ledgers[year][player][side] for year in world.ledgers}
    assert tuple(round(seen[year]) for year in (*range(1997, 2004), 2007)) == expected


# ---------------------------------------------------------------- who reads it


def test_everybody_reads_about_the_people_and_the_rich_and_only_the_government_about_its_economy():
    world = new_world()
    act(world, "Europe", invest("clean energy", secret=True), invest("growth"))
    play_year(world)
    for reader in ("public", "Asia"):
        for side in government.SIDES:
            assert len(world.record.view(reader, 1999, {side.who})) == 4
    [own] = world.record.view("Europe", 1999, {"economy"})
    assert "Up because of: large investment in growth." in own.text
    assert "Down because of: large investment in clean energy; large investment in growth." in own.text
    assert not [e for e in world.record.view("Asia") if "clean energy" in e.text]


def test_a_government_reads_what_newcomers_cost_in_the_first_year():
    world = new_world()
    number, before = group_of(world, 12), world.value("Europe", "GDP per person")
    play_year(world, {"Europe": {"people": [{"group": number, "places": 12}]}})
    change = 100 * (world.value("Europe", "GDP per person") / before - 1)
    [own] = world.record.view("Europe", 1998, {"economy"})
    assert own.text == f"The GDP per person of Europe changed by {change:+.1f}%. Down because of: newcomers."


def test_a_nuclear_attack_makes_no_survivor_richer():
    """The referee takes half of the people and only a tenth of the GDP. The dead make nothing."""
    world = new_world()
    before, half = world.value("Asia", "GDP per person"), world.players["Asia"]["population"] / 2
    attack = {"verb": "use force", "size": "nuclear", "target": "Asia", "weapons": 1, "kilotons": 1, "words": "Go."}
    losses = [{"player": "Asia", "dead": half, "displaced": 0, "gdp": 10, "food": 0}]
    nuclear = {"losses": losses, "pairs": dict.fromkeys(world.pairs, "Crisis"), "reason": "Test."}
    play_year(world, {"America": {"actions": [attack]}}, {"nuclear": nuclear})
    assert world.value("Asia", "GDP per person") == pytest.approx(before * 1.0345)
    [own] = world.record.view("Asia", 1998, {"economy"})
    assert own.text.endswith("Down because of: nuclear attack.")


def test_a_government_does_not_read_about_a_secret_act_against_it():
    world = new_world()
    ruling = {"effects": [{"kind": "growth", "player": "Asia", "size": "large", "loss": True}], "seen_by": []}
    act(world, "Europe", other("We stop their machines.", secret=True), ruling=ruling)
    play_year(world)
    [own] = world.record.view("Asia", 1999, {"economy"})
    assert "Europe" not in own.text
