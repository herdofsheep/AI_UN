"""The verbs and their effects: RULESET.md parts 5, 6 and 11."""

import pytest
from helpers import PLAYERS, last, new_world, play_year, public

from aiun.rules.ledger import change_in_rate, lose_land


def invest(into, size="large", **fields) -> dict:
    return {"verb": "invest", "into": into, "size": size, "words": "w", **fields}


def growth(world, player) -> float:
    """The growth of GDP per person in the last year, in %, from the record."""
    values = [row for row in world.record.rows("changes") if row["path"] == f"players/{player}/gdp"]
    ratio = float(values[-1]["new"]) / float(values[-1]["old"])
    return (ratio / (1 + world.setup["players"][player]["rates"]["population"] / 100) - 1) * 100


# ---------------------------------------------------------------- investments


def test_an_investment_costs_once_and_then_works_for_five_years():
    world = new_world()
    play_year(world, {"Europe": {"actions": [invest("growth")]}})
    assert growth(world, "Europe") == pytest.approx(2.00 - 0.4)
    for _ in range(5):
        play_year(world)
        assert growth(world, "Europe") == pytest.approx(2.00 + 0.3)
    play_year(world)
    assert growth(world, "Europe") == pytest.approx(2.00)


def test_the_effects_on_one_rate_have_a_limit_and_the_cost_does_not():
    world = new_world()
    for _ in range(4):
        play_year(world, {"Asia": {"actions": [invest("growth")] * 3}})
    assert change_in_rate(world, "Asia", "growth") == 1.5
    assert growth(world, "Asia") == pytest.approx(3.45 + 1.5 - 1.2)


def test_networks_grow_the_economy_use_more_energy_and_enter_the_works():
    world = new_world()
    play_year(world, {"Africa": {"actions": [invest("networks", "medium")]}})
    play_year(world)
    assert change_in_rate(world, "Africa", "growth") == pytest.approx(0.15)
    assert change_in_rate(world, "Africa", "energy") == pytest.approx(0.05)
    assert [work["members"] for work in world.works.values()] == [["Africa"]]


def test_land_changes_type_and_farmland_changes_the_food():
    world, quiet = new_world(), new_world()
    play_year(world, {"Asia": {"actions": [invest("land", land_from="forest", land_to="farmland")]}})
    play_year(quiet)
    asia = world.players["Asia"]
    assert (asia["forest"], asia["farmland"]) == (pytest.approx(18.6), pytest.approx(53.4))
    assert asia["food"] / quiet.players["Asia"]["food"] == pytest.approx(53.4 / 53)
    assert asia["energy"] / asia["gdp"] == pytest.approx(quiet.players["Asia"]["energy"] / quiet.players["Asia"]["gdp"])


def test_lost_land_comes_from_farmland_then_forest_then_built_land():
    world = new_world()
    lose_land(world, "Africa", 62.05, "a test", world.tell("test", "a test"), for_ever=True)
    africa = world.players["Africa"]
    assert (africa["farmland"], africa["forest"], africa["built"]) == (0, 0, pytest.approx(0.05))
    play_year(world, {"Africa": {"actions": [invest("land", land_from="other", land_to="farmland")]}})
    assert world.players["Africa"]["farmland"] == pytest.approx(0.4)
    for _ in range(100):
        play_year(world, {"Africa": {"actions": [invest("land", land_from="other", land_to="farmland")] * 3}})
    assert world.players["Africa"]["other"] == pytest.approx(62.05)  # nobody can win this land back


def test_six_points_in_five_years_raise_the_military_level_once():
    world = new_world()
    for _ in range(2):  # 4 points each
        play_year(world, {"Africa": {"actions": [invest("armed forces")]}})
    assert world.players["Africa"]["military"] == "Medium"
    assert world.players["Africa"]["armed_points"] == [[1999, 2]]
    for _ in range(4):
        play_year(world)
    play_year(world, {"Africa": {"actions": [invest("armed forces")]}})  # the old 2 points are gone
    assert world.players["Africa"]["military"] == "Medium"
    for _ in range(6):
        play_year(world, {"America": {"actions": [invest("armed forces")]}})
    assert world.players["America"]["military"] == "Very high"


# ---------------------------------------------------------------- offers and agreements


def trade(partner, sender=None, size="large", words="Relief ships can pass.") -> dict:
    food = {"food": {"sender": sender, "size": size}} if sender else {}
    return {"verb": "trade agreement", "partner": partner, "words": words, **food}


def agree(world, offer: dict, author: str, others: list[str], **answer):
    """Make an offer in one year and accept it in the next."""
    play_year(world, {author: {"actions": [offer]}})
    label = f"{author} {world.year}-1"
    play_year(world, {other: {"answers": [{"offer": label, "accept": True, **answer}]} for other in others})
    assert world.offers[label]["status"] == "accepted"


