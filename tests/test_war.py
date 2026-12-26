"""Who wins a war, what the winner takes, and how it ends: RULES.md, Rule 6."""

import pytest
from helpers import InvalidReply, growth, invest, last, new_world, play_year, public

from aiun import dispatch
from aiun.rules import people, war
from aiun.world import SIZE

SURRENDER = {"act": "surrender", "words": "We cannot go on."}


def attack(target="Africa", *aims, **fields) -> dict:
    aims = [aim if isinstance(aim, dict) else {"aim": aim} for aim in aims or ["tribute"]]
    return {"verb": "use force", "target": target, "size": "large", "aims": aims, "words": "War.", **fields}


def act(world, player, *actions, **parts):
    play_year(world, {player: {"actions": list(actions), **parts}})


def conquer(*aims, winner="Europe", loser="Africa", **changes):
    """The loser surrenders in the second year of the war."""
    world = new_world(**changes)
    act(world, winner, attack(loser, *aims))
    act(world, loser, peace=[{"to": winner, **SURRENDER}])
    return world


# ---------------------------------------------------------------- power and chance


def test_a_player_uses_a_part_of_its_force_far_away_and_all_of_it_at_home():
    world = new_world()
    assert war.power(world, "America", "America") == 330
    assert war.power(world, "America", "Africa") == pytest.approx(330 * 0.5)
    assert war.chance(war.power(world, "America", "Africa"), 13) > 0.99
    assert war.chance(war.power(world, "Africa", "America"), 330) < 0.01


def test_bases_add_reach_and_do_not_work_against_their_host():
    world = new_world()
    treaty = {"verb": "treaty", "partners": ["Europe"], "bases": {"player": "America", "host": "Europe"}, "words": "w"}
    act(world, "America", treaty)
    act(world, "Europe", answers=[{"offer": "America 1998-1", "accept": True}])
    force, reach = world.players["America"]["force"], world.players["America"]["reach"]
    assert war.power(world, "America", "Asia") == pytest.approx(force * (reach + 0.1))
    assert war.power(world, "America", "Europe", "Europe") == pytest.approx(force * reach)
    act(world, "Europe", {"verb": "treaty", "leave": last(world, "agreement"), "words": "The bases close."})
    force, reach = world.players["America"]["force"], world.players["America"]["reach"]
    assert war.power(world, "America", "Asia") == pytest.approx(force * reach)


def test_the_first_run_starts_with_the_bases_of_1997():
    world = new_world(past=True)
    assert war.power(world, "America", "Africa") == pytest.approx(330 * 0.7)
    assert war.power(world, "America", "Asia", "Asia") == pytest.approx(330 * 0.6)


def test_every_dispatch_says_in_words_who_can_expect_to_win():
    text = dispatch.registers(new_world(), "Africa") + "\n".join(war.outlook(new_world()))
    assert "America against Africa: victory is almost certain." in text
    assert "Africa against America: defeat is almost certain." in text


def test_the_stronger_side_wins_more_often_and_a_weak_side_can_win():
    won = {"attackers": 0, "defenders": 0, None: 0}
    for seed in range(60):
        world = new_world(chance=True, seed=seed)
        act(world, "America", attack("Asia"))
        for _ in range(6):
            play_year(world)
        [item] = world.wars.values()
        won[item["result"]] += 1
    assert won[None] < 6 and won["attackers"] > 5 and won["defenders"] > 5


# ---------------------------------------------------------------- the spoils


@pytest.mark.parametrize("aim, percent", [("tribute", 10), ("resources", 2.4)])
def test_the_winner_gets_the_money_that_the_loser_pays_and_most_of_it_goes_to_its_rich(aim, percent):
    world = conquer(aim)
    assert public(world, "war")[-1].data["result"] == "attackers"
    africa, europe = ({**world.players[name]} for name in ("Africa", "Europe"))
    play_year(world)
    points = 0.25 * percent * (1 - africa["against"] / 100)  # people against their own government do not pay
    assert growth(world, "Africa") == pytest.approx(-0.22 - points)
    gain = points * africa["gdp"] / europe["gdp"]
    assert growth(world, "Europe") == pytest.approx(2.00 + gain)
    trend = {name: europe[name] * (1 + world.setup["players"]["Europe"]["rates"][name] / 100) for name in SIZE}
    assert world.players["Europe"]["rich_share"] == pytest.approx(
        trend["rich_share"] + gain * (90 - trend["rich_share"]) / 100
    )
    assert world.players["Europe"]["share"] == pytest.approx(trend["share"] + gain * (1 - trend["share"]) / 100)
    assert world.players["Africa"]["rich_share"] == pytest.approx(africa["rich_share"] * 1.0022)


def test_people_on_taken_land_are_against_their_new_government():
    causes = {}
    for aim in ("territory", "tribute"):
        world = conquer(aim, winner="America")
        [event] = [e for e in public(world, "people") + world.record.events if e.kind == "people" and
                   e.year == world.year and e.data["player"] == "America"]  # fmt: skip
        causes[aim] = event.data["causes"]
    came = 0.05 * 770 / 802
    assert causes["territory"]["people on taken land"] == pytest.approx(100 * came * (1 - 0.36), rel=0.15)
    assert "people on taken land" not in causes["tribute"]


