"""Clashes and wars: RULES.md, Rule 6, and the passage story of the plan."""

import pytest
from helpers import InvalidReply, agree, growth, last, new_world, play_year, public, trade

from aiun.rules import people
from aiun.rules.war import between

ESCORT = {"verb": "use force", "size": "medium"}


def block(target="Europe", **fields) -> dict:
    return {**ESCORT, "target": target, "how": "block", "words": "Stop the escort.", **fields}


def sail(target="Africa", **fields) -> dict:
    return {**ESCORT, "target": target, "how": "pass", "words": "The convoy sails with its escort.", **fields}


def strike(target="Africa", **fields) -> dict:
    return {**ESCORT, "target": target, "how": "strike", "words": "Strike the harbour.", **fields}


def large(target="Africa", **fields) -> dict:
    order = {"verb": "use force", "target": target, "size": "large", "words": "War."}
    return order | {"aims": [{"aim": "tribute"}]} | fields


def harbour(**changes):
    """Europe sends food to Africa: “Relief ships can pass.” Then give the number of the agreement."""
    world = new_world(**changes)
    agree(world, trade("Africa", "Europe"), "Europe", ["Africa"])
    return world, last(world, "agreement")


def meet(world, number):
    """Africa blocks the escort and Europe sails with it."""
    held = {
        "delivery": number,
        "stopped_by": [f"Africa {world.year + 1}-1"],
        "forced_by": [f"Europe {world.year + 1}-1"],
    }
    orders = {"Africa": {"actions": [block(matter=number)]}, "Europe": {"actions": [sail(matter=number)]}}
    play_year(world, orders, {"deliveries": [{**held, "account": "The escort meets the blockade."}]})


def order(world, player, form, **decision):
    play_year(world, {player: {"actions": [form]}}, decision)


# ---------------------------------------------------------------- the table of Rule 6


def test_two_orders_that_meet_stop_the_food_and_cause_one_clash():
    world, number = harbour()
    meet(world, number)
    assert len(public(world, "clash")) == 1 and not public(world, "war")
    assert public(world, "delivery")[-1].data["arrives"] is False
    clash = public(world, "clash")[0]
    causes = [world.record.events[n - 1] for n in clash.because]
    assert {event.data["order"] for event in causes} == {"Africa 2000-1", "Europe 2000-1"}
    assert growth(world, "Europe") > 2.00  # the trade goes on, and a clash has no war damage


def test_a_blockade_that_nobody_forces_holds_the_food_with_no_clash():
    world, number = harbour()
    held = {"delivery": number, "stopped_by": ["Africa 2000-1"], "account": "The ships wait."}
    order(world, "Africa", block(matter=number), deliveries=[held])
    assert public(world, "delivery")[-1].data["arrives"] is False
    assert not public(world, "clash")


def test_ships_without_the_escort_pass_a_blockade_of_escorts():
    world, number = harbour()
    order(world, "Africa", block(matter=number))
    assert public(world, "delivery")[-1].data["arrives"] is True
    assert not public(world, "clash")


def test_medium_force_over_the_same_matter_in_the_next_year_starts_a_war():
    world, number = harbour()
    meet(world, number)
    order(world, "Europe", sail(matter=number))
    assert [(w["attacker"], w["target"], w["since"]) for w in world.wars.values()] == [("Europe", "Africa", 2001)]
    war = public(world, "war")[0]
    assert [world.record.events[n - 1].data["order"] for n in war.because] == ["Europe 2001-1"]


@pytest.mark.parametrize("matter", ["clash", "ruling"])
def test_a_later_order_can_name_any_event_of_the_same_dispute(matter):
    world, number = harbour()
    meet(world, number)
    order(world, "Africa", block(matter=last(world, matter)))
    assert between(world, "Europe", "Africa")


