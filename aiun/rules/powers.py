"""What a government lets its people decide. RULES.md, Rule 13.

A power wins some people back when the government gives it. After that it is theirs: with a power over
war or over services, they can stop an order of their own government. A new government does not get it back.
"""

from aiun.replies import Force, Invest
from aiun.rules import policies
from aiun.rules.turn import Turn, quote
from aiun.world import World

REAL = ("war", "services")


def held(world: World, me: str) -> dict:
    """What the people of a region decide, with the year of the first time. For local matters, every year."""
    return world.powers.get(me, {})


def give(world: World, me: str, over: str, share: float, event):
    """A new power. The same large power counts one time, and each more power over local matters counts less."""
    rule, mine, against = world.rules["power"], held(world, me), world.players[me]["against"]
    years = mine.get(over, [])
    if over in REAL and years:
        return
    points = rule["real"] if over in REAL else rule["local"] / (len(years) + 1)
    world.set(f"powers/{me}", {**mine, over: [*years, world.year]}, "a new power for the people", [event])
    world.set(f"players/{me}/against", against * (1 - points * share / 100), "a new power for the people", [event])


def take_back(world: World, me: str, over: str, event):
    """People lose a power that they had. This makes more of them angry than the power won back."""
    rule, mine, against = world.rules["power"], held(world, me), world.players[me]["against"]
    if not mine.get(over):
        return
    points = rule["taken"] * (rule["real"] if over in REAL else rule["local"])
    left = {name: years for name, years in mine.items() if name != over}
    world.set(f"powers/{me}", left, "the government takes a power back", [event])
    world.set(f"players/{me}/against", min(100, against * (1 + points / 100)), "a power taken back", [event])


def ask_the_people(world: World, turn: Turn):
    """Before anything else, the people stop an order that needs their yes and does not get it."""
    for label, order in list(turn.orders.items()):
        me, over = order.player, _subject(world, order.player, order.form)
        if not over or not held(world, me).get(over):
            continue
        against, veto = world.players[me]["against"], world.rules["power"]["veto"]
        about = "the war" if over == "war" else "the cut in services"
        if against < veto:
            world.tell("people decide", f"The people of {me} vote for {about}.", because=[order.event], player=me)
            continue
        words = "" if getattr(order.form, "secret", False) else quote(order.form.words)
        text = f"The people of {me} vote against {about}, and the order does not take place.{words}"
        world.tell("people decide", text, because=[order.event], player=me, stopped=label)
        del turn.orders[label]


def _subject(world: World, me: str, form) -> str | None:
    """What an order needs a vote for, if the people hold that power."""
    match form:
        case Force(size="large" | "nuclear"):
            return "war"
        case Invest(into="services"):
            old, sizes = world.policies_of(me).get(policies.name(me, form)), ("none", "small", "medium", "large")
            return "services" if old and sizes.index(form.size) < sizes.index(old["size"]) else None
    return None


def in_words(world: World) -> list[str]:
    lines = []
    for me, mine in world.powers.items():
        parts = [f"about {over}, since {mine[over][0]}" for over in REAL if mine.get(over)]
        if local := mine.get("local matters"):
            parts.append(f"about local matters, since {local[0]}")
        if parts:
            lines.append(f"The people of {me} vote {'; '.join(parts)}.")
    return lines