def test_a_territory_moves_with_its_people_and_comes_back_after_it_is_given_up():
    world, quiet = conquer("territory"), new_world()
    act(quiet, "Europe", attack("Africa"))
    act(quiet, "Europe", peace=[{"to": "Africa", "act": "withdraw", "words": "w"}])
    for part in ("population", "gdp", "co2", "food_total"):
        total = sum(world.players[p][part] for p in world.players)
        assert total == pytest.approx(sum(quiet.players[p][part] for p in quiet.players), rel=0.002)
    assert world.players["Africa"]["population"] / quiet.players["Africa"]["population"] == pytest.approx(0.95)
    act(world, "Europe", peace=[{"to": "Africa", "act": "give up", "matter": last(world, "spoils"), "words": "w"}])
    play_year(quiet)
    assert world.players["Africa"]["population"] / quiet.players["Africa"]["population"] == pytest.approx(1, abs=0.002)
    assert not world.spoils_from("Africa")


def test_terms_set_a_policy_that_the_loser_cannot_change_until_it_is_free():
    world = conquer({"aim": "terms", "into": "disarmament", "size": "large"})
    [(key, policy)] = world.policies_of("Africa").items()
    assert (key, policy["size"], policy["set_by"]) == ("Africa: armed forces", "large", "Europe")
    with pytest.raises(InvalidReply, match="Europe set the policy"):
        act(world, "Africa", invest("armed forces"))
    world.year -= 1  # the rejected year
    act(world, "Europe", peace=[{"to": "Africa", "act": "give up", "matter": last(world, "spoils"), "words": "w"}])
    act(world, "Africa", invest("disarmament", "none"))
    assert not world.policies_of("Africa")


def test_a_third_player_can_free_a_region():
    world = conquer("tribute", winner="Asia")
    act(world, "America", attack("Asia", {"aim": "freedom", "region": "Africa"}))
    [*_, item] = world.wars.values()
    assert item["place"] == "Africa"
    act(world, "Asia", peace=[{"to": "America", **SURRENDER}])
    assert not world.spoils_from("Africa") and "frees Africa" in public(world, "spoils")[-1].text


def test_attackers_divide_the_spoils_and_a_loser_keeps_half_of_the_force_that_it_used():
    world = new_world()
    act(world, "Europe", attack("Africa"))
    number = last(world, "war")
    act(world, "Asia", attack("Africa", aims=[], war=number))
    before = world.players["Africa"]["force"]
    act(world, "Africa", peace=[{"to": "Europe", **SURRENDER}])
    [item] = world.spoils.values()
    assert sum(item["shares"].values()) == pytest.approx(1) and item["shares"]["Europe"] > item["shares"]["Asia"] > 0
    africa = world.players["Africa"]
    spending = 13 * africa["gdp"] / 1.13  # then a year of spending
    assert africa["force"] == pytest.approx(before / 2 + 0.2 * (spending - before / 2))


def test_helpers_of_the_defender_make_a_victory_less_likely():
    world = new_world()
    act(world, "America", attack("Asia"))
    number = last(world, "war")
    alone = [sum(side.values()) for side in war._sides(world, *world.wars.values())]
    act(world, "Europe", attack("America", aims=[], war=number))
    joined = [sum(side.values()) for side in war._sides(world, *world.wars.values())]
    assert war.chance(*joined) < war.chance(*alone) - 0.05


# ---------------------------------------------------------------- the end of the spoils


def test_a_stronger_loser_takes_its_freedom():
    world = conquer("tribute", winner="Asia")
    world.set("players/Africa/force", 1000, "a test")
    play_year(world)
    assert not world.spoils_from("Africa") and "is now greater" in public(world, "spoils")[-1].text


def test_a_revolt_can_end_the_spoils():
    ended = 0
    for seed in range(12):
        world = conquer("tribute", seed=seed)
        world.rules["chance"], world.rules["climate"]["event_base"] = True, 0
        world.rules["internal_war"]["chance"] = 10_000
        play_year(world)
        ended += not world.spoils_from("Africa")
    assert 0 < ended < 12


# ---------------------------------------------------------------- demands


@pytest.mark.parametrize("accept", [True, False])
def test_a_demand_gives_the_aim_with_no_war_only_if_the_target_accepts(accept):
    world = new_world()
    show = {"verb": "use force", "target": "Africa", "size": "small", "demand": {"aim": "tribute"}, "words": "Pay."}
    act(world, "America", show)
    act(world, "Africa", answers=[{"offer": "America 1998-1", "accept": accept}])
    assert bool(world.spoils_from("Africa")) == accept and not world.wars


# ---------------------------------------------------------------- what the checks reject


@pytest.mark.parametrize(
    "form,reason",
    [
        (attack("Asia", aims=[]), "needs one or two `aims`"),
        (attack("Asia", {"aim": "terms"}), "`into` and `size`"),
        (attack("Asia", {"aim": "freedom", "region": "Africa"}), "that Asia controls"),
        (attack("Asia", aims=[], war=99), "is not a war of Asia"),
        ({**attack("Asia"), "size": "medium", "how": "strike"}, "only `large` force"),
        ({**attack("Asia", aims=[]), "demand": {"aim": "tribute"}}, "only a show of force"),
    ],
)
def test_the_checks_reject_a_war_with_missing_parts(form, reason):
    with pytest.raises(InvalidReply, match=reason):
        act(new_world(), "Europe", form)


def test_only_a_holder_can_give_up_spoils():
    world = conquer("tribute")
    with pytest.raises(InvalidReply, match="does not hold"):
        item = {"to": "Africa", "act": "give up", "matter": last(world, "spoils"), "words": "w"}
        act(world, "Asia", peace=[item])


def test_land_that_goes_to_a_winner_takes_nobody_out_of_a_group():
    world = new_world()
    people.displace(world, "Africa", 769, "an attack")
    war._cede(world, "Africa", "America", {"population": 0.05}, "land", None)
    assert people.in_no_group(world, "Africa") == 0
    assert world.players["Africa"]["population"] == pytest.approx(769)
