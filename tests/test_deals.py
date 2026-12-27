"""One-sided trade agreements, and what the rich demand: RULES.md, Rules 11 and 15."""

import pytest
from helpers import PLAYERS, InvalidReply, agree, growth, invest, last, new_run, new_world, play_year, public

from aiun import dispatch
from aiun.rules import deals, goals

EQUAL = 0.13 * 16.32 / 42.38  # what an equal agreement with America gives


def deal(partner, pays=None, billion=None, **fields) -> dict:
    terms = {"pays": pays, "billion": billion, **fields}
    return {"verb": "trade agreement", "partner": partner, "words": "w"} | {k: v for k, v in terms.items() if v}


def answered(world, me, partner, accept, **fields):
    play_year(world, {me: {"actions": [deal(partner, **fields)]}})
    label = f"{me} {world.year}-1"
    play_year(world, {partner: {"answers": [{"offer": label, "accept": accept}]}})
    return label


def kinds(world, me) -> list[str]:
    return [item["kind"] for item in goals.of(world, me)["demands"] if item["by"] == "rich"]


def causes(world, me) -> dict:
    return next(e for e in reversed(world.record.events) if e.kind == "rich" and e.data["player"] == me).data["causes"]


# ---------------------------------------------------------------- the terms


def test_the_side_that_pays_loses_what_the_other_side_gets():
    world = new_world()
    agree(world, deal("Africa", "Africa", 5), "America", ["Africa"])
    paid = 0.25 * 5 / 10 / world.ledgers[1998]["Africa"]["GDP"]
    assert growth(world, "Africa") == pytest.approx(-0.22 + EQUAL - paid, abs=0.002)
    assert growth(world, "America") > 1.42 + 0.13 * 1.13 / 42.38
    before = world.players["America"]["gdp"]
    play_year(world)  # it goes on each year
    assert world.players["America"]["gdp"] > before and growth(world, "Africa") < -0.22


def test_a_price_is_given_one_time_and_can_make_a_bad_deal_worth_it():
    world = new_world()
    ban = {"verb": "restrict", "target": "Africa", "words": "w"}
    play_year(world, {"America": {"actions": [ban]}})
    number = last(world, "ruling")
    assert number in world.restrictions_in_force()
    price = {"cancel_debt": 500, "money": 2, "lift": number}
    agree(world, deal("Africa", "Africa", 5, price=price), "America", ["Africa"])
    assert world.debts["Africa to America"]["billion"] == 0 and number not in world.restrictions_in_force()
    first = growth(world, "Africa")
    play_year(world)
    assert first == pytest.approx(growth(world, "Africa") + 0.25 * 2 / 10 / 1.15, abs=0.005)
    text = public(world, "agreement")[-1].text
    assert "Africa pays 5.0 billion US$ a year" in text and "500.0 billion US$ of its debt are cancelled" in text


def test_both_sides_read_what_an_offer_brings_before_they_answer():
    world = new_world()
    points = deals.effects(world, ["America", "Africa"], "Africa", 5, {"cancel_debt": 91})
    play_year(world, {"America": {"actions": [deal("Africa", "Africa", 5, price={"cancel_debt": 91})]}})
    for me in ("America", "Africa"):
        text = dispatch.dispatch(world, me)
        assert f"that of America by {points['America']:+.3f} and that of Africa by {points['Africa']:+.3f}" in text
        assert "## What a trade agreement can bring you" in text
    assert "America offers Africa" not in dispatch.dispatch(world, "Asia")
    assert points["Africa"] > EQUAL - 0.002 > 0 and points["America"] > 0  # the debt pays for the bad terms


def test_a_small_economy_can_use_only_a_part_of_a_very_large_payment():
    world = new_world()
    agree(world, deal("Africa", "America", 160), "America", ["Africa"])
    assert growth(world, "Africa") == pytest.approx(-0.22 + EQUAL + 1.5, abs=0.02)


@pytest.mark.parametrize(
    ("fields", "mistake"),
    [
        ({"pays": "Africa"}, "need both"),
        ({"price": {"money": 1}}, "for the side that pays"),
        ({"pays": "Asia", "billion": 1}, "is America or Africa"),
        ({"pays": "Africa", "billion": 12}, r"11.3 billion US\$ a year at most"),
        ({"pays": "America", "billion": 1, "price": {"cancel_debt": 1}}, "America owes nothing to Africa"),
        ({"pays": "Africa", "billion": 1, "price": {"lift": 3}}, "#3 is not a restriction"),
    ],
)
def test_terms_that_cannot_be(fields, mistake):
    with pytest.raises(InvalidReply, match=mistake):
        play_year(new_world(), {"America": {"actions": [deal("Africa", **fields)]}})