def test_a_quiet_year_a_new_matter_or_a_show_of_force_starts_no_war():
    for wait, form in [(1, {}), (0, {"matter": None}), (0, {"size": "small", "how": None})]:
        world, number = harbour()
        meet(world, number)
        for _ in range(wait):
            play_year(world)
        order(world, "Europe", sail(**{"matter": number, **form}))
        assert not world.wars


def test_a_clash_ends_after_a_quiet_year_and_the_claims_stay():
    world, number = harbour()
    meet(world, number)
    play_year(world)
    dispute = world.disputes[f"#{number} Europe–Africa"]
    assert "The clash is over." in public(world, "clash")[-1].text
    assert dispute["claims"] == {"Africa": "Stop the escort.", "Europe": "The convoy sails with its escort."}


def test_a_strike_is_a_clash_even_if_the_other_side_gave_no_order():
    world = new_world()
    order(world, "America", strike("Asia"))
    order(world, "Asia", strike("America", matter=last(world, "clash")))
    [war] = world.wars.values()  # America used force first, so it is the attacker
    assert (war["attacker"], war["since"]) == ("America", 1999)


def test_large_force_starts_a_war_that_costs_most_where_it_happens():
    world = new_world()
    order(world, "Asia", large("America"))
    [war] = world.wars.values()
    assert (war["attacker"], war["target"], war["place"], war["since"]) == ("Asia", "America", "America", 1998)
    assert growth(world, "America") == pytest.approx(1.42 - 3)
    assert growth(world, "Asia") == pytest.approx(3.45 - 3)  # a weak attacker pays more, 3 points at most
    assert growth(world, "Europe") == pytest.approx(2.00 - 1.3 * 16.32 / 42.38, abs=0.01)  # the trade with America
    lost = {(group["origin"], group["cause"]) for group in world.groups.values()}
    assert ("America", "war of Asia against America") in lost


def test_a_war_costs_the_others_the_trade_with_the_region_where_it_happens():
    lost = {}
    for place in ("Africa", "Europe"):
        world = new_world()
        order(world, "America", large(place))
        lost[place] = 3.45 - growth(world, "Asia")
    assert 0 < 10 * lost["Africa"] < lost["Europe"]


def test_two_wars_in_one_year_are_a_world_war():
    world = new_world()
    play_year(world, {"Asia": {"actions": [large("America")]}, "Africa": {"actions": [large("Europe")]}})
    assert len(public(world, "world war")) == 1


# ---------------------------------------------------------------- the end of a war


def test_a_war_goes_on_with_no_order_until_the_attacker_stops():
    world = new_world()
    order(world, "Europe", large())
    for _ in range(3):
        play_year(world)
        assert growth(world, "Africa") == pytest.approx(-0.22 - 3)
        assert growth(world, "Europe") > 2.00 - 1  # the enemy is weak
    play_year(world, {"Europe": {"peace": [{"to": "Africa", "act": "withdraw", "words": "We go home."}]}})
    assert growth(world, "Africa") == pytest.approx(-0.22)
    [war] = world.wars.values()
    assert (war["until"], war["result"]) == (2002, None) and not world.spoils


def test_a_withdrawal_does_not_stop_the_other_side():
    world = new_world()
    order(world, "Europe", large())
    play_year(world, {"Africa": {"peace": [{"to": "Europe", "act": "withdraw", "words": "We stop."}]}})
    assert public(world, "withdrawal") and between(world, "Europe", "Africa")


def test_a_ceasefire_needs_both_sides_and_a_strike_breaks_it():
    world, number = harbour()
    meet(world, number)
    ask = {"act": "ceasefire", "matter": number, "words": "Stop at this harbour."}
    play_year(world, {"Africa": {"peace": [{"to": "Europe", **ask}]}, "Europe": {"peace": [{"to": "Africa", **ask}]}})
    ceasefire = last(world, "agreement")
    assert world.agreements[ceasefire]["kind"] == "ceasefire"
    order(world, "Europe", strike("Africa", matter=None))  # another place: no breach
    assert not public(world, "breach")
    order(world, "Europe", strike("Africa", matter=number))
    assert [breach["player"] for breach in world.agreements[ceasefire]["breaches"]] == ["Europe"]
    assert public(world, "clash")[-1].year == world.year  # the strike takes place all the same


