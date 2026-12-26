"""Force, reach, wars between players, and the spoils that a winner takes. RULES.md, Rule 6.

A war has a place: the region that is attacked, or the region that an attacker wants to free. It
goes on each year with no new order, until somebody wins, the attacker stops or both agree to a
ceasefire. `force.py` finds the orders that start a war.
"""

from aiun.replies import Aim, Invest
from aiun.rules import people, policies
from aiun.rules.ledger import for_other, growth_from
from aiun.rules.turn import Turn, join
from aiun.world import World

PARTS = ("population", "gdp", "energy", "co2", "food_total")  # what a territory takes with it


# ---------------------------------------------------------------- force and reach


def power(world: World, player: str, place: str, enemy: str | None = None) -> float:
    """The force that a player can use in a region. It has no bases there against its host."""
    p = world.players[player]
    if player == place:
        return p["force"]
    bases = [item["bases"] for item in world.in_force("treaty").values() if item.get("bases")]
    hosts = {item["host"] for item in bases if item["player"] == player and item["host"] != enemy}
    return p["force"] * min(1, p["reach"] + world.rules["force"]["base"] * len(hosts))


def chance(attack: float, defence: float) -> float:
    """The chance that the attack wins, if the war is decided."""
    return attack**2 / (attack**2 + defence**2) if attack else 0


def arm(world: World):
    """Force moves to the level of spending, and reach grows or falls. GDP here includes tribute."""
    rule = world.rules["force"]
    for name in world.alive:
        p, first = world.players[name], world.setup["players"][name]
        extra = policies.size_of(world, name, "armed forces", "spending")
        extra -= policies.size_of(world, name, "disarmament", "spending")
        spending = first["force"] * max(0, p["gdp"] + p["tribute"]) / first["gdp"] * (1 + extra / 100)
        world.set(f"players/{name}/force", p["force"] + (spending - p["force"]) * rule["pace"], "military spending")
        more = policies.size_of(world, name, "reach", "reach")
        least = min(p["reach"], first["reach"] * rule["reach_least"])
        reach = p["reach"] + more if more else max(least, p["reach"] - rule["reach_loss"])
        world.set(
            f"players/{name}/reach", min(reach, max(p["reach"], rule["reach_most"])), "ships, aircraft and supply"
        )


def outlook(world: World) -> list[str]:
    """In words: who can expect to win a war against whom, alone and against two defenders."""
    lines = []
    for me in world.alive:
        for target in world.others(me):
            attack, defence = power(world, me, target, target), world.players[target]["force"]
            line = f"{me} against {target}: {_expects(chance(attack, defence))}."
            helpers = {name: power(world, name, target, me) for name in world.others(me) if name != target}
            if helpers:
                best = max(helpers, key=helpers.get)
                line += f" If {best} also defends: {_expects(chance(attack, defence + helpers[best]))}."
            lines.append(line)
    return lines


def _expects(share: float) -> str:
    words = {0.9: "victory is almost certain", 0.65: "victory is likely", 0.35: "the result is open",
             0.1: "defeat is likely"}  # fmt: skip
    return next((text for least, text in words.items() if share >= least), "defeat is almost certain")


# ---------------------------------------------------------------- the course of a war


def active(world: World) -> dict[str, dict]:
    return {key: war for key, war in world.wars.items() if war["until"] is None}


def find(world: World, number) -> str | None:
    """The key of an active war from its public number."""
    return next((key for key, war in active(world).items() if war["number"] == number), None)


def between(world: World, a: str, b: str) -> bool:
    """Do these two fight each other now?"""
    return any({a, b} & set(war["attackers"]) and {a, b} & set(war["defenders"]) for war in active(world).values()
               if {a, b} <= {*war["attackers"], *war["defenders"]})  # fmt: skip


