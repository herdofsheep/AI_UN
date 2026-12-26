"""The verbs and their effects: RULES.md, Rules 2 to 5 and 8."""

import pytest
from helpers import PLAYERS, InvalidReply, agree, growth, invest, last, new_world, play_year, public, trade

from aiun import dispatch
from aiun.rules.ledger import change_in_rate, lose_land

# ---------------------------------------------------------------- investments


def test_a_policy_costs_each_year_and_adds_up_until_it_ends():
    world = new_world()
    play_year(world, {"Europe": {"actions": [invest("growth")]}})
    assert growth(world, "Europe") == pytest.approx(2.00 - 0.4)
    for years in range(1, 8):  # no new order. One year works for five years, and the limit is 1.5
        play_year(world)
        assert growth(world, "Europe") == pytest.approx(2.00 - 0.4 + 0.3 * min(years, 5))
    play_year(world, {"Europe": {"actions": [invest("growth", "none")]}})
    assert growth(world, "Europe") == pytest.approx(2.00 + 1.5)
    for _ in range(5):
        play_year(world)
    assert growth(world, "Europe") == pytest.approx(2.00)
    assert not world.policies_of("Europe") and "ends its policy" in public(world, "policy ended")[0].text


def test_a_new_order_about_the_same_subject_changes_the_size():
    world = new_world()
    play_year(world, {"Asia": {"actions": [invest("growth"), invest("armed forces")]}})
    play_year(world, {"Asia": {"actions": [invest("growth", "small"), invest("disarmament", "medium")]}})
    sizes = {key: (item["form"]["into"], item["size"], item["since"]) for key, item in world.policies.items()}
    assert sizes == {"Asia: growth": ("growth", "small", 1998), "Asia: armed forces": ("disarmament", "medium", 1998)}


def test_all_policies_together_have_a_budget():
    world, three = new_world(), [invest(into) for into in ("growth", "efficiency", "clean energy")]
    play_year(world, {"Asia": {"actions": three}})
    with pytest.raises(InvalidReply, match="as large as 3 large ones"):
        play_year(world, {"Asia": {"actions": [invest("reach", "small")]}})
    play_year(world, {"Asia": {"actions": [invest("growth", "medium"), invest("reach", "small")]}})
    gift = {"verb": "aid", "to": "Africa", "gift": "money", "size": "medium", "once": True, "words": "w"}
    with pytest.raises(InvalidReply, match="cannot pay"):
        play_year(world, {"Asia": {"actions": [gift]}})


def test_only_an_existing_policy_can_end_and_one_order_is_enough_for_a_subject():
    twice = [invest("growth", "small")] * 2
    for actions, reason in (([invest("growth", "none")], "no policy"), (twice, "more than once")):
        with pytest.raises(InvalidReply, match=reason):
            play_year(new_world(), {"Asia": {"actions": actions}})


def test_the_referee_can_stop_a_policy_after_a_new_event():
    world = new_world()
    play_year(world, {"Asia": {"actions": [invest("growth")]}})
    stopped = {"policy": "Asia: growth", "account": "The banks are closed.", "cites": [last(world, "ruling")]}
    play_year(world, decision={"stopped": [stopped]})
    assert not world.policies_of("Asia") and "The banks are closed." in public(world, "policy ended")[0].text


def test_the_effects_on_one_rate_have_a_limit_and_the_cost_does_not():
    world = new_world()
    play_year(world, {"Asia": {"actions": [invest("growth"), invest("networks")]}})
    for _ in range(4):
        play_year(world)
    assert change_in_rate(world, "Asia", "growth") == 1.5
    assert growth(world, "Asia") == pytest.approx(3.45 + 1.5 - 0.8)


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
    for _ in range(200):
        play_year(world)
    assert world.players["Africa"]["other"] == pytest.approx(62.05)  # nobody can win this land back


def test_force_follows_the_economy_and_the_policy():
    armed, calm, cut = new_world(), new_world(), new_world()
    play_year(armed, {"Africa": {"actions": [invest("armed forces")]}})
    play_year(cut, {"Africa": {"actions": [invest("disarmament")]}})
    play_year(calm)
    assert growth(armed, "Africa") == pytest.approx(-0.22 - 0.25 * 0.5 * 100 * 13 / 1130)
    assert growth(cut, "Africa") == pytest.approx(-0.22 + 0.25 * 0.5 * 100 * 13 / 1130)
    for _ in range(14):
        play_year(armed), play_year(calm), play_year(cut)
    gdp = calm.players["Africa"]["gdp"] / 1.13
    assert calm.players["Africa"]["force"] == pytest.approx(13 * gdp, rel=0.1)  # it follows with some delay
    assert armed.players["Africa"]["force"] / calm.players["Africa"]["force"] > 1.35
    assert cut.players["Africa"]["force"] / calm.players["Africa"]["force"] < 0.6


