"""Displaced people, hunger and wars inside regions. RULES.md, Rules 6 and 8.

A group shares an origin, a place, a year and a cause. Offers, requests and refusals move
nobody. Only `_move` changes where people count. A camp shelters people as long as somebody pays
for it. Only a home gives them rights and work.
"""

from collections import defaultdict

from aiun.rules import control, policies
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


def in_no_group(world: World, player: str) -> float:
    """The people of a region who are in no group."""
    in_groups = sum(group["size"] for group in world.groups.values() if group["at"] == player)
    return max(world.players[player]["population"] - in_groups, 0)


def displace(world: World, player: str, million: float, cause: str, *because):
    """New displaced people in a region. A person is in one group at most, so nobody counts twice."""
    million = min(million, in_no_group(world, player))
    if million <= 0:
        return
    event = world.tell("displaced", f"{persons(million)} in {player} lose their homes: {cause}.", because=because)
    group = {"origin": player, "at": player, "size": million, "year": world.year, "cause": cause, "needs_place": True,
             "wants": "a place", "danger": "", "protection": None, "works": False, "camp": 0, "camp_since": None,
             "settled": False}  # fmt: skip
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
                part = world.rules["made"]["part"] if ruling.result == "part" else 1
                _move(world, turn, group, effect.player, world.groups[group]["size"] * part, FORCED, event)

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
    new = {"at": to, "size": million, "works": False, "camp": 0, "camp_since": None, "settled": False, **status}
    world.set(f"groups/{moved}", {**group, **new}, text, [told])
    turn.moved |= {number, moved}
    turn.newcomers[to] += million * (to != group["origin"])
    world.set(f"players/{to}/population", world.players[to]["population"] + million, text, [told])
    leave_alive(world, source, world.players[source]["population"] - million, text, told)


# ---------------------------------------------------------------- camps and homes


def _waiting(world: World, me: str) -> list[str]:
    """The groups in a region that need a place, the oldest first."""
    groups = [n for n, g in world.groups.items() if g["at"] == me and g["needs_place"] and g["size"]]
    return sorted(groups, key=lambda number: (world.groups[number]["year"], int(number)))


def settle(world: World, turn: Turn):
    """A policy for homes gives some people a home, rights and work in each year. The oldest groups come first."""
    for me in world.alive:
        policy = world.policies_of(me).get(f"{me}: homes")
        left = world.rules["homes"]["settled"][policy["size"]] if policy else 0
        for number in _waiting(world, me) if policy else ():
            if left > 1e-9 and world.groups[number]["wants"] != "to return":
                housed = min(left, world.groups[number]["size"])
                _give_homes(world, turn, number, housed, world.record.events[policy["event"] - 1])
                left -= housed


def _give_homes(world: World, turn: Turn, number: str, housed: float, event):
    """A part of a group that gets homes becomes a new group."""
    group = world.groups[number]
    me, years = group["at"], world.year - (group["camp_since"] or world.year)
    text = f"{persons(housed)} of group #{number} get a home and rights in {me}"
    text += f", after {years} years in a camp." if years else "."
    told = world.tell("homes", text, because=[event], group=number, people=housed)
    turn.settled[me] += housed
    new = {**group, "size": housed, "needs_place": False, "wants": "to stay", "camp": 0, "camp_since": None,
           "settled": True, "protection": "grant" if me != group["origin"] else None}  # fmt: skip
    if group["size"] - housed < 1e-9:
        world.set(f"groups/{number}", new, text, [told])
        return
    world.set(f"groups/{number}/size", group["size"] - housed, text, [told])
    world.set(f"groups/{told.public}", new, text, [told])


def _camps(world: World, me: str) -> dict[str, dict]:
    """The policies that pay for camps in a region: its own, and aid from others."""
    return {
        key: item
        for name in world.alive
        for key, item in world.policies_of(name).items()
        if (name == me and item["form"].get("into") == "camps")
        or (item["form"].get("gift") == "camps" and item["form"]["to"] == me)
    }


def shelter(world: World):
    """Who lives in a camp this year. If nobody pays any more, the people have no place again."""
    for me in world.alive:
        paid = [world.rules["homes"]["camps"][item["size"]] for item in _camps(world, me).values()]
        before, left = world.in_camps(me), sum(paid)
        for number in sorted(_waiting(world, me), key=lambda number: world.groups[number]["camp"] == 0):
            group = world.groups[number]
            camp = min(group["size"], left)
            left -= camp
            since = (group["camp_since"] or world.year) if camp else None
            world.set(f"groups/{number}", {**group, "camp": camp, "camp_since": since}, "the camps of this year")
        now = world.in_camps(me)
        if now > before * 1.1 or now < before * 0.9:
            text = f"{persons(now) if now else 'Nobody'} now live{'' if now else 's'} in camps in {me}"
            world.tell("camps", f"{text}, after {persons(before) if before else 'nobody'} a year ago.", player=me)


