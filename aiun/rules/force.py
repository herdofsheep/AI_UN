"""Deliveries, clashes, wars between players and nuclear attacks. RULES.md, Rule 6.

Only orders start a clash or a war. Words, refusals and broken promises stay in the record.
"""

from collections import defaultdict

from aiun.replies import Aid, Force
from aiun.rules import people
from aiun.rules.agreements import breach
from aiun.rules.ledger import move_land
from aiun.rules.turn import Delivery, Turn, join, persons
from aiun.world import World

LEVELS = ("Low", "Medium", "High", "Very high")


# ---------------------------------------------------------------- deliveries of food


def list_deliveries(world: World, turn: Turn):
    """The food on its way this year. The referee says for each one what stops it."""
    for number, item in world.in_force("trade agreement").items():
        if item["food"]:
            sender = item["food"]["sender"]
            receiver = next(p for p in item["parties"] if p != sender)
            turn.deliveries[number] = Delivery(sender, receiver, item["food"]["size"], item["words"])
    for label, order in turn.orders.items():
        if isinstance(order.form, Aid) and order.form.gift == "food":
            turn.deliveries[label] = Delivery(order.player, order.form.to, order.form.size, order.form.words)


def deliver(world: World, turn: Turn):
    for ruling in turn.decision.deliveries:
        delivery, readers, because = turn.deliveries[ruling.delivery], None, _events(world, turn, ruling)
        if ruling.delivery in turn.rulings:  # aid. A secret gift stays with those who see the order
            order, sent = turn.rulings[ruling.delivery]
            readers = None if sent.public else sent.readers
            if not order.happens:
                continue
        arrives = not ruling.stopped_by
        result = "arrives" if arrives else f"stays with {delivery.sender}"
        text = f"The food from {delivery.sender} to {delivery.receiver} {result}. {ruling.account}"
        event = world.tell("delivery", text, readers, because, "referee", delivery=ruling.delivery, arrives=arrives)
        if arrives:
            percent = world.rules["sizes"][delivery.size]["food"]
            turn.transfers.append((delivery.sender, delivery.receiver, percent, event))


def _events(world: World, turn: Turn, ruling) -> list:
    """The orders, agreements and facts behind a delivery, so that the record keeps them together."""
    numbers = [n for n in (ruling.delivery, *ruling.stopped_by, *map(str, ruling.cites)) if n.isdigit()]
    labels = [n for n in (ruling.delivery, *ruling.stopped_by, *ruling.forced_by) if n in turn.orders]
    return [world.record.public[int(n)] for n in numbers] + [turn.orders[n].event for n in labels]


# ---------------------------------------------------------------- clashes and wars


def resolve(world: World, turn: Turn):
    """Which orders meet, and what follows from the table in RULES.md, Rule 6."""
    force = {}  # label: pair and dispute, for each order of medium, large or nuclear force that takes place
    for label, (ruling, _) in turn.rulings.items():
        order = turn.orders[label]
        if isinstance(order.form, Force) and order.form.size != "small" and ruling.happens:
            pair = world.pair(order.player, order.form.target)
            force[label] = pair, _use_force(world, turn, pair, label)

    used = {pair for pair, _ in force.values()}
    new_wars, clashes = {}, defaultdict(list)  # pair: event / pair and dispute: events
    for label, (pair, dispute) in force.items():
        form, event = turn.orders[label].form, turn.rulings[label][1]
        renewed = world.year - 1 in world.disputes[dispute]["clashes"]
        if form.size == "large" or (form.size == "medium" and renewed):
            new_wars.setdefault(pair, ("an open war" if form.size == "large" else "force again over a clash", event))
        elif form.size == "medium" and form.how == "strike":
            clashes[pair, dispute].append(event)
    for ruling in turn.decision.deliveries:
        if ruling.delivery in turn.rulings and not turn.rulings[ruling.delivery][0].happens:
            continue
        for stop in ruling.stopped_by:
            for push in ruling.forced_by:
                if stop in force and push in force:
                    pair = world.pair(turn.orders[stop].player, turn.orders[push].player)
                    clashes[pair, _dispute(world, turn, pair, stop)] += [turn.rulings[stop][1], turn.rulings[push][1]]

    _wars(world, turn, used, new_wars)
    for (pair, dispute), events in clashes.items():
        if pair not in turn.wars:
            over = world.disputes[dispute]["matter"]
            event = world.tell("clash", f"{join(pair.split('–'))} clash over #{over}.", because=events, pair=pair)
            _add(world, dispute, event, clashes=world.year, numbers=str(event.public))
    _quiet(world, turn, {dispute for _, dispute in force.values()})


def _matter(turn: Turn, label: str) -> str:
    """The public number of the route, delivery, work or incident that an order of force is about."""
    matter = turn.rulings[label][0].matter or turn.orders[label].form.matter or label  # or the order opens a new one
    return str(turn.rulings[matter][1].public if matter in turn.rulings else matter)


def _dispute(world: World, turn: Turn, pair: str, label: str) -> str:
    """Find the dispute between a pair over the matter of this order, or open it."""
    matter = _matter(turn, label)
    for key, item in world.disputes.items():
        if item["pair"] == pair and matter in item["numbers"]:
            return key
    key = f"#{matter} {pair}"
    item = {"pair": pair, "matter": matter, "numbers": [matter], "orders": [], "claims": {}, "clashes": [],
            "last_force": None, "open": True}  # fmt: skip
    world.set(f"disputes/{key}", item, "a new dispute", [turn.rulings[label][1]])
    return key