def test_reach_grows_with_a_policy_and_falls_without_one():
    world = new_world()
    play_year(world, {"Asia": {"actions": [invest("reach")]}})
    for _ in range(19):
        play_year(world)
    assert world.players["Asia"]["reach"] == pytest.approx(0.80)
    assert world.players["Europe"]["reach"] == pytest.approx(0.20)  # half of 1997


# ---------------------------------------------------------------- offers and agreements


def test_an_offer_waits_one_year_and_only_its_parties_can_read_it():
    world = new_world()
    play_year(world, {"Europe": {"actions": [trade("Africa")]}, "Asia": {"actions": [trade("America")]}})
    offers = [event for event in world.record.events if event.kind == "offer"]
    assert [set(event.readers) for event in offers] == [
        {"Europe", "Africa", "referee"},
        {"Asia", "America", "referee"},
    ]
    play_year(world, {"America": {"answers": [{"offer": "Offer Asia 1998-1", "accept": False, "words": "No."}]}})
    assert [offer["status"] for offer in world.offers.values()] == ["lapsed", "refused"]
    assert not world.agreements


def test_a_player_reads_its_own_offers_apart_from_the_offers_that_it_can_answer():
    world = new_world()
    play_year(world, {"Europe": {"actions": [trade("Africa")]}})
    world.year += 1
    own, others = "## Your offers that wait for the others\n\n- Offer Europe 1998-1", "## Waiting for your answer\n\n- "
    europe, africa = (dispatch.dispatch(world, me) for me in ("Europe", "Africa"))
    assert own in europe and others not in europe
    assert own not in africa and f"{others}Offer Europe 1998-1" in africa


def test_a_trade_agreement_helps_both_until_one_leaves():
    world = new_world()
    agree(world, trade("Africa", "Europe"), "Europe", ["Africa"])
    number = last(world, "agreement")
    world_gdp = 13.98 + 10.95 + 1.13 + 16.32
    assert growth(world, "Europe") == pytest.approx(2.00 + 0.13 * 1.13 / world_gdp, abs=0.001)
    assert growth(world, "Africa") == pytest.approx(-0.22 + 0.13 * 13.98 / world_gdp, abs=0.001)  # a larger partner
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
    assert total == pytest.approx(sum(p["food"] * p["population"] for p in quiet.players.values()), rel=1e-5)
    assert africa["food"] - quiet.players["Africa"]["food"] == pytest.approx(130, abs=5)  # RULES.md, Rule 8


def test_a_joint_project_completes_once_and_each_payer_gains_for_ten_years():
    world = new_world()
    offer = {"verb": "joint project", "size": "large", "partners": ["Asia"], "goal": "clean energy", "words": "w"}
    agree(world, offer, "Europe", ["Asia"], size="medium")
    work = world.works[last(world, "agreement")]
    assert work["status"] == "complete"
    for _ in range(10):
        play_year(world)
        assert change_in_rate(world, "Europe", "carbon") == pytest.approx(-0.3)
        assert change_in_rate(world, "Asia", "carbon") == pytest.approx(-0.15)  # it paid half as much of its GDP
    play_year(world)
    assert change_in_rate(world, "Europe", "carbon") == 0


def test_old_payments_for_a_project_expire_after_five_years():
    world = new_world()
    offer = {"verb": "joint project", "size": "small", "partners": ["Asia"], "goal": "growth", "words": "w"}
    agree(world, offer, "Europe", ["Asia"], size="small")
    number = last(world, "agreement")
    pay = {"verb": "joint project", "size": "large", "project": number, "words": "w"}
    stop = {p: {"actions": [{**pay, "size": "none"}]} for p in ("Europe", "Asia")}
    play_year(world, stop)
    for _ in range(3):
        play_year(world)
    play_year(world, {"Asia": {"actions": [pay]}})
    assert world.works[number]["status"] == "under way"  # the first payments are gone
    play_year(world, {"Europe": {"actions": [pay]}})
    assert world.works[number]["status"] == "complete"
    assert not world.policies_of("Europe") and not world.policies_of("Asia")  # the payments end