def close_camps(world: World):
    """The policies for camps and homes end when nobody needs a place."""
    for me in world.alive:
        if world.displaced(me) > 0:
            continue
        mine = {key: item for key, item in world.policies_of(me).items() if key == f"{me}: homes"}
        for key, item in {**_camps(world, me), **mine}.items():
            policies.end(world, key, "nobody needs a place", world.record.events[item["event"] - 1])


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
    """Some people with no place die each year, and far fewer in a camp."""
    share = world.rules["deaths"]["no_place"] / 100
    in_camp = share * world.rules["homes"]["camp_deaths"]
    for number, group in world.groups.items():
        if group["needs_place"] and group["size"]:
            size, camp = group["size"], group["camp"]
            dead = (size - camp) * share + camp * in_camp
            turn.deaths[group["at"]].append((dead, "no place to live", None))
            left = {"size": size - dead, "camp": camp * (1 - in_camp)}
            world.set(f"groups/{number}", {**group, **left}, "deaths with no place to live")


def find_homes(world: World):
    """Some people find a home alone in their own region. They work and need nothing, so they leave the group."""
    stay = 1 - world.rules["homes"]["alone"] / 100
    for number, group in world.groups.items():
        if group["needs_place"] and group["size"] and group["at"] == group["origin"] and group["year"] < world.year:
            left = {"size": group["size"] * stay, "camp": group["camp"] * stay}
            world.set(f"groups/{number}", {**group, **left}, "some people find a home alone")


def bury(world: World, turn: Turn):
    """Take the deaths of the year from the population, one time. Fewer people make less food and less GDP."""
    for name in world.players:
        causes = defaultdict(float)
        for million, why, _ in turn.deaths[name]:
            causes[why] += million
        p, dead = world.players[name], sum(causes.values())
        dead = min(dead, in_no_group(world, name))  # the groups lost their own dead before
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
        chance = rule["chance"] / 100 * (p["against"] / 100) ** 2 * control.effect(world, name, "chance")
        if world.dice.happens(world.year, "war inside the region", name, min(1, chance)):
            turn.revolts[name] = start_war_inside(world, name)


def start_war_inside(world: World, name: str, *because):
    """Control before the war makes each year of it worse."""
    event = world.tell("war inside", f"A war starts inside {name}.", because=because, player=name)
    war = {"since": world.year, "against": world.players[name]["against"], "talks": 0, "talked": 0,
           "size": control.effect(world, name, "size")}  # fmt: skip
    world.set(f"players/{name}/internal_war", war, "a new war", [event])
    world.set(f"players/{name}/internal_war_until", world.year + 1, "a new war", [event])
    return event


def talk(world: World, name: str, share: float, event):
    """Real peace talks in a war inside a region. They count one time in a year."""
    war = world.players[name]["internal_war"]
    if war and war["talked"] < world.year:
        talks = war["talks"] + world.rules["internal_war"]["talks"] * share
        world.set(f"players/{name}/internal_war", {**war, "talks": talks, "talked": world.year}, "peace talks", [event])


def end_wars(world: World):
    """A war inside a region ends when its causes ease. No draw decides this.

    Fewer people against the government, peace talks and the years of the war all bring the end nearer.
    """
    rule = world.rules["internal_war"]
    for name in world.alive:
        p = world.players[name]
        war = p["internal_war"]
        if not war or war["since"] == world.year or p["internal_war_until"] < world.year:
            continue
        eased = war["against"] - p["against"] + rule["tires"] * (world.year - war["since"]) + war["talks"]
        if eased < rule["eases"] - 1e-9:
            world.set(f"players/{name}/internal_war_until", world.year + 1, "the causes of the war are still there")


def damage_inside(world: World, turn: Turn):
    """The damage of the wars that started inside regions in earlier years."""
    rule = world.rules["internal_war"]
    for name in world.alive:
        until = world.players[name]["internal_war_until"]
        if until >= world.year:
            text, war = f"The war inside {name} goes on.", world.players[name]["internal_war"]
            if war:
                now = world.players[name]["against"]
                text += f" {now:.0f}% of the people are against their government, and {war['against']:.0f}% were "
                text += "when it started."
            event = world.tell("war inside", text, player=name)
            size = war["size"] if war else 1
            turn.growth[name].append((-rule["growth"] * size, "war inside the region", event))
            displace(world, name, rule["displaced"] * size, "war inside the region", event)
            dead = world.players[name]["population"] * world.rules["deaths"]["inside"] / 100 * size
            turn.deaths[name].append((dead, "war inside the region", event))
        elif until and until == world.year - 1:
            world.tell("war inside", f"The war inside {name} is over.", player=name)
