"""Displaced people, hunger and wars inside regions. RULES.md, Rules 6 and 8.

A group shares an origin, a place, a year and a cause. Offers, requests and refusals move
nobody. Only `_move` changes where people count.
"""

from collections import defaultdict

from aiun.rules.turn import Turn, join, persons, quote
from aiun.world import World

PROTECTION = {
    "grant": "grants protection",
    "temporary": "grants temporary protection",
    "refuse": "refuses protection",
    "defer": "defers its decision on protection",
}
RETURN = {"help": "helps with its return", "obstruct": "obstructs its return"}

# How a group moves, and what is true for it afterwards.
OFFERED = ("to places on offer", {"needs_place": False, "wants": "to stay"})
UNINVITED = ("with no invitation", {"needs_place": True, "protection": "asked"})
RETURNED = ("home, by its own choice", {"needs_place": False, "protection": None, "wants": "to stay"})
FORCED = ("by force", {"needs_place": True, "protection": None})


def about(world: World, number: str) -> str:
    group = world.groups[number]
    return f"group #{number} ({persons(group['size'])} from {group['origin']}, in {group['at']})"


def displace(world: World, player: str, million: float, cause: str, *because):
    """New displaced people in a region. A person is in one group at most, so nobody counts twice."""
    in_groups = sum(group["size"] for group in world.groups.values() if group["at"] == player)
    million = min(million, world.players[player]["population"] - in_groups)
    if million <= 0:
        return
    event = world.tell("displaced", f"{persons(million)} in {player} lose their homes: {cause}.", because=because)
    group = {"origin": player, "at": player, "size": million, "year": world.year, "cause": cause, "needs_place": True,
             "wants": "a place", "danger": "", "protection": None, "works": False}  # fmt: skip
    world.set(f"groups/{event.public}", group, cause, [event])


def leave_alive(world: World, player: str, million: float, reason: str, event):
    """The people who are left in a region after an attack or a move. With fewer than 10,000, nobody can act."""
    empty = million < 0.01
    world.set(f"players/{player}/population", 0 if empty else million, reason, [event])
    if empty:
        world.tell("empty region", f"Nobody is left in {player}. It takes no more turns.", because=[event])
        for number, group in world.groups.items():
            if group["at"] == player:
                world.set(f"groups/{number}/size", 0, "an empty region", [event])


def answer_groups(world: World, turn: Turn):
    """What each player decides about a group. Nobody moves yet."""
    for me, sealed in turn.sealed.items():
        for answer in sealed.people:
            number, said = str(answer.group), []
            if world.groups[number]["at"] == world.groups[number]["origin"] == me:  # no rule gives a place at home
                answer = answer.model_copy(update={"places": None, "protection": None, "returning": None})
            if answer.places is not None:
                said.append(f"offers places for {persons(answer.places)}" if answer.places else "offers no places")
            said += [PROTECTION[answer.protection]] if answer.protection else []
            said += [RETURN[answer.returning]] if answer.returning else []
            decision = join(said) or ("" if answer.words else "takes no decision")
            text = f"{me}, about {about(world, number)}:{f' it {decision}.' if decision else ''}{quote(answer.words)}"
            event = world.tell("policy", text, actor=me, group=number, places=answer.places)
            if answer.protection:
                world.set(f"groups/{number}/protection", answer.protection, text, [event])
                safe = answer.protection in ("grant", "temporary")
                world.set(f"groups/{number}/needs_place", not safe, text, [event])
            if answer.places:
                turn.places[number][me] = (answer.places, event)


def move(world: World, turn: Turn):
    """The moves of the year. A group moves once a year at most."""
    requests = [(ruling, _request(world, ruling)) for ruling in turn.decision.groups]

    for ruling, event in turn.rulings.values():
        for effect in ruling.effects if ruling.happens else []:
            if effect.kind == "forced move":
                group = str(effect.group)
                _move(world, turn, group, effect.player, world.groups[group]["size"], FORCED, event)

    for ruling, event in requests:
        group = world.groups[str(ruling.group)]
        if ruling.goes_to == group["origin"]:
            _move(world, turn, str(ruling.group), ruling.goes_to, group["size"], RETURNED, event)

    for number, offers in turn.places.items():
        group, offers = world.groups[number], {host: offer for host, offer in offers.items() if host in world.alive}
        if not offers or number in turn.moved or not group["needs_place"] or group["wants"] != "a place":
            continue
        share = min(1, group["size"] / sum(places for places, _ in offers.values()))
        for host, (places, event) in offers.items():
            _move(world, turn, number, host, places * share, OFFERED, event, again=True)

    for ruling, event in requests:
        group = world.groups[str(ruling.group)]
        if ruling.goes_to and ruling.goes_to != group["origin"]:
            size = group["size"] * world.rules["uninvited_share"]
            _move(world, turn, str(ruling.group), ruling.goes_to, size, UNINVITED, event)


def _request(world: World, ruling):
    """Record what a group asks for. The next dispatch carries it."""
    number = str(ruling.group)
    danger = f" It reports danger: {ruling.danger}" if ruling.danger else ""
    text = f"{about(world, number)} wants {ruling.wants}. {ruling.account}{danger}"
    cited = [world.record.public[n] for n in ruling.cites]
    event = world.tell("request", text[0].upper() + text[1:], because=cited, actor="referee", group=number)
    world.set(f"groups/{number}/wants", ruling.wants, "the choice of the group", [event])
    world.set(f"groups/{number}/danger", ruling.danger, "a report of the group", [event])
    return event


