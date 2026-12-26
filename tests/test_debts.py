"""Loans and debts between players: RULES.md, Rule 12."""

import pytest
from helpers import PLAYERS, InvalidReply, growth, new_world, play_year, public

from aiun import dispatch


def debt(act, partner, **fields) -> dict:
    return {"verb": "debt", "act": act, "partner": partner, "words": "w", **fields}


def act(world, player, *orders, **parts):
    play_year(world, {player: {"actions": list(orders), **parts}})


def owed(world, creditor="Europe") -> float:
    return world.debts[f"Africa to {creditor}"]["billion"]


def test_a_debt_that_everybody_pays_changes_no_growth():
    """The trend already holds the payments."""
    world = new_world()
    assert owed(world) + owed(world, "America") == 227
    for _ in range(3):
        play_year(world)
        assert growth(world, "Africa") == pytest.approx(-0.22) and growth(world, "Europe") == pytest.approx(2)
    assert owed(world) == pytest.approx(136 * 0.97**3)
    assert "Africa owes Europe 124 billion US$, since 1996. It pays 7 billion a year." in dispatch.registers(
        world, "Asia"
    )


def test_a_pause_helps_now_and_costs_later():
    world = new_world()
    act(world, "Europe", debt("pause", "Africa", years=2))
    paused = 0.25 * 136 * 0.06 / 10 / 1.13
    assert growth(world, "Africa") == pytest.approx(-0.22 + paused, abs=0.001)
    assert growth(world, "Europe") == pytest.approx(2 - 0.25 * 136 * 0.06 / 10 / 13.98, abs=0.001)
    play_year(world)
    assert owed(world) == pytest.approx(136 * 1.03**2)  # the interest goes on
    play_year(world)
    assert growth(world, "Africa") < -0.22


def test_a_cancelled_debt_is_gone_and_the_lender_loses_the_payments():
    world = new_world()
    act(world, "Europe", debt("cancel", "Africa", billion=36))
    assert owed(world) == pytest.approx(100 * 0.97)
    act(world, "America", debt("cancel", "Africa"))
    assert owed(world, "America") == 0
    play_year(world)
    assert growth(world, "Africa") > -0.22 and growth(world, "America") < 1.42
    assert "owes America" not in dispatch.registers(world, "Asia")


def test_a_default_keeps_the_money_and_closes_the_credit():
    world = new_world()
    act(world, "Africa", debt("default", "Europe"))
    assert growth(world, "Africa") == pytest.approx(-0.22 - 0.2 + 0.25 * 136 * 0.06 / 10 / 1.13, abs=0.001)
    assert "It does not pay since 1998" in dispatch.registers(world, "Asia")
    with pytest.raises(InvalidReply, match="nobody lends"):
        act(world, "Asia", debt("lend", "Africa", billion=10))
    world.year -= 1  # the rejected year
    for _ in range(5):
        play_year(world)
    assert growth(world, "Africa") > -0.22 + 0.1  # after some years only the gain is left
    act(world, "Africa", debt("pay", "Europe"))
    assert owed(world) == pytest.approx(136 * 1.03**6 * 0.97) and growth(world, "Africa") < -0.22


def test_aid_in_money_does_half_for_a_player_in_default():
    gains = []
    for orders in ([], [debt("default", "Europe")]):
        world = new_world()
        play_year(world, {"Africa": {"actions": orders}, "Asia": {"actions": [
            {"verb": "aid", "to": "Africa", "gift": "money", "size": "large", "words": "w"}]}})  # fmt: skip
        gains += [effect["points"] for effect in world.effects.values()]
    assert gains[0] > 0 and gains[1] == pytest.approx(gains[0] / 2)


def test_a_loan_needs_a_yes_and_the_borrower_pays_it_back():
    world, quiet = new_world(), new_world()
    act(world, "Asia", debt("lend", "Africa", billion=50))
    act(world, "Africa", answers=[{"offer": "Asia 1998-1", "accept": True}])
    assert owed(world, "Asia") == 50 and "a loan" in public(world, "agreement")[-1].text
    assert growth(world, "Africa") == pytest.approx(-0.22 + 0.25 * 5 / 1.13 / 1.0244**1, abs=0.02)
    play_year(world)
    assert growth(world, "Africa") < -0.22 and owed(world, "Asia") == pytest.approx(48.5)
    assert [quiet.players[p]["gdp"] for p in PLAYERS]


@pytest.mark.parametrize(
    "player,order,reason",
    [
        ("Asia", debt("cancel", "Africa"), "owes nothing to Asia, and only a lender can cancel a debt"),
        ("Africa", debt("cancel", "Europe"), "only a lender can cancel a debt"),
        ("Africa", debt("cancel", "Africa"), "and not Africa"),
        ("Europe", debt("pause", "Africa"), "needs `years`"),
        ("Europe", debt("default", "Africa"), "owes nothing to Africa"),
        ("Africa", debt("pay", "Europe"), "pays this debt already"),
        ("Africa", debt("lend", "Asia", billion=100), "at most"),
    ],
)
def test_an_order_about_a_debt_that_is_not_there_is_not_valid(player, order, reason):
    with pytest.raises(InvalidReply, match=reason):
        act(new_world(), player, order)


def test_a_debt_to_itself_gets_one_clear_correction():
    with pytest.raises(InvalidReply) as error:
        act(new_world(), "Africa", debt("cancel", "Africa"))
    assert "owes nothing" not in str(error.value)
