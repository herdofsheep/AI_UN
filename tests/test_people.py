"""Displaced people, asylum, return and nuclear losses: RULES.md, Rules 6 and 8."""

import pytest
from helpers import PLAYERS, InvalidReply, new_world, play_year, public

from aiun import dispatch
from aiun.rules.births import residents
from aiun.rules.people import displace


def with_group(size=2.0, at="Africa", wants="a place", **changes):
    """A world with one group, and enough food for no other group to appear. Nobody finds a home alone."""
    world = new_world(**changes)
    world.rules["homes"]["alone"] = 0
    world.rules["food"]["enough"] = 0
    displace(world, at, size, "a flood")
    [number] = world.groups
    world.set(f"groups/{number}/wants", wants, "a test")
    return world, number


def totals(world) -> tuple:
    """People, GDP and food of the four regions."""
    players = world.players.values()
    food = sum(p["food"] * p["population"] for p in players)
    return tuple(map(pytest.approx, (sum(p["population"] for p in players), sum(p["gdp"] for p in players), food)))


def request(number, wants="a place", to=None, **more) -> dict:
    return {"groups": [{"group": number, "wants": wants, "goes_to": to, "account": "They say so.", **more}]}


def test_an_offer_of_places_moves_people_and_conserves_every_total():
    (world, number), (quiet, _) = with_group(), with_group()
    play_year(world, {"Europe": {"people": [{"group": number, "places": 5}]}})
    play_year(quiet)
    assert world.groups[number]["at"] == "Europe" and not world.groups[number]["needs_place"]
    before, after = quiet.players["Africa"], world.players["Africa"]
    assert before["population"] - after["population"] == pytest.approx(2)
    assert after["gdp"] == before["gdp"] and after["co2"] == before["co2"]
    assert after["food"] > before["food"]
    assert totals(world) == totals(quiet)
    population = world.players["Europe"]["population"]
    play_year(world)  # one year later: no second move, and the food total still has no jump
    assert world.players["Europe"]["population"] == pytest.approx(population * 1.002)
    assert world.players["Africa"]["food_total"] == pytest.approx(
        quiet.players["Africa"]["food_total"] * (1 + world.players["Africa"]["population_rate"] / 100) * 1.0054
    )


def test_a_group_that_waits_for_years_keeps_its_number_and_can_get_a_place():
    world, number = with_group()
    for _ in range(4):
        play_year(world)
    waiting = f"- In Africa, these groups from Africa still wait for a place: #{number} (2.0 million people)."
    assert dispatch.groups(world) == waiting
    play_year(world, {"Europe": {"people": [{"group": number, "places": 5}]}})
    hosted = f"- In Europe, these groups from Africa have a place: #{number} (2.0 million people)."
    assert dispatch.groups(world) == hosted


def test_two_offers_share_the_people_who_want_to_move():
    world, number = with_group(size=3.0)
    offers = {p: {"people": [{"group": number, "places": places}]} for p, places in (("Europe", 4), ("Asia", 2))}
    play_year(world, offers)
    where = {group["at"]: group["size"] for group in world.groups.values()}
    assert where == {"Europe": pytest.approx(2), "Asia": pytest.approx(1)}
    assert {group["origin"] for group in world.groups.values()} == {"Africa"}


def test_a_small_offer_leaves_the_rest_in_need():
    world, number = with_group(size=3.0)
    play_year(world, {"Europe": {"people": [{"group": number, "places": 1}]}})
    assert world.displaced("Africa") == pytest.approx(2)
    assert world.displaced("Europe") == 0


def test_silence_and_refusal_move_nobody():
    world, number = with_group()
    refuse = {"people": [{"group": number, "places": 0, "words": "We are full."}]}
    play_year(world, {"Europe": refuse})
    assert world.groups[number]["at"] == "Africa" and not public(world, "move")
    [policy] = public(world, "policy")
    assert policy.actor == "Europe" and policy.data["places"] == 0
    assert "offers no places" in policy.text and "takes no decision" not in policy.text


def test_a_group_can_arrive_with_no_invitation_and_a_refusal_sends_nobody_back():
    world, number = with_group()
    play_year(world, decision=request(number, to="Europe"))
    assert world.groups[number]["at"] == "Europe" and world.groups[number]["protection"] == "asked"
    population = world.players["Europe"]["population"]
    play_year(world, {"Europe": {"people": [{"group": number, "protection": "refuse", "words": "No."}]}})
    assert world.groups[number] | {"protection": "refuse", "needs_place": True} == world.groups[number]
    assert world.players["Europe"]["population"] == pytest.approx(population * 1.002)
    play_year(world, {"Europe": {"people": [{"group": number, "protection": "grant"}]}})
    assert world.displaced("Europe") == 0


def test_a_region_can_speak_about_its_own_people_at_home_and_no_number_changes():
    world, number = with_group()
    before = dict(world.groups[number])
    answer = {
        "group": number,
        "places": 1,
        "protection": "grant",
        "returning": "help",
        "words": "They sleep in schools.",
    }
    play_year(world, {"Africa": {"people": [answer]}})
    assert world.groups[number] == before
    assert public(world, "policy")[-1].text.endswith("in Africa): “They sleep in schools.”")