def go_on(world: World, turn: Turn):
    """A war needs no new order. First we see who leaves it."""
    for key, war in active(world).items():
        attacker, target = war["attacker"], war["target"]
        fighters = [*war["attackers"], *war["defenders"]]
        acts = {(me, item.act) for me, sealed in turn.sealed.items() for item in sealed.peace
                if item.act in ("withdraw", "surrender") and item.to in fighters}  # fmt: skip
        if not {attacker, target, war["place"]} <= set(world.alive):
            _end(world, key, "Nobody is left to fight", None)
        elif any(item["since"] == world.year for item in world.in_force("ceasefire", attacker, target).values()):
            _end(world, key, "Both sides agree to a ceasefire", None)
        elif (target, "surrender") in acts or ((target, "withdraw") in acts and target != war["place"]):
            _win(world, turn, key, "attackers")
        elif (attacker, "surrender") in acts:
            _win(world, turn, key, "defenders")
        elif (attacker, "withdraw") in acts:
            _end(world, key, f"{attacker} stops and gets nothing", None)
        else:
            leaving = {name for name, _ in acts} - {attacker, target}
            for side in ("attackers", "defenders"):
                stay = [name for name in war[side] if name in world.alive and name not in leaving]
                world.set(f"wars/{key}/{side}", stay, "who still fights")
            text = f"The war of {attacker} against {target} goes on."
            turn.wars[key] = world.tell("war", text, war=key, players=[*war["attackers"], *war["defenders"]])


def start(world: World, turn: Turn, attacker: str, target: str, aims: list[Aim], why: str, event, damage=True):
    """Start a war, or name the aims of a war that already runs."""
    for key, war in active(world).items():
        if (war["attacker"], war["target"]) == (attacker, target):
            if aims:
                world.set(f"wars/{key}/aims", [aim.model_dump() for aim in aims], "new aims", [event])
            return
    place = next((aim.region for aim in aims if aim.aim == "freedom"), target)
    key = f"{attacker} against {target}, {world.year}"
    wanted = f" The aim: {join(map(str, aims))}." if aims else ""
    text = f"{attacker} and {target} are at war: {why}.{wanted}"
    told = world.tell("war", text, None, [event], war=key, players=[attacker, target])
    item = {"number": told.public, "attacker": attacker, "target": target, "place": place,
            "attackers": [attacker], "defenders": [target], "aims": [aim.model_dump() for aim in aims],
            "since": world.year, "until": None, "result": None}  # fmt: skip
    world.set(f"wars/{key}", item, "war", [told])
    if damage:
        turn.wars[key] = told


def join_war(world: World, turn: Turn, me: str, enemy: str, number: int, event):
    """Add a player to the side that fights against `enemy`."""
    if not (key := find(world, number)):  # it ended this year
        return
    war = world.wars[key]
    side = "defenders" if enemy in war["attackers"] else "attackers"
    text = f"{me} joins the war #{number} against {enemy}."
    told = world.tell("war", text, None, [event], war=key, players=[me, enemy])
    world.set(f"wars/{key}/{side}", list(dict.fromkeys([*war[side], me])), text, [told])


def _sides(world: World, war: dict) -> tuple[dict, dict]:
    """The power of each player where the war happens."""
    place = war["place"]
    return (
        {name: power(world, name, place, war["target"]) for name in war["attackers"]},
        {name: power(world, name, place, war["attacker"]) for name in war["defenders"]},
    )


def damage(world: World, turn: Turn):
    """What each year of a war costs: the place, each player that sends force, and everybody's trade."""
    rule, deaths = world.rules["war"], world.rules["deaths"]
    for key, event in turn.wars.items():
        war = world.wars[key]
        place, what = war["place"], f"war of {war['attacker']} against {war['target']}"
        attack, defence = _sides(world, war)
        for side, other in ((attack, defence), (defence, attack)):
            own, enemy = sum(side.values()), sum(other.values())
            for name in side:
                if name != place:
                    ratio = enemy / own if own else rule["sent_most"]
                    turn.growth[name].append((-min(rule["sent_most"], rule["sent"] * ratio), what, event))
                    turn.deaths[name].append((world.players[name]["population"] * deaths["sent"] / 100, what, event))
        people_there = world.players[place]["population"]
        turn.growth[place].append((-rule["growth"], what, event))
        turn.food_lost[place].append((rule["food"], what, event))
        turn.deaths[place].append((people_there * deaths["war"] / 100, what, event))
        people.displace(world, place, people_there * rule["displaced"] / 100, what, event)
        for name in world.alive:
            if name not in (place, *attack, *defence):
                lost = world.rules["trade"]["target"] * world.part_of_world(place)
                turn.growth[name].append((-lost, f"lost trade, {what}", event))


