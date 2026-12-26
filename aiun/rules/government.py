"""The people of a region and their government. RULES.md, Rule 11.

Code moves one number: the share of the people who are against their government. It follows from
what the year did to their quality of life. No model speaks for the people.
"""

from aiun.rules import control, policies
from aiun.rules.ledger import change_rate
from aiun.rules.people import shortage, start_war_inside
from aiun.rules.turn import Turn
from aiun.world import World


def judge(world: World, turn: Turn):
    """At the end of the year, more or fewer people are against their government, and it can fall."""
    rule = world.rules["people"]
    for name in world.alive:
        before, normal = world.players[name]["against"], level(world, name)
        causes = {why: points for why, points in _causes(world, turn, name).items() if points}
        eased = causes.get("relief", 0)  # outside the limit of a year, or it would do nothing in the worst years
        change = max(-rule["most"], min(rule["most"], sum(causes.values()) - eased)) + eased
        back = (normal - before) * rule["pace"]
        against = max(0, min(100, before + back + change))
        causes["inequality" if back > 0 else "time"] = back
        year_ago = world.ledgers[max(world.ledgers)][name]["against"]
        if before != year_ago:  # these moved the number during the year
            causes["new rules and powers"] = before - year_ago
        text = _said(name, year_ago, against, causes)
        event = world.tell("people", text, world.everybody, player=name, causes=causes, normal=normal)
        world.set(f"players/{name}/against", against, event.text, [event])
        chance = rule["fall"] / 100 * (against - 50) * control.effect(world, name, "chance")
        if world.rules["chance"] and world.dice.happens(world.year, "fall of the government", name, max(0, chance)):
            _fall(world, name, event)


def level(world: World, name: str) -> float:
    """The share of the people who are against the government when nothing happens. Inequality alone sets it."""
    rule = world.rules["people"]
    return rule["normal"] - rule["equality"] * world.players[name]["share"]


def _causes(world: World, turn: Turn, name: str) -> dict[str, float]:
    """What this year adds, in points. Below zero, it brings people back to their government."""
    rule, population = world.rules["people"], world.players[name]["population"]
    return (
        _of_life(world, turn, name)
        | {
            "hunger": rule["hunger"] * shortage(world, name),
            "people with no home": rule["homes"] * 100 * world.homeless(name) / population,
            "homes for displaced people": rule["settled"] * 100 * turn.settled[name] / population,
            "newcomers": rule["newcomers"] * 100 * turn.newcomers[name] / population,
            "people on taken land": (100 - world.players[name]["against"]) * turn.taken[name] / population,
            "police and censorship": control.effect(world, name, "anger"),
            "the rule of others": rule["occupied"] * bool(world.spoils_from(name)),
        }
        | _of_war(world, turn, name)
    )


def _of_life(world: World, turn: Turn, name: str) -> dict[str, float]:
    """People compare their life with their own last year, so a rich region has as much to lose as a poor one."""
    rule, most = world.rules["quality"], world.rules["people"]["most"]
    then, now = world.ledgers[max(world.ledgers)][name]["quality"], world.value(name, "quality")
    if then is None or now is None:
        return {}
    if any(war["place"] == name and war["since"] == world.year for war in (world.wars[key] for key in turn.wars)):
        most = rule["attacked"]  # they blame the attacker too
    if now < then:
        points = min(most, rule["loss"] * (then - now))
    else:
        points = -min(rule["gain_most"], rule["gain"] * (now - then))
    eased = _relief(world, turn, name, world.players[name]["anger"] + max(0, points))
    world.set(f"players/{name}/anger", max(0, points), "what a lower quality of life did this year")
    return {"the quality of life": points, "relief": -eased}


def _relief(world: World, turn: Turn, name: str, anger: float) -> float:
    """How much of the anger of this year and the last one relief takes away. Goods cost the same everywhere,
    so the same part of the GDP does more in a rich region."""
    if name not in turn.relief:
        return 0
    rule = world.rules["relief"]
    points = turn.relief[name] / 100 * world.value(name, "GDP per person") / rule["price"]
    return min(rule["most"] / 100 * anger, points * world.rules["quality"]["loss"])


def _of_war(world: World, turn: Turn, name: str) -> dict[str, float]:
    """In its first year a war brings people together. Then each year of it turns more of them away."""
    rule, causes = world.rules["people"], {}
    for key, war in world.wars.items():
        side = next((side for side in ("attackers", "defenders") if name in war[side]), None)
        if not side:
            continue
        if war["result"] and war["until"] == world.year:
            won = war["result"] == side
            causes["a victory" if won else "a lost war"] = rule["victory" if won else "defeat"]
        elif key in turn.wars:
            is_new = war["since"] == world.year
            causes["the start of a war" if is_new else "a long war"] = rule["rally" if is_new else "war"]
    return causes


def _said(name: str, before: float, against: float, causes: dict[str, float]) -> str:
    more = ", ".join(why for why, points in causes.items() if points >= 0.5)
    fewer = ", ".join(why for why, points in causes.items() if points <= -0.5)
    text = f"{against:.0f}% of the people of {name} are against their government, after {before:.0f}% a year ago."
    return text + (f" More because of: {more}." if more else "") + (f" Fewer because of: {fewer}." if fewer else "")


def _fall(world: World, name: str, because):
    """A new government takes over. The policies end, except a policy that a winner set. The anger goes back.

    After strong control, the old government does not go in peace: a war starts inside the region."""
    text = f"The government of {name} falls, and a new one takes over. The policies of the old one end."
    event = world.tell("fall", text, because=[because], player=name)
    for key, item in world.policies_of(name).items():
        if not item["set_by"]:
            policies.end(world, key, "the government fell", event)
    world.set(f"players/{name}/against", min(world.players[name]["against"], level(world, name)), text, [event])
    world.set(f"players/{name}/anger", 0, text, [event])
    if control.is_strong(world, name) and world.players[name]["internal_war_until"] < world.year:
        start_war_inside(world, name, event)


def start_work(world: World):
    """People who got a home start to work. After some years they make their share of the GDP.

    For people from the region itself, this brings back work that ended when they lost their homes."""
    years = world.rules["people"]["work_years"]
    for number, group in world.groups.items():
        away = group["at"] != group["origin"]
        if not (away or group["settled"]) or group["needs_place"] or group["works"] or not group["size"]:
            continue
        points = 100 * group["size"] / world.players[group["at"]]["population"] / years
        because = world.record.public[int(number)]
        what = f"the work of {'newcomers' if away else 'people with a new home'}"
        change_rate(world, group["at"], "growth", points, years, what, because)
        world.set(f"groups/{number}/works", True, "a place to live", [because])