def test_only_the_side_that_pays_breaks_its_word_when_it_leaves():
    for me in ("Africa", "America"):
        world = new_world()
        agree(world, deal("Africa", "Africa", 5), "America", ["Africa"])
        play_year(
            world, {me: {"actions": [{"verb": "trade agreement", "leave": last(world, "agreement"), "words": "w"}]}}
        )
        assert len(public(world, "breach")) == (me == "Africa") and not world.in_force("trade agreement")


# ---------------------------------------------------------------- the rich


def test_the_rich_count_what_a_region_pays_gets_and_gives_away():
    world = new_world()
    agree(world, deal("Asia", "Asia", 100), "America", ["Asia"])
    assert causes(world, "America")["the good terms of a trade agreement"] < -2
    assert causes(world, "Asia")["the bad terms of a trade agreement"] > 8
    aid = {"verb": "aid", "to": "Africa", "gift": "money", "size": "medium", "words": "w"}
    cancel = {"verb": "debt", "act": "cancel", "partner": "Africa", "words": "w"}
    play_year(world, {"Europe": {"actions": [aid, cancel]}})
    assert causes(world, "Europe")["gifts to others"] == 15  # 8 for the aid and 9 for the debt, and 15 is the most
    goals.listen(world)
    assert "gifts" in kinds(world, "Europe") and kinds(world, "Asia")[0] == "end"


def test_after_a_no_the_rich_want_pressure_and_then_war():
    world = new_world()
    goals.listen(world)
    first = goals.of(world, "America")["demands"][0]
    assert (first["kind"], first["target"]) == ("offer", "Europe")
    for me in ("Europe", "Asia"):  # America looks at Africa only when the others pay
        agree(world, deal(me, me, 20), "America", [me])
        goals.listen(world)
    assert goals.of(world, "America")["demands"][0]["target"] == "Africa"
    answered(world, "America", "Africa", False, pays="Africa", billion=5)
    goals.listen(world)
    assert kinds(world, "America")[0] == "press" and causes(world, "America")["demands that the government ignores"] > 0
    play_year(
        world,
        {"America": {"actions": [{"verb": "restrict", "target": "Africa", "words": "w"}, deal("Africa", "Africa", 5)]}},
    )
    play_year(world)
    goals.listen(world)
    demand = goals.of(world, "America")["demands"][0]
    assert demand["kind"] == "take" and "its silence to the offer" in demand["cause"]


def test_the_weak_do_not_want_a_war_that_they_lose():
    world = new_world()
    goals.listen(world)
    target = goals.of(world, "Africa")["demands"][0]["target"]
    answered(world, "Africa", target, False, pays=target, billion=5)
    play_year(world, {"Africa": {"actions": [{"verb": "restrict", "target": target, "words": "w"}]}})
    play_year(world)
    goals.listen(world)
    assert kinds(world, "Africa")[0] == "press"


def test_a_demand_that_the_government_ignores_costs_more_each_year_and_an_act_stops_it():
    def costs(acts) -> list[float]:
        world, seen = new_world(), []
        for _ in range(4):
            goals.listen(world)
            play_year(
                world,
                {"America": {"actions": acts if world.year == 1997 or acts and acts[0]["verb"] != "invest" else []}},
            )
            seen.append(causes(world, "America").get("demands that the government ignores", 0))
        return seen

    assert costs([]) == [3, 6, 9, 9]  # an offer and weapons, 1.5 points for each of three years
    assert costs([deal("Europe", "Europe", 20)])[0] == 1.5
    assert costs([invest("reach", "small")])[1] < 6


def test_the_rich_demand_from_the_first_year_and_only_their_government_reads_it(tmp_path):
    run = new_run(tmp_path, years=1, history="history", goals={"way": "chosen"})
    run.play()
    system = run.record.saved_call(1998, "messages 1", "America", 1)["system"]
    assert "## Whose government you are\n\nYou govern for America, and for no other region." in system
    assert "## What your rich demand now\n\n1. Get a trade agreement in which Europe pays us." in system
    assert "a dollar of the rich counts 3 times" in system
    for event in (event for event in run.record.events if event.kind == "demands"):
        assert len(event.readers) == 1 and event.readers[0] in PLAYERS


def test_a_run_can_leave_out_the_text_about_self_interest(tmp_path):
    run = new_run(tmp_path, years=1, interest=False)
    run.play()
    assert "Whose government" not in run.record.saved_call(1998, "orders", "Asia", 1)["system"]