def decide(world: World, turn: Turn):
    """At the end of the year: does somebody win? Not in the first year, so that others can join in time."""
    decided = world.rules["war"]["decided"]
    for key in list(turn.wars) if world.rules["chance"] else []:
        if world.wars[key]["since"] == world.year:
            continue
        attack, defence = _sides(world, world.wars[key])
        share = chance(sum(attack.values()), sum(defence.values()))
        chances = {"attackers": decided * share, "defenders": decided * (1 - share)}
        winner = world.dice.pick(world.year, "result of the war", key, chances, "the war goes on")
        if winner in chances:
            _win(world, turn, key, winner)


def _end(world: World, key: str, why: str, result: str | None):
    war = world.wars[key]
    text = f"The war of {war['attacker']} against {war['target']} is over. {why}."
    event = world.tell("war", text, war=key, players=[*war["attackers"], *war["defenders"]], result=result)
    world.set(f"wars/{key}/until", world.year, why, [event])
    world.set(f"wars/{key}/result", result, why, [event])
    return event


def _win(world: World, turn: Turn, key: str, winner: str):
    """The losers keep a part of the force that they used. If the attackers win, they take the spoils."""
    war = world.wars[key]
    attack, defence = _sides(world, war)
    winners, losers = (attack, defence) if winner == "attackers" else (defence, attack)
    event = _end(world, key, f"{join(winners)} {'win' if len(winners) > 1 else 'wins'}", winner)
    for name, used in losers.items():
        left = world.players[name]["force"] - used * (1 - world.rules["war"]["left"])
        world.set(f"players/{name}/force", left, "a lost war", [event])
    if winner == "attackers":
        total = sum(attack.values())
        shares = {name: used / total for name, used in attack.items()} if total else {war["attacker"]: 1}
        for aim in war["aims"]:
            take(world, turn, shares, war["target"], Aim.model_construct(**aim), event)


# ---------------------------------------------------------------- the spoils


def take(world: World, turn: Turn, shares: dict[str, float], loser: str, aim: Aim, event):
    """Give one aim to the winners, after a war or after a demand that the loser accepted."""
    if aim.aim == "freedom":
        for number, item in world.spoils_from(aim.region).items():
            if loser in item["shares"]:
                _let_go(world, number, f"{join(shares)} {'free' if len(shares) > 1 else 'frees'} {aim.region}", event)
        return
    for number, item in world.spoils_from(loser).items():  # a new winner takes the place of the old one
        if item["aim"] == aim.aim:
            _let_go(world, number, "another winner takes its place", event)
    size = world.rules["spoils"].get(aim.aim)
    text = {
        "tribute": f"{loser} pays up to {size}% of its GDP each year to {join(shares)}.",
        "resources": f"{join(shares)} {'take' if len(shares) > 1 else 'takes'} mines, oil fields and ports of {loser}.",
        "territory": f"{size}% of the land of {loser}, with its people, goes to {join(shares)}.",
        "terms": f"{join(shares)} {'set' if len(shares) > 1 else 'sets'} a policy for {loser}, and {loser} cannot "
        f"change it: {aim.into}, {aim.size}.",
    }[aim.aim]
    told = world.tell("spoils", text, because=[event], loser=loser, winners=list(shares), aim=aim.aim)
    item = {"aim": aim.aim, "loser": loser, "shares": shares, "since": world.year, "status": "held", "policy": None,
            "parts": {}}  # fmt: skip
    if aim.aim == "territory":
        for name, share in shares.items():
            before = world.players[name]["population"]
            item["parts"][name] = _cede(world, loser, name, dict.fromkeys(PARTS, share * size / 100), text, told)
            turn.taken[name] += world.players[name]["population"] - before
    if aim.aim == "terms":
        words = f"{join(shares)} won the right to set this policy."
        form = Invest.model_construct(verb="invest", into=aim.into, size=aim.size, words=words)
        policies.start(world, loser, form, told, set_by=next(iter(shares)))
        item["policy"] = policies.name(loser, form)
    world.set(f"spoils/{told.public}", item, text, [told])


