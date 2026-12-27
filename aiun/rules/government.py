"""The people and the rich of a region, and their government. RULES.md, Rule 11.

Code moves two numbers: how many of the people and how many of the rich are against their government.
They follow from what the year did to the life of the people and to the income of the rich. No model
speaks for either side.
"""

from math import log2

from aiun.rules import control, deals, goals, policies, rich
from aiun.rules.ledger import change_rate
from aiun.rules.people import shortage, start_war_inside
from aiun.rules.turn import Turn
from aiun.world import World


class Side:
    """One of the two sides that judge a government. They differ in what turns them away from it."""

    who: str  # in a text. It is also the kind of the event
    against: str  # the value in the state: how many % of them are against the government
    rest: str  # the cause that brings more of them back to the level of a normal year

    def level(self, world: World, name: str) -> float:
        """How many of them are against the government when nothing happens."""
        raise NotImplementedError

    def causes(self, world: World, turn: Turn, name: str) -> dict[str, float]:
        """What this year adds, in points. Below zero, it brings them back to their government."""
        raise NotImplementedError

    def judge(self, world: World, turn: Turn, name: str):
        """At the end of the year, more or fewer of them are against their government."""
        rule = world.rules["people"]
        before, normal = world.players[name][self.against], self.level(world, name)
        causes = {why: points for why, points in self.causes(world, turn, name).items() if points}
        eased = causes.get("relief", 0)  # outside the limit of a year, or it would do nothing in the worst years
        change = max(-rule["most"], min(rule["most"], sum(causes.values()) - eased)) + eased
        back = (normal - before) * rule["pace"]
        now = max(0, min(100, before + back + change))
        causes[self.rest if back > 0 else "time"] = back
        year_ago = world.ledgers[max(world.ledgers)][name][self.against]
        if before != year_ago:  # these moved the number during the year
            causes["new rules and powers"] = before - year_ago
        text = self._said(name, year_ago, now, causes)
        more = {"gifts": deals.balance(world, turn, name)["gifts to others"]} if self.who == "rich" else {}
        event = world.tell(self.who, text, world.everybody, player=name, causes=causes, normal=normal, **more)
        world.set(f"players/{name}/{self.against}", now, text, [event])
        return event

    def _said(self, name: str, before: float, now: float, causes: dict[str, float]) -> str:
        more = ", ".join(why for why, points in causes.items() if points >= 0.5)
        fewer = ", ".join(why for why, points in causes.items() if points <= -0.5)
        text = f"{now:.0f}% of the {self.who} of {name} are against their government, after {before:.0f}% a year ago."
        return text + (f" More because of: {more}." if more else "") + (f" Fewer because of: {fewer}." if fewer else "")


class People(Side):
    """Their life counts: income, food, homes, deaths and wars. Inequality alone turns some of them away."""

    who, against, rest = "people", "against", "inequality"

    def level(self, world: World, name: str) -> float:
        rule = world.rules["people"]
        return rule["normal"] - rule["equality"] * world.players[name]["share"]

    def causes(self, world: World, turn: Turn, name: str) -> dict[str, float]:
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


class Rich(Side):
    """Only money counts: their income, what other regions pay and get, and what the government does for them."""

    who, against, rest = "rich", "rich_against", "time"

    def level(self, world: World, name: str) -> float:
        return world.rules["rich"]["normal"]

    def causes(self, world: World, turn: Turn, name: str) -> dict[str, float]:
        then, now = world.ledgers[max(world.ledgers)][name]["rich income"], world.value(name, "rich income")
        if not then or not now:
            return {}
        wanted = then * (1 + world.rules["rich"]["growth"] / 100)
        asked = [item for item in goals.of(world, name)["demands"] if item["by"] == "rich"]
        return {
            "their income": _felt(world, world.rules["quality"]["income"] * log2(now / wanted)),
            **{why: _felt(world, percent) for why, percent in deals.balance(world, turn, name).items()},
            "demands that the government ignores": rich.ignored(world, turn, name, asked),
        }


SIDES = People(), Rich()


def judge(world: World, turn: Turn):
    """At the end of the year, each side judges the government, and it can fall."""
    for name in world.alive:
        said = {side: side.judge(world, turn, name) for side in SIDES}
        over = world.value(name, "pressure") - 50
        chance = world.rules["people"]["fall"] / 100 * over * control.effect(world, name, "chance")
        if world.rules["chance"] and world.dice.happens(world.year, "fall of the government", name, max(0, chance)):
            votes, p = world.votes(name), world.players[name]
            by = max(SIDES, key=lambda side: votes[side.against] * (p[side.against] - 50))
            _fall(world, name, by, said[by])


def _felt(world: World, better: float, most: float | None = None) -> float:
    """What a better or a worse year does, in points. A loss turns more away than a gain brings back."""
    rule = world.rules["quality"]
    if better >= 0:
        return -min(rule["gain_most"], rule["gain"] * better)
    return min(most or world.rules["people"]["most"], -rule["loss"] * better)


def _of_life(world: World, turn: Turn, name: str) -> dict[str, float]:
    """People compare their life with their own last year, so a rich region has as much to lose as a poor one."""
    then, now = world.ledgers[max(world.ledgers)][name]["quality"], world.value(name, "quality")
    if then is None or now is None:
        return {}
    # In the first year of a war at home they blame the attacker too.
    new = any(war["place"] == name and war["since"] == world.year for war in map(world.wars.get, turn.wars))
    points = _felt(world, now - then, world.rules["quality"]["attacked"] if new else None)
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


def _fall(world: World, name: str, by: Side, because):
    """A new government takes over. The policies end, except a policy that a winner set. The anger goes back.

    After strong control, the old government does not go in peace: a war starts inside the region."""
    text = f"The {by.who} of {name} bring down their government. A new one takes over, and the old policies end."
    event = world.tell("fall", text, because=[because], player=name, by=by.who)
    for key, item in world.policies_of(name).items():
        if not item["set_by"]:
            policies.end(world, key, "the government fell", event)
    for side in SIDES:
        now = min(world.players[name][side.against], side.level(world, name))
        world.set(f"players/{name}/{side.against}", now, text, [event])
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