def test_a_joint_project_of_this_year_can_end_an_older_one():
    offer = {"verb": "joint project", "size": "small", "partners": ["Asia"], "goal": "growth", "words": "w"}
    first, second = new_world(), new_world()  # the first world shows the number of the new project
    for world in (first, second):
        yes = [{"answers": [{"offer": f"Europe {year}-1", "accept": True, "size": "small"}]} for year in (1998, 1999)]
        play_year(world, {"Europe": {"actions": [offer]}})
        play_year(world, {"Europe": {"actions": [offer | {"words": "Both in one."}]}, "Asia": yes[0]})
        old = last(world, "agreement")
        entry = {"source": last(first, "agreement"), "into": "works", "act": "end", "entry": old}
        play_year(world, {"Asia": yes[1]}, {"entries": [entry] if world is second else []})
    assert second.works[old]["status"] == f"ended in {second.year}"
    assert second.works[last(second, "agreement")]["status"] == "under way"
    assert second.works[old]["log"][-1][2] == ["Europe", "Asia"]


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
    aid = {"verb": "aid", "to": "Africa", "gift": "money", "size": "large", "words": "w"}
    for once in (True, False):
        world = new_world()
        play_year(world, {"America": {"actions": [{**aid, "once": once}]}})
        assert growth(world, "America") == pytest.approx(1.42 - 0.4)
        play_year(world)
        assert growth(world, "Africa") == pytest.approx(-0.22 + 0.4 / 5 * 16.32 / 1.13)
        assert growth(world, "America") == pytest.approx(1.42 - (0 if once else 0.4))  # one gift, or a policy


def test_a_dollar_costs_the_same_growth_in_a_policy_a_gift_and_a_debt():
    def lost(order) -> float:
        world, quiet = new_world(), new_world()
        play_year(world, {"Africa": {"actions": [order]}}), play_year(quiet)
        return growth(quiet, "Africa") - growth(world, "Africa")

    gift = {"verb": "aid", "to": "Europe", "gift": "money", "size": "medium", "once": True, "words": "w"}
    loan = {
        "verb": "debt",
        "act": "lend",
        "partner": "Europe",
        "billion": 0.008 * 1130,
        "words": "w",
    }  # 0.8% of its GDP
    assert lost(gift) == lost(invest("growth", "medium")) == pytest.approx(0.8 * 0.25)
    world, quiet = new_world(), new_world()
    agree(world, loan, "Africa", ["Europe"])
    play_year(quiet), play_year(quiet)
    assert growth(quiet, "Africa") - growth(world, "Africa") == pytest.approx(0.8 * 0.25, abs=0.005)


@pytest.mark.parametrize("giver, receiver", [("America", "Africa"), ("Africa", "America")])
def test_a_dollar_that_one_player_gives_is_a_dollar_that_the_other_one_gets(giver, receiver):
    world, quiet = new_world(), new_world()
    gift = {"verb": "aid", "to": receiver, "gift": "money", "size": "small", "once": True, "words": "w"}
    for year in range(6):
        play_year(world, {giver: {"actions": [gift]}} if year == 0 else {})
        play_year(quiet)
    lost, won = (abs(world.players[p]["gdp"] - quiet.players[p]["gdp"]) for p in (giver, receiver))
    assert won == pytest.approx(lost, rel=0.03)  # the two economies then grow at their own rates


def test_a_restriction_hurts_both_until_its_author_lifts_it():
    world = new_world()
    restrict = {"verb": "restrict", "target": "Asia", "words": "No more chips."}
    for _ in range(2):
        play_year(world, {"America": {"actions": [restrict]}} if world.year == 1997 else None)
        assert growth(world, "Asia") == pytest.approx(3.45 - 0.5, abs=0.01)
        assert growth(world, "America") == pytest.approx(1.42 - 0.26 * 10.95 / 42.38, abs=0.01)
    lift = {"verb": "restrict", "lift": last(world, "ruling"), "words": "Enough."}
    play_year(world, {"America": {"actions": [lift]}})
    assert growth(world, "Asia") == pytest.approx(3.45)


def test_a_restriction_from_a_small_economy_hurts_a_large_one_only_a_little():
    world = new_world()
    play_year(world, {"Africa": {"actions": [{"verb": "restrict", "target": "America", "words": "No oil."}]}})
    assert 0.02 < 1.42 - growth(world, "America") < 0.05 < -0.22 - growth(world, "Africa")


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


def test_a_project_rewards_every_payer_by_its_money_even_if_the_first_two_pay_enough():
    world = new_world()
    offer = {"verb": "joint project", "size": "large", "partners": ["Asia", "Africa"], "goal": "growth", "words": "w"}
    agree(world, offer, "Europe", ["Asia", "Africa"], size="medium")
    assert len(public(world, "work")) == 1
    assert growth(world, "Africa") == pytest.approx(-0.22 - 0.2)
    play_year(world)
    assert [change_in_rate(world, p, "growth") for p in PLAYERS] == pytest.approx([0.3, 0.15, 0.15, 0])