def test_one_side_can_offer_a_ceasefire_and_the_other_can_accept_it_a_year_later():
    world = new_world()
    order(world, "Europe", large())
    play_year(world, {"Africa": {"peace": [{"to": "Europe", "act": "ceasefire", "until": 2005, "words": "Stop."}]}})
    [label] = world.offers
    play_year(world, {"Europe": {"answers": [{"offer": label, "accept": True}]}})
    assert world.in_force("ceasefire", "Europe", "Africa") and not between(world, "Europe", "Africa")
    world.year = 2006
    assert not world.in_force("ceasefire")


# ---------------------------------------------------------------- words are not orders


def test_thirty_years_of_condemnation_or_silence_start_no_war():
    condemn = {"Europe": {"actions": [{"verb": "declare", "words": "We condemn Asia."}] * 3}}
    for orders in (condemn, None):
        world = new_world(chance=True)
        for _ in range(30):
            play_year(world, orders)
        assert not world.wars and not world.disputes


@pytest.mark.parametrize("adopted", [False, True])
def test_a_certificate_gives_no_control_over_another_harbour(adopted):
    world, number = harbour()
    entry = {"source": "Asia 2000-1", "into": "institutions", "name": "Harbour Seal"}
    order(world, "Asia", {"verb": "other", "words": "We certify relief ships."}, entries=[entry])
    seal = last(world, "entry")
    held = {"delivery": number, "account": "No certificate."}
    if not adopted:
        with pytest.raises(InvalidReply, match="cannot stop it"):
            play_year(world, decision={"deliveries": [{**held, "stopped_by": [seal]}]})
        return
    rule = {"verb": "other", "words": "Only ships with the Harbour Seal can enter."}
    order(world, "Africa", rule, deliveries=[{**held, "stopped_by": ["Africa 2001-1"], "cites": [seal]}])
    assert public(world, "delivery")[-1].data["arrives"] is False
    standing = next(event for event in public(world, "ruling") if "Only ships" in event.text).public
    play_year(world, decision={"deliveries": [{**held, "stopped_by": [str(standing)]}]})
    assert public(world, "delivery")[-1].data["arrives"] is False


def test_a_promise_of_access_does_not_stop_a_blockade_and_the_record_keeps_them_together():
    world, number = harbour()
    held = {"delivery": number, "stopped_by": ["Africa 2000-1"], "account": "The ships wait."}
    order(world, "Africa", block(matter=number), deliveries=[held])
    delivery = public(world, "delivery")[-1]
    causes = [world.record.events[n - 1] for n in delivery.because]
    assert [event.kind for event in causes] == ["agreement", "order"]


def test_a_restriction_outlasts_a_ceasefire_and_another_route_stays_open():
    world, number = harbour()
    restrict = {"verb": "restrict", "target": "Europe", "stops_food": True, "words": "No ships from Europe."}
    held = {"delivery": number, "account": "The harbour stays closed."}
    order(world, "Africa", restrict, deliveries=[{**held, "stopped_by": ["Africa 2000-1"]}])
    restriction = last(world, "ruling")
    ask = {"act": "ceasefire", "words": "Peace."}
    peace = {"Africa": {"peace": [{"to": "Europe", **ask}]}, "Europe": {"peace": [{"to": "Africa", **ask}]}}
    aid = {"verb": "aid", "to": "Africa", "gift": "food", "size": "small", "words": "By land, through the desert."}
    peace["Europe"]["actions"] = [aid]
    play_year(world, peace, {"deliveries": [{**held, "stopped_by": [restriction]}]})
    arrived = {event.data["delivery"]: event.data["arrives"] for event in public(world, "delivery")[-2:]}
    assert arrived == {number: False, "Europe 2001-1": True}
    assert world.in_force("ceasefire", "Africa", "Europe")