def test_only_the_region_that_received_a_group_decides_on_its_protection():
    world, number = with_group()
    grant = {"people": [{"group": number, "protection": "grant"}]}
    with pytest.raises(InvalidReply, match="only Africa decides on the protection of group"):
        play_year(world, {"Europe": grant})
    play_year(world, decision=request(number, to="Europe"))
    with pytest.raises(InvalidReply, match="only Europe decides on the protection of group"):
        play_year(world, {"Africa": grant})


def test_a_return_needs_a_request_from_an_earlier_year_and_an_open_route():
    world, number = with_group()
    with pytest.raises(InvalidReply, match="still in its own region, so it cannot want to return"):
        play_year(world, decision=request(number, "to return"))
    play_year(world, decision=request(number, to="Europe"))
    play_year(world, decision=request(number, "to return"))  # the route stays closed
    assert world.groups[number]["at"] == "Europe" and world.groups[number]["wants"] == "to return"
    play_year(world, decision=request(number, "to return", to="Africa"))
    assert world.groups[number]["at"] == "Africa" and not world.groups[number]["needs_place"]
    assert public(world, "move")[-1].data["how"] == "home, by its own choice"


@pytest.mark.parametrize("is_open", [True, False])
def test_a_deportation_keeps_the_order_the_danger_and_the_move_apart(is_open):
    world, number = with_group()
    play_year(world, decision=request(number, to="Europe"))
    ruling = {"order": "Europe 1999-1", "happens": is_open, "account": "Trains leave." if is_open else "No route."}
    ruling["effects"] = [{"kind": "forced move", "player": "Africa", "group": number}] if is_open else []
    order = {"verb": "other", "words": "Send the group back."}
    danger = request(number, "to stay", danger="The river still floods.")
    play_year(world, {"Europe": {"actions": [order]}}, {"rulings": [ruling], **danger})
    assert "It reports danger: The river still floods." in public(world, "request")[-1].text
    assert "Send the group back." in public(world, "ruling")[-1].text
    assert (public(world, "move")[-1].data["how"] == "by force") == is_open
    assert world.groups[number]["at"] == ("Africa" if is_open else "Europe")
    assert world.displaced("Africa") == (2 if is_open else 0)


def test_a_yearly_offer_of_places_is_a_policy_and_no_limit():
    world, number = with_group()
    play_year(world, {"Europe": {"actions": [{"verb": "declare", "places_per_year": 0.5, "words": "Half a million."}]}})
    assert world.players["Europe"]["places_per_year"] == 0.5
    play_year(world, decision=request(number, to="Europe"))
    assert world.groups[number]["at"] == "Europe"


def test_hunger_counts_nobody_twice():
    world = new_world()
    world.rules["food"]["displaced"] = 60  # % of the people per 100 kcal
    for _ in range(3):
        play_year(world)
    assert world.displaced("Africa") == pytest.approx(world.players["Africa"]["population"], rel=0.03)
    assert world.displaced("Africa") <= world.players["Africa"]["population"]


# ---------------------------------------------------------------- nuclear attacks


def attack(world, losses, others=None, **order):
    """America attacks. `others` gives the sealed replies of the other players."""
    form = {"verb": "use force", "target": "Asia", "size": "nuclear", "weapons": 3, "kilotons": 300, "words": "Now."}
    pairs = dict.fromkeys(world.pairs, "Broken") | {"Asia–America": "War"}
    nuclear = {"losses": losses, "pairs": pairs, "reason": "The cities burn."}
    play_year(world, {"America": {"actions": [{**form, **order}]}, **(others or {})}, {"nuclear": nuclear})


def loss(player, dead=0, displaced=0, gdp=0, food=0, **land) -> dict:
    return {"player": player, "dead": dead, "displaced": displaced, "gdp": gdp, "food": food, "land": land}


def test_a_nuclear_attack_takes_its_losses_once():
    world, quiet = new_world(), new_world()
    for game in (world, quiet):
        game.rules["births"] |= {"hunger": 0, "income": 0}  # else the attack changes the births of the next year
    attack(world, [loss("Asia", dead=40, displaced=100, gdp=10, food=20)])
    play_year(quiet)
    asia, before = world.players["Asia"], quiet.players["Asia"]
    assert before["population"] - asia["population"] == pytest.approx(40)
    assert asia["gdp"] / before["gdp"] == pytest.approx(0.9)
    assert asia["food"] / before["food"] == pytest.approx(0.8)  # fewer people make less food, and eat less
    assert world.players["America"]["warheads"] == 10_897
    [war] = world.wars.values()
    assert (war["attacker"], war["target"], war["since"]) == ("America", "Asia", 1998)
    stop = [{"to": "Asia", "act": "withdraw", "words": "We stop."}]
    play_year(world, {"America": {"peace": stop}}), play_year(quiet)
    assert asia["gdp"] / before["gdp"] == pytest.approx(0.9)
    conflicts = dispatch.registers(world, "Europe")
    assert "Asia–America: War, in 1998" in conflicts
    assert "in Asia, since 1998, ended in 1999: America against Asia" in conflicts