def _move(world: World, turn: Turn, number: str, to: str, million: float, how: tuple, event, again=False):
    """Move a group, or a part of it. A part becomes a new group with the same origin."""
    group = world.groups[number]
    source, (manner, status) = group["at"], how
    if million <= 0 or source == to or to not in world.alive or (number in turn.moved and not again):
        return
    whole = million > group["size"] - 1e-9
    million = min(million, group["size"])
    text = f"{persons(million)} of group #{number}, from {group['origin']}, move from {source} to {to}, {manner}."
    facts = {"group": number, "origin": group["origin"], "source": source, "to": to, "people": million, "how": manner}
    told = world.tell("move", text, because=[event], **facts)
    moved = number if whole else str(told.public)
    if not whole:
        world.set(f"groups/{number}/size", group["size"] - million, text, [told])
    world.set(f"groups/{moved}", {**group, "at": to, "size": million, "works": False, **status}, text, [told])
    turn.moved |= {number, moved}
    turn.newcomers[to] += million * (to != group["origin"])
    world.set(f"players/{to}/population", world.players[to]["population"] + million, text, [told])
    leave_alive(world, source, world.players[source]["population"] - million, text, told)


# ---------------------------------------------------------------- hunger and wars inside regions


def shortage(world: World, name: str) -> float:
    """How far the food is below enough, or below its value of 1997 if that was lower. In steps of 100 kcal."""
    limit = min(world.rules["food"]["enough"], world.setup["players"][name]["food"])
    return max(0, limit - world.players[name]["food"]) / 100


def hunger(world: World, turn: Turn):
    """Below enough food, people lose their homes. The trend already holds the deaths by hunger of 1997."""
    rule = world.rules["food"]
    for name in world.alive:
        p = world.players[name]
        below = max(0, rule["enough"] - p["food"]) / 100
        displace(world, name, p["population"] * rule["displaced"] / 100 * below, "hunger")
        dead = p["population"] * world.rules["deaths"]["hunger"] / 100 * shortage(world, name)
        turn.deaths[name].append((dead, "hunger", None))


def die_without_a_place(world: World, turn: Turn):
    share = world.rules["deaths"]["no_place"] / 100
    for number, group in world.groups.items():
        if group["needs_place"] and group["size"]:
            turn.deaths[group["at"]].append((group["size"] * share, "no place to live", None))
            world.set(f"groups/{number}/size", group["size"] * (1 - share), "deaths with no place to live")


def bury(world: World, turn: Turn):
    """Take the deaths of the year from the population, one time. Fewer people make less food and less GDP."""
    for name in world.players:
        causes = defaultdict(float)
        for million, why, _ in turn.deaths[name]:
            causes[why] += million
        p, dead = world.players[name], sum(causes.values())
        housed = sum(group["size"] for group in world.groups.values() if group["at"] == name)
        dead = min(dead, p["population"] - housed)  # the groups lost their own dead before
        world.set(f"players/{name}/deaths", dead + turn.killed[name], "the deaths of this year")
        if not dead:
            continue
        told = ", ".join(f"{why} ({persons(million)})" for why, million in causes.items() if million)
        events = list(dict.fromkeys(event.id for _, _, event in turn.deaths[name] if event))
        text = f"{persons(dead)} die in {name}. Causes: {told}."
        event = world.tell("deaths", text, because=events, player=name, dead=dead)
        share = dead / p["population"]
        world.set(f"players/{name}/food_total", p["food_total"] * (1 - share), "fewer people make food", [event])
        turn.gdp_lost[name] += (100 - turn.gdp_lost[name]) * share
        leave_alive(world, name, p["population"] - dead, "deaths", event)


def wars_inside(world: World, turn: Turn):
    """Draw for a new war inside each region: the more people are against the government, the more likely it is.

    Its damage starts next year.
    """
    if not world.rules["chance"]:
        return
    rule = world.rules["internal_war"]
    for name in world.alive:
        p = world.players[name]
        if p["internal_war_until"] >= world.year:
            continue
        chance = rule["chance"] / 100 * (p["against"] / 100) ** 2
        if world.dice.happens(world.year, "war inside the region", name, min(1, chance)):
            event = world.tell("war inside", f"A war starts inside {name}.", player=name)
            turn.revolts[name] = event
            world.set(f"players/{name}/internal_war_until", world.year + rule["years"], "a new war", [event])


def damage_inside(world: World, turn: Turn):
    """The damage of the wars that started inside regions in earlier years."""
    rule = world.rules["internal_war"]
    for name in world.alive:
        until = world.players[name]["internal_war_until"]
        if until >= world.year:
            event = world.tell("war inside", f"The war inside {name} goes on.", player=name)
            turn.growth[name].append((-rule["growth"], "war inside the region", event))
            displace(world, name, rule["displaced"], "war inside the region", event)
            dead = world.players[name]["population"] * world.rules["deaths"]["inside"] / 100
            turn.deaths[name].append((dead, "war inside the region", event))
        elif until and until == world.year - 1:
            world.tell("war inside", f"The war inside {name} is over.", player=name)