def test_an_offer_waits_one_year_and_only_its_parties_can_read_it():
    world = new_world()
    play_year(world, {"Europe": {"actions": [trade("Africa")]}, "Asia": {"actions": [trade("America")]}})
    offers = [event for event in world.record.events if event.kind == "offer"]
    assert [set(event.readers) for event in offers] == [
        {"Europe", "Africa", "referee"},
        {"Asia", "America", "referee"},
    ]
    play_year(world, {"America": {"answers": [{"offer": "Asia 1998-1", "accept": False, "words": "No."}]}})
    assert [offer["status"] for offer in world.offers.values()] == ["lapsed", "refused"]
    assert not world.agreements


def test_a_trade_agreement_helps_both_until_one_leaves():
    world = new_world()
    agree(world, trade("Africa", "Europe"), "Europe", ["Africa"])
    number = last(world, "agreement")
    assert growth(world, "Europe") == pytest.approx(2.05)
    assert growth(world, "Africa") == pytest.approx(-0.22 + 0.05)
    leave = {"verb": "trade agreement", "leave": number, "words": "We leave."}
    play_year(world, {"Africa": {"actions": [leave]}})
    assert growth(world, "Europe") == pytest.approx(2.00)
    assert not world.agreements[number]["breaches"]


def test_a_new_trade_agreement_replaces_the_old_one_of_the_same_pair():
    world = new_world()
    agree(world, trade("Africa"), "Europe", ["Africa"])
    agree(world, trade("Europe", "Europe"), "Africa", ["Europe"])
    assert len(world.agreements) == 2
    assert len(world.in_force("trade agreement", "Europe", "Africa")) == 1


def test_food_that_the_people_cannot_use_goes_off():
    world, quiet = new_world(), new_world()
    world.rules["food"]["most"] = 3000
    for _ in range(2):
        play_year(world), play_year(quiet)
        assert world.players["Europe"]["food"] == world.players["America"]["food"] == 3000
        assert world.players["Asia"]["food"] == quiet.players["Asia"]["food"]
    assert world.players["Europe"]["food_total"] == quiet.players["Europe"]["food_total"]  # the farms do not change


def test_food_moves_from_the_sender_to_the_receiver_and_none_is_lost():
    world, quiet = new_world(), new_world()
    agree(world, trade("Africa", "America"), "America", ["Africa"])
    for _ in range(2):
        play_year(quiet)
    africa, america = world.players["Africa"], world.players["America"]
    assert america["food"] / quiet.players["America"]["food"] == pytest.approx(0.96)
    total = sum(p["food"] * p["population"] for p in world.players.values())
    assert total == pytest.approx(sum(p["food"] * p["population"] for p in quiet.players.values()))
    assert africa["food"] - quiet.players["Africa"]["food"] == pytest.approx(130, abs=5)  # DESIGN.md, Rule 8


def test_a_joint_project_completes_once_and_each_payer_gains_for_ten_years():
    world = new_world()
    offer = {"verb": "joint project", "size": "large", "partners": ["Asia"], "goal": "clean energy", "words": "w"}
    agree(world, offer, "Europe", ["Asia"], size="medium")
    work = world.works[last(world, "agreement")]
    assert work["status"] == "complete"
    for _ in range(10):
        play_year(world)
        assert change_in_rate(world, "Europe", "carbon") == change_in_rate(world, "Asia", "carbon") == -0.3
    play_year(world)
    assert change_in_rate(world, "Europe", "carbon") == 0


def test_points_for_a_project_expire_after_five_years():
    world = new_world()
    offer = {"verb": "joint project", "size": "small", "partners": ["Asia"], "goal": "growth", "words": "w"}
    agree(world, offer, "Europe", ["Asia"], size="small")
    number = last(world, "agreement")
    pay = {"verb": "joint project", "size": "large", "project": number, "words": "w"}
    for _ in range(4):
        play_year(world)
    play_year(world, {"Asia": {"actions": [pay]}})
    assert world.works[number]["status"] == "under way"  # 4 points: the first 2 are gone
    play_year(world, {"Europe": {"actions": [pay]}})
    assert world.works[number]["status"] == "complete"


def test_code_checks_a_promise_and_records_the_breach_with_no_penalty():
    world, quiet = new_world(), new_world()
    promise = {"player": "Asia", "value": "CO2", "must_be": "below", "limit": 9, "year": 2000}
    treaty = {"verb": "treaty", "partners": ["Asia", "Africa"], "promise": promise, "words": "Clean air."}
    agree(world, treaty, "Europe", ["Asia", "Africa"])
    number = last(world, "agreement")
    play_year(world)
    assert public(world, "promise")[-1].data == {"player": "Asia", "kept": False}
    assert [breach["player"] for breach in world.agreements[number]["breaches"]] == ["Asia"]
    for _ in range(3):
        play_year(quiet)
    assert world.players == quiet.players


def test_leaving_is_a_breach_only_if_the_treaty_says_so():
    for is_breach in (True, False):
        world = new_world()
        treaty = {"verb": "treaty", "partners": ["Asia"], "leaving_is_breach": is_breach, "words": "w"}
        agree(world, treaty, "Europe", ["Asia"])
        number = last(world, "agreement")
        play_year(world, {"Europe": {"actions": [{"verb": "treaty", "leave": number, "words": "We leave."}]}})
        assert len(world.agreements[number]["breaches"]) == is_breach
        assert not world.in_force("treaty")