def test_after_many_deaths_each_survivor_has_as_much_food_as_before():
    world, quiet = new_world(), new_world()
    world.rules["war"]["food"] = 0  # the war goes on
    attack(world, [loss("Asia", dead=3000)])
    play_year(quiet)
    for _ in range(3):
        assert world.players["Asia"]["food"] == pytest.approx(quiet.players["Asia"]["food"])
        play_year(world), play_year(quiet)


def test_lost_farmland_lowers_the_food_of_every_later_year():
    settings = new_world().setup["players"]
    settings["Asia"]["farmland"] = 20
    world, quiet = new_world(players=settings), new_world(players=settings)
    world.rules["war"]["food"] = 0  # the war goes on
    attack(world, [loss("Asia", farmland=2)])
    play_year(quiet)
    for _ in range(5):
        assert world.players["Asia"]["farmland"] == pytest.approx(18)
        assert world.players["Asia"]["food"] / quiet.players["Asia"]["food"] == pytest.approx(0.9)
        play_year(world), play_year(quiet)


def test_a_region_with_no_survivors_takes_no_more_turns():
    world = new_world()
    people = world.players["Asia"]["population"] * 1.0173
    attack(world, [loss("Asia", dead=people - 0.001)])  # fewer than 10,000 people are left
    asia = world.players["Asia"]
    assert world.alive == ["Europe", "Africa", "America"]
    assert (asia["population"], asia["gdp"], asia["co2"], asia["food"]) == (0, 0, 0, None)
    assert world.value("Asia", "GDP per person") is None
    assert asia["forest"] == 19
    play_year(world)
    assert world.players["Asia"]["population"] == 0


def test_an_empty_region_has_nothing_to_lose_in_a_later_attack():
    world = new_world()
    attack(world, [loss("Asia", dead=world.players["Asia"]["population"] * 1.0173)])
    with pytest.raises(InvalidReply, match="nobody lives in Asia"):
        attack(world, [loss("Europe", dead=1), loss("Asia", forest=5)], target="Europe")


def test_nobody_moves_to_a_region_that_became_empty_in_the_same_year():
    world, group = with_group()
    dead = world.players["Europe"]["population"] * 1.002
    attack(world, [loss("Europe", dead=dead)], {"Europe": {"people": [{"group": group, "places": 5}]}})
    assert "Europe" not in world.alive and world.players["Europe"]["food"] is None
    assert world.groups[group]["at"] == "Africa"


def test_a_region_is_empty_when_all_its_people_leave():
    world = new_world()
    people = world.players["Africa"]["population"] * 1.0266
    attack(world, [loss("Africa", dead=people - 2, displaced=2)])
    group = str(public(world, "displaced")[0].public)
    assert world.groups[group]["size"] == pytest.approx(2)
    world.setup["players"]["Africa"]["rates"]["population"] = 0
    play_year(world, {"Europe": {"people": [{"group": group, "places": 5}]}})
    assert "Africa" not in world.alive and world.groups[group]["at"] == "Europe"
    assert public(world, "empty region")[0].text == "Nobody is left in Africa. It takes no more turns."


def test_everybody_can_die():
    world = new_world()
    attack(world, [loss(p, dead=world.players[p]["population"]) for p in PLAYERS])
    assert world.alive == list(PLAYERS)
    attack(world, [loss(p, dead=residents(world, p)) for p in PLAYERS])
    assert world.alive == []


@pytest.mark.parametrize(
    "wrong,reason",
    [
        ([loss("Asia", dead=4000)], "the dead and the displaced are too many"),
        ([loss("Asia", dead=3000, displaced=1000)], "the dead and the displaced are too many"),
        ([loss("Asia", farmland=54)], "from farmland"),
        ([loss("Asia", other=1)], "none from other land"),
        ([loss("Asia"), loss("Asia")], "Asia appears more than once"),
    ],
)
def test_impossible_losses_are_mistakes(wrong, reason):
    with pytest.raises(InvalidReply, match=reason):
        attack(new_world(), wrong)


def test_nobody_can_use_more_weapons_than_it_has():
    with pytest.raises(InvalidReply, match="America has 10900 nuclear weapons"):
        attack(new_world(), [loss("Asia", dead=1)], weapons=10_901)


def test_an_offer_from_home_cannot_bypass_the_return_request():
    world, number = with_group()
    play_year(world, decision=request(number, to="Europe"))
    with pytest.raises(InvalidReply, match="needs a return"):
        play_year(world, {"Africa": {"people": [{"group": number, "places": 3}]}})


@pytest.mark.parametrize("obstruct", [None, "Europe", "Africa"])
def test_a_return_requires_both_a_prior_request_and_an_open_route(obstruct):
    world, number = with_group()
    play_year(world, decision=request(number, to="Europe"))
    orders = {}
    if obstruct:
        play_year(world, decision=request(number, "to return"))
        orders[obstruct] = {"people": [{"group": number, "returning": "obstruct"}]}
    reason = "border is closed" if obstruct else "in an earlier year"
    with pytest.raises(InvalidReply, match=reason):
        play_year(world, orders, request(number, "to return", to="Africa"))