# ---------------------------------------------------------------- wars inside regions


def test_a_war_inside_a_region_costs_growth_for_the_next_three_years():
    world = new_world()
    world.rules["homes"]["alone"] = 0
    world.set("players/Asia/internal_war_until", 2000, "a test")
    for _ in range(3):
        play_year(world)
        assert growth(world, "Asia") == pytest.approx(3.45 - 0.5)
    play_year(world)
    assert growth(world, "Asia") == pytest.approx(3.45)
    assert world.displaced("Asia") == pytest.approx(2.1)
    assert not world.wars


@pytest.mark.parametrize(
    "stop,push,reason",
    [
        (block(size="small"), sail(), "cannot stop it"),
        (block(), strike(), "must order a forced passage"),
        (block(), sail(target="Asia"), "must target each other"),
        ({"verb": "restrict", "target": "Europe", "stops_food": False, "words": "Money only."}, sail(), "cannot stop"),
    ],
)
def test_unrelated_orders_cannot_create_a_clash(stop, push, reason):
    world, number = harbour()
    delivery = {
        "delivery": number,
        "account": "Stopped.",
        "stopped_by": ["Africa 2000-1"],
        "forced_by": ["Europe 2000-1"],
    }
    with pytest.raises(InvalidReply, match=reason):
        play_year(world, {"Africa": {"actions": [stop]}, "Europe": {"actions": [push]}}, {"deliveries": [delivery]})


def test_a_climate_event_is_not_a_port_order():
    world, number = harbour()
    event = world.tell("climate event", "A flood.", player="Africa", size="minor")
    delivery = {"delivery": number, "account": "Stopped.", "stopped_by": [str(event.public)]}
    with pytest.raises(InvalidReply, match="cannot stop it"):
        play_year(world, decision={"deliveries": [delivery]})


def with_war_inside(**changes):
    """A war inside America from 1998, with nobody else in trouble."""
    world = new_world(**changes)
    play_year(world)
    people.start_war_inside(world, "America")
    return world


def years_of_war(world, each_year=None) -> int:
    while world.players["America"]["internal_war_until"] > world.year and world.year < 2030:
        play_year(world, *(each_year(world) if each_year else ()))
    return world.year - 1998


def test_a_war_inside_a_region_goes_on_until_its_causes_ease():
    alone = years_of_war(with_war_inside())
    calm = with_war_inside()

    def content(world):
        world.set("players/America/against", 25, "a test")
        return ()

    assert 5 <= alone <= 9  # RULES.md: a war that nobody answers
    assert years_of_war(calm, content) == 1
    play_year(calm)
    assert "The war inside America is over." in public(calm, "war inside")[-1].text


def test_real_peace_talks_end_a_war_inside_a_region_sooner():
    def talks(result):
        def each_year(world):
            label = f"America {world.year + 1}-1"
            effects = [{"kind": "peace inside", "player": "America"}] if result != "words" else []
            ruling = {"order": label, "happens": True, "account": "They talk.", "result": result, "effects": effects}
            return {"America": {"actions": [{"verb": "other", "words": "Talk."}]}}, {"rulings": [ruling]}

        return years_of_war(with_war_inside(), each_year)

    full, part, words = map(talks, ("full", "part", "words"))
    assert full < part < words == years_of_war(with_war_inside())


def test_peace_talks_need_a_war():
    order = {"verb": "other", "words": "Talk."}
    ruling = {"order": "Asia 1998-1", "happens": True, "account": "a", "effects": [{"kind": "peace inside",
              "player": "Asia"}]}  # fmt: skip
    with pytest.raises(InvalidReply, match="there is no war inside Asia"):
        play_year(new_world(), {"Asia": {"actions": [order]}}, {"rulings": [ruling]})