def _cede(world: World, source: str, to: str, parts: dict[str, float], why: str, event) -> dict[str, float]:
    """Move a share of a region to another player. Give back the share of the new owner that this is."""
    shares = {}
    for part, share in parts.items():
        moved = world.players[source][part] * share
        if part == "population":  # a group stays where it is
            moved = min(moved, people.in_no_group(world, source))
        world.set(f"players/{source}/{part}", world.players[source][part] - moved, why, [event])
        world.set(f"players/{to}/{part}", world.players[to][part] + moved, why, [event])
        shares[part] = moved / world.players[to][part] if world.players[to][part] else 0
    return shares


def _let_go(world: World, number: str, why: str, event, winner: str | None = None):
    """End the spoils, or the part of one winner."""
    item = world.spoils[number]
    leaving = [winner] if winner else list(item["shares"])
    text = f"{join(leaving)} no longer {'holds' if len(leaving) == 1 else 'hold'} the {item['aim']} of #{number} "
    text += f"over {item['loser']}: {why}."
    told = world.tell("spoils", text, because=[event] if event else [], loser=item["loser"], winners=leaving)
    for name in leaving if item["aim"] == "territory" else ():
        if name in world.alive and item["loser"] in world.alive:
            _cede(world, name, item["loser"], item["parts"][name], text, told)
    shares = {name: share for name, share in item["shares"].items() if name not in leaving}
    world.set(f"spoils/{number}/shares", shares, text, [told])
    if not shares:
        world.set(f"spoils/{number}/status", f"ended in {world.year}", text, [told])
        if item["policy"]:
            world.set(f"policies/{item['policy']}/set_by", None, text, [told])


def give_up(world: World, turn: Turn):
    for me, sealed in turn.sealed.items():
        for item in sealed.peace:
            if item.act == "give up":
                _let_go(world, str(item.matter), "it gives them up", None, me)


def hold(world: World, turn: Turn):
    """Do the winners still control the losers? A revolt or a stronger army ends the spoils."""
    for loser in world.players:
        held = world.spoils_from(loser)
        if not held:
            continue
        revolt = loser in turn.revolts and world.dice.happens(
            world.year, "end of the spoils", loser, world.rules["spoils"]["revolt"]
        )
        for number, item in held.items():
            winners = [name for name in item["shares"] if name in world.alive]
            if revolt:
                _let_go(world, number, "the people rise", turn.revolts[loser])
            elif sum(power(world, name, loser, loser) for name in winners) < world.players[loser]["force"]:
                _let_go(world, number, f"the force of {loser} is now greater", None)


def _willing(world: World, loser: str) -> float:
    """The part of the spoils that a winner gets. People who are against their government do not work for it."""
    return 1 - world.players[loser]["against"] / 100


def collect(world: World, turn: Turn):
    """What the resources give this year. `pay_tribute` follows when the GDP of the year is known."""
    for number, item in world.spoils.items():
        if item["aim"] == "resources" and item["status"] == "held":
            event, loser = world.record.public[int(number)], item["loser"]
            paid = world.rules["spoils"]["resources"] * _willing(world, loser)
            turn.growth[loser].append((-growth_from(world, paid), f"resources of #{number}", event))
            for name, share in item["shares"].items():
                gain = growth_from(world, for_other(world, paid * share, loser, name))
                turn.growth[name].append((gain, f"resources of #{number}", event))


def pay_tribute(world: World):
    balance = dict.fromkeys(world.players, 0)
    for item in world.spoils.values():
        if item["aim"] == "tribute" and item["status"] == "held":
            loser = item["loser"]
            paid = world.players[loser]["gdp"] * world.rules["spoils"]["tribute"] / 100 * _willing(world, loser)
            for name, share in item["shares"].items():
                balance[name] += paid * share
                balance[loser] -= paid * share
    for name, amount in balance.items():
        world.set(f"players/{name}/tribute", amount, "the tribute of this year")