def test_each_secret_stock_increase_has_its_own_readers():
    world = new_world()
    order = {"verb": "other", "secret": True, "words": "Build."}
    for size, reader in [("small", "Europe"), ("medium", "Asia")]:
        effect = {"kind": "warheads", "player": "Africa", "size": size}
        ruling = {
            "order": f"Africa {world.year + 1}-1",
            "happens": True,
            "account": "Done.",
            "effects": [effect],
            "seen_by": [reader],
        }
        play_year(world, {"Africa": {"actions": [order]}}, {"rulings": [ruling]})
    assert [world.warheads("Africa", p) for p in PLAYERS] == [1, 5, 6, 0]
    attack = {"verb": "use force", "size": "nuclear", "target": "Asia", "weapons": 1, "kilotons": 1, "words": "Go."}
    nuclear = {"losses": [], "pairs": dict.fromkeys(world.pairs, "Crisis"), "reason": "Test."}
    play_year(world, {"Africa": {"actions": [attack]}}, {"nuclear": nuclear})
    assert [world.warheads("Africa", p) for p in PLAYERS] == [5, 5, 5, 5]


def scrap(world, count, player="Europe", secret=False, **fields):
    """An order to take apart nuclear weapons, as the referee answers it."""
    order = {"verb": "other", "secret": secret, "words": f"Take apart {count} of our weapons."}
    effect = {"kind": "warheads", "player": "Europe", "scrapped": count, **fields}
    ruling = {"order": f"{player} {world.year + 1}-1", "happens": True, "account": "Done.", "effects": [effect]}
    play_year(world, {player: {"actions": [order]}}, {"rulings": [ruling]})


def test_a_player_takes_apart_its_nuclear_weapons():
    """In 2022 of the first Sonnet run, Europe and America took apart 905 weapons and the table did not change."""
    world = new_world()
    scrap(world, 540)
    assert world.warheads("Europe") == 15_560
    play_year(world)
    assert world.warheads("Europe") == 15_560  # one order, one time
    scrap(world, 500, years=3)
    assert "Europe takes apart 500 nuclear weapons a year, until 2002." in dispatch.registers(world, "Asia")
    play_year(world)
    assert world.warheads("Europe") == 14_560
    scrap(world, 0)  # a new order takes the place of the old one
    play_year(world)
    assert world.warheads("Europe") == 14_560 and "takes apart" not in dispatch.registers(world, "Asia")


def test_a_secret_order_hides_the_new_number_of_weapons():
    world = new_world()
    scrap(world, 100, secret=True)
    assert (world.warheads("Europe", "Asia"), world.warheads("Europe", "Europe")) == (16_100, 16_000)


@pytest.mark.parametrize(
    "count,player,reason", [(16_101, "Europe", "has 16,100 nuclear weapons"), (5, "Asia", "only the owner")]
)
def test_nobody_takes_apart_weapons_that_it_does_not_have(count, player, reason):
    with pytest.raises(InvalidReply, match=reason):
        scrap(new_world(), count, player)


def test_one_party_cannot_replace_a_treaty_by_excluding_another():
    world = new_world()
    treaty = {"verb": "treaty", "partners": ["Asia", "Africa"], "words": "All three."}
    agree(world, treaty, "Europe", ["Asia", "Africa"])
    change = {**treaty, "partners": ["Asia"], "replaces": last(world, "agreement")}
    with pytest.raises(InvalidReply, match="all parties"):
        play_year(world, {"Europe": {"actions": [change]}})


@pytest.mark.parametrize("first_secret", [True, False])
def test_a_register_change_cannot_disclose_a_secret(first_secret):
    world = new_world()
    order = {"verb": "other", "words": "Open a port.", "secret": first_secret}
    entry = {"into": "institutions", "name": "Office", "source": "Asia 1998-1"}
    play_year(world, {"Asia": {"actions": [order]}}, {"entries": [entry]})
    change = {**entry, "act": "change", "entry": next(iter(world.institutions)), "source": "Asia 1999-1"}
    order = {**order, "secret": not first_secret}
    with pytest.raises(InvalidReply, match="same readers"):
        play_year(world, {"Asia": {"actions": [order]}}, {"entries": [change]})


def test_food_effects_and_trade_cannot_send_more_than_the_sender_has():
    world = new_world()
    partners = world.others("Europe")
    play_year(world, {"Europe": {"actions": [trade(p, "Europe") for p in partners]}})
    play_year(
        world, {p: {"answers": [{"offer": f"Europe 1998-{n}", "accept": True}]} for n, p in enumerate(partners, 1)}
    )
    orders = {p: {"actions": [{"verb": "other", "words": "Move food."}] * 3} for p in PLAYERS}
    effect = {"kind": "food", "player": "Africa", "giver": "Europe", "size": "large"}
    rulings = [
        {"order": f"{p} 2000-{i}", "happens": True, "account": "Moved.", "effects": [effect, effect]}
        for p in PLAYERS
        for i in range(1, 4)
    ]
    with pytest.raises(InvalidReply, match="Europe cannot send 108%"):
        play_year(world, orders, {"rulings": rulings})