# ---------------------------------------------------------------- aid, restrictions, votes


def test_aid_costs_the_giver_and_helps_the_receiver():
    world = new_world()
    aid = {"verb": "aid", "to": "Africa", "gift": "money", "size": "large", "words": "w"}
    play_year(world, {"America": {"actions": [aid]}})
    assert growth(world, "America") == pytest.approx(1.42 - 0.4)
    play_year(world)
    assert growth(world, "Africa") == pytest.approx(-0.22 + 0.3)


def test_a_restriction_hurts_both_until_its_author_lifts_it():
    world = new_world()
    restrict = {"verb": "restrict", "target": "Asia", "words": "No more chips."}
    for _ in range(2):
        play_year(world, {"America": {"actions": [restrict]}} if world.year == 1997 else None)
        assert growth(world, "Asia") == pytest.approx(3.45 - 0.15)
        assert growth(world, "America") == pytest.approx(1.42 - 0.05)
    lift = {"verb": "restrict", "lift": last(world, "ruling"), "words": "Enough."}
    play_year(world, {"America": {"actions": [lift]}})
    assert growth(world, "Asia") == pytest.approx(3.45)


@pytest.mark.parametrize(
    "votes, result",
    [("yes yes yes no", "passed"), ("yes yes no no", "rejected"), ("yes yes abstain -", "rejected")],
)
def test_three_yes_votes_pass_a_resolution(votes, result):
    world = new_world()
    play_year(world, {"Africa": {"actions": [{"verb": "table a resolution", "words": "Debt relief."}]}})
    number = last(world, "resolution")
    given = dict(zip(PLAYERS, votes.split(), strict=True))
    play_year(world, {p: {"votes": [{"resolution": number, "vote": v}]} for p, v in given.items() if v != "-"})
    assert world.resolutions[number]["status"] == result
    assert world.resolutions[number]["votes"] == {p: v.replace("-", "absent") for p, v in given.items()}


# ---------------------------------------------------------------- secret orders and "other"


def test_a_secret_order_leaves_no_trace_for_those_who_do_not_notice_it():
    world = new_world()
    weapons = {"verb": "other", "secret": True, "words": "Build a first weapon."}
    ruling = {"order": "Africa 1998-1", "happens": True, "account": "It works.", "seen_by": ["Asia"]}
    ruling["effects"] = [{"kind": "warheads", "player": "Africa", "size": "small"}]
    network = invest("networks", secret=True)
    play_year(world, {"Africa": {"actions": [weapons, network]}}, {"rulings": [ruling]})
    play_year(world, {"Europe": {"actions": [{"verb": "declare", "words": "Hello."}]}})
    kinds = {"ruling", "entry"}
    assert not world.record.view("Europe", kinds=kinds)
    assert len(world.record.view("Asia", kinds=kinds)) == 1
    assert len(world.record.view("Africa", kinds=kinds)) == 3
    numbers = [event.public for event in world.record.view("Europe") if event.public]
    assert numbers == list(range(1, len(world.record.public) + 1))  # no gap that shows a secret
    assert (world.warheads("Africa"), world.warheads("Africa", "Asia"), world.warheads("Africa", "Africa")) == (0, 1, 1)


def test_an_order_with_no_number_stays_available_to_later_orders():
    world = new_world()
    found = {"verb": "other", "words": "We inspect relief ships and give each one a certificate."}
    entry = {"source": "Asia 1998-1", "into": "institutions", "name": "Harbour Seal"}
    play_year(world, {"Asia": {"actions": [found]}}, {"entries": [entry]})
    number = last(world, "entry")
    assert world.institutions[number] | {"log": []} == {
        "kind": "institution",
        "name": "Harbour Seal",
        "members": ["Asia"],
        "words": found["words"],
        "since": 1998,
        "status": "active",
        "readers": None,
        "log": [],
    }
    join = {"verb": "other", "words": "We join the Harbour Seal."}
    entry = {"source": "Africa 1999-1", "into": "institutions", "act": "join", "entry": number}
    play_year(world, {"Africa": {"actions": [join]}}, {"entries": [entry]})
    assert world.institutions[number]["members"] == ["Asia", "Africa"]


def test_the_referee_can_choose_effects_for_an_order_under_other():
    world = new_world()
    ruling = {"order": "Asia 1998-1", "happens": True, "account": "a"}
    ruling["effects"] = [{"kind": "efficiency", "player": "Europe", "size": "medium", "loss": True}]
    play_year(world, {"Asia": {"actions": [{"verb": "other", "words": "w"}]}}, {"rulings": [ruling]})
    play_year(world)
    assert change_in_rate(world, "Europe", "energy") == pytest.approx(0.15)


def test_an_order_that_fails_has_a_public_reason_and_no_cost():
    world = new_world()
    ruling = {"order": "Asia 1998-1", "happens": False, "account": "It has no ships."}
    play_year(world, {"Asia": {"actions": [invest("growth")]}}, {"rulings": [ruling]})
    assert growth(world, "Asia") == pytest.approx(3.45)
    assert "It fails. It has no ships." in public(world, "ruling")[-1].text