def _use_force(world: World, turn: Turn, pair: str, label: str) -> str:
    """Note the use of force in its dispute, and check it against each ceasefire."""
    order, (_, event) = turn.orders[label], turn.rulings[label]
    dispute = _dispute(world, turn, pair, label)
    _add(world, dispute, event, orders=label, numbers=str(event.public))
    world.set(f"disputes/{dispute}/last_force", world.year, "an order of force", [event])
    world.set(f"disputes/{dispute}/open", True, "an order of force", [event])
    world.set(f"disputes/{dispute}/claims/{order.player}", order.form.words, "its own words", [event])
    for number, item in world.in_force("ceasefire", order.player, order.form.target).items():
        if item["matter"] is None or str(item["matter"]) in world.disputes[dispute]["numbers"]:
            breach(world, number, order.player, event)
    return dispute


def _wars(world: World, turn: Turn, used: set[str], new_wars: dict):
    """Start, continue and end wars. One quiet year ends a war."""
    for pair, war in world.wars.items():
        if war["until"] is None and pair in used:
            turn.wars[pair] = world.tell("war", f"The war between {join(pair.split('–'))} goes on.", pair=pair)
        elif war["until"] is None:
            text = f"{join(pair.split('–'))} did not use force this year. Their war is over. Their claims stay open."
            world.set(f"wars/{pair}/until", world.year, "a quiet year", [world.tell("war", text, pair=pair)])
    for pair, (why, event) in new_wars.items():
        if pair not in turn.wars:
            turn.wars[pair] = world.tell("war", f"{join(pair.split('–'))} are at war: {why}.", None, [event], pair=pair)
            _start_war(world, pair, turn.wars[pair])
    if len(turn.wars) > 1:
        world.tell("world war", f"{len(turn.wars)} wars between players at the same time: a world war.")


def _start_war(world: World, pair: str, event):
    before = world.wars.get(pair, {}).get("earlier", []) + ([world.wars[pair]["since"]] if pair in world.wars else [])
    world.set(f"wars/{pair}", {"since": world.year, "until": None, "earlier": before}, "war", [event])


def _quiet(world: World, turn: Turn, active: set[str]):
    """A clash ends when neither side uses force over it in the next year. The argument can last."""
    for key, item in world.disputes.items():
        if world.year - 1 in item["clashes"] and key not in active and item["pair"] not in turn.wars:
            sides = join(item["pair"].split("–"))
            event = world.tell("clash", f"{sides} used no force over #{item['matter']} this year. The clash is over.")
            world.set(f"disputes/{key}/open", False, "a quiet year", [event])


def _add(world: World, dispute: str, event, **items):
    for name, item in items.items():
        held = world.disputes[dispute][name]
        if item not in held:
            world.set(f"disputes/{dispute}/{name}", [*held, item], "the dispute goes on", [event])


def damage(world: World, turn: Turn):
    """The losses of each war, once for each year with force. Military levels are those at the start of the year."""
    rule = world.rules["war"]
    for pair, event in turn.wars.items():
        sides = pair.split("–")
        for me, other in (sides, sides[::-1]):
            if me in world.alive:
                weaker, what = LEVELS.index(turn.military[me]) < LEVELS.index(turn.military[other]), f"war with {other}"
                turn.growth[me].append((-rule["growth_weaker_side" if weaker else "growth"], what, event))
                turn.food_lost[me].append((rule["food"], what, event))
                people.displace(world, me, rule["displaced"], what, event)


# ---------------------------------------------------------------- nuclear attacks


def nuclear_attack(world: World, turn: Turn):
    """Apply the losses that the referee wrote, once. The rates then continue from what is left."""
    events = []
    for label, (ruling, event) in turn.rulings.items():
        me, form = turn.orders[label].player, turn.orders[label].form
        if isinstance(form, Force) and form.size == "nuclear" and ruling.happens:
            text = (
                f"{me} attacks {form.target} with nuclear weapons: {form.weapons} of {form.kilotons:,g} kilotons each."
            )
            events.append(world.tell("nuclear attack", text, because=[event], actor=me))
            left = world.warheads(me, reader=me) - form.weapons
            world.set(f"players/{me}/secret_warheads", 0, "an attack shows them", events[-1:])
            world.set(f"players/{me}/secret_known_by", [], "an attack shows them", events[-1:])
            world.set(f"players/{me}/warheads", left, "used in an attack", events[-1:])
    if not events:
        return
    decision = turn.decision.nuclear
    for loss in decision.losses:
        name, p = loss.player, world.players[loss.player]
        alive = p["population"] - loss.dead
        share = alive / p["population"]
        text = f"{name} loses {persons(loss.dead)} dead and {loss.gdp:g}% of its GDP. {decision.reason}"
        event = world.tell("nuclear losses", text, None, events, "referee", **loss.model_dump())
        for number, group in world.groups.items():
            if group["at"] == name:
                world.set(f"groups/{number}/size", group["size"] * share, "survivors", [event])
        world.set(f"players/{name}/food_total", p["food_total"] * share, "fewer people make food", [event])
        people.leave_alive(world, name, alive, "nuclear attack", event)
        turn.gdp_lost[name] = loss.gdp
        turn.food_lost[name].append((loss.food, "nuclear attack", event))
        for land, points in loss.land.items():
            move_land(world, name, land, "other", points, "nuclear attack", event, for_ever=True)
        people.displace(world, name, loss.displaced, "nuclear attack", event)
    for pair, word in decision.pairs.items():
        world.set(f"pairs/{pair}/word", word, "the referee, after a nuclear attack", events)
        world.set(f"pairs/{pair}/year", world.year, "the referee, after a nuclear attack", events)
        if word.strip().lower() == "war" and pair not in turn.wars:
            event = world.tell(
                "war", f"{join(pair.split('–'))} are at war: a nuclear attack.", because=events, pair=pair
            )
            _start_war(world, pair, event)
