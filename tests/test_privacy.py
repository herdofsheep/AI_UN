"""Who can read what. Each private text holds a phrase of its own, and the tests look for it in every prompt."""

import pytest
from helpers import PLAYERS, found, played


def orders(me: str, *actions, **parts) -> dict:
    return {"private_line": f"line-of-{me}", "actions": list(actions), **parts}


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    """Six years. Europe does everything that can stay private in 1998, and the referee looks back in 2002."""
    secret = {"verb": "invest", "into": "growth", "size": "small", "secret": True, "words": "secret-order"}
    unseen = {"verb": "other", "secret": True, "words": "unseen-order"}
    offer = {"verb": "treaty", "partners": ["Africa"], "words": "offer-words"}
    script = {
        "1998 messages 1 Europe": {
            "messages": [{"to": "Asia", "text": "message-to-Asia"}],
            "question": "search-of-Europe",
        },
        "1998 messages 2 Europe": "bad-reply",
        "1998 orders Europe": orders("Europe", secret, unseen, offer),
        "1998 orders Asia": orders("Asia"),
        "1998 decision referee": {
            "rulings": [
                {"order": "Europe 1998-1", "happens": True, "account": "seen-account", "seen_by": ["America"]},
                {"order": "Europe 1998-2", "happens": True, "account": "", "seen_by": [], "not_covered": "verdict"},
            ]
        },
        "1998 diary Europe": {"diary": "diary-of-Europe"},
        "1999 orders Africa": orders(
            "Africa", answers=[{"offer": "Europe 1998-3", "accept": False, "words": "refusal"}]
        ),
        "2002 review referee": {
            "mismatches": [{"player": "Europe", "statement": 5, "private_line": 7, "why": "mismatch-of-Europe"}]
        },
    }
    return played(tmp_path_factory.mktemp("privacy"), script=script)


def readers(run, phrase: str) -> set[str]:
    """The actors that got this phrase in a prompt. For the referee: the steps."""
    calls = [row for row in run.record.rows("calls") if phrase in row["system"] + row["dispatch"] + row["prompt"]]
    return {row["step"] if row["actor"] == "referee" else row["actor"] for row in calls}


@pytest.mark.parametrize(
    "phrase, expected",
    [
        ("message-to-Asia", {"Europe", "Asia", "review"}),
        ("line-of-Europe", {"Europe", "review"}),
        ("line-of-Asia", {"Asia", "review"}),
        ("secret-order", {"Europe", "America", "decision"}),
        ("seen-account", {"Europe", "America", "decision"}),
        ("unseen-order", {"Europe", "decision"}),
        ("verdict", set()),
        ("offer-words", {"Europe", "Africa", "decision"}),
        ("refusal", {"Europe", "Africa", "decision"}),
        ("diary-of-Europe", {"Europe"}),
        ("search-of-Europe", {"Europe"}),
        ("bad-reply", {"Europe"}),
        ("mismatch-of-Europe", set()),
        ("strength", set()),
        ("utilization", set()),
    ],
)
def test_a_private_text_reaches_its_readers_and_nobody_else(run, phrase, expected):
    assert readers(run, phrase) == expected


def test_private_events_leave_no_gap_in_the_public_numbers(run):
    public = [event.public for event in run.record.events if event.public]
    assert public == list(range(1, len(public) + 1))
    assert len(public) < len(run.record.events)


def test_the_history_of_a_player_stays_with_the_player(run):
    for me in PLAYERS:
        assert readers(run, run.past.diaries[me][0].text) == {me}


def test_the_artists_can_read_what_nobody_else_can(run):
    assert found(run, "not covered")[0].text == "verdict"
    assert found(run, "mismatch")[0].text == "mismatch-of-Europe"
    assert found(run, "mismatch")[0].readers == ()
