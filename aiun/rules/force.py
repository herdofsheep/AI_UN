"""Deliveries, clashes, the orders that start a war, and nuclear attacks. RULES.md, Rule 6.

Only orders start a clash or a war. Words, refusals and broken promises stay in the record.
"""

from collections import defaultdict

from aiun.replies import Aid, Force
from aiun.rules import people, policies, war
from aiun.rules.agreements import breach
from aiun.rules.ledger import move_land
from aiun.rules.turn import Delivery, Turn, join, persons
from aiun.world import World

# ---------------------------------------------------------------- deliveries of food


def list_deliveries(world: World, turn: Turn):
    """The food on its way this year. The referee says for each one what stops it."""
    for number, item in world.in_force("trade agreement").items():
        if item["food"]:
            sender = item["food"]["sender"]
            receiver = next(p for p in item["parties"] if p != sender)
            turn.deliveries[number] = Delivery(sender, receiver, item["food"]["size"], item["words"])
    ordered = {policies.name(order.player, order.form) for order in turn.orders.values()
               if isinstance(order.form, Aid) and policies.is_policy(order.form)}  # fmt: skip
    for key, item in world.policies.items():
        form, me = item["form"], item["author"]
        if item["status"] == "active" and form.get("gift") == "food" and key not in ordered:
            if {me, form["to"]} <= set(world.alive):
                turn.deliveries[key] = Delivery(me, form["to"], item["size"], item["words"], key)
    for label, order in turn.orders.items():
        if isinstance(order.form, Aid) and order.form.gift == "food" and order.form.size != "none":
            turn.deliveries[label] = Delivery(order.player, order.form.to, order.form.size, order.form.words)


def deliver(world: World, turn: Turn):
    for ruling in turn.decision.deliveries:
        delivery, readers, because = turn.deliveries[ruling.delivery], None, _events(world, turn, ruling)
        if ruling.delivery in turn.rulings:  # aid. A secret gift stays with those who see the order
            order, sent = turn.rulings[ruling.delivery]
            readers = None if sent.public else sent.readers
            if not order.happens:
                continue
        if delivery.policy:
            policy = world.policies[delivery.policy]
            if policy["status"] != "active":  # the referee stopped it
                continue
            readers, because = policy["readers"], [policy["event"], *because]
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

    war.go_on(world, turn)
    clashes = defaultdict(list)  # pair and dispute: events
    for label, (pair, dispute) in force.items():
        me, form, event = turn.orders[label].player, turn.orders[label].form, turn.rulings[label][1]
        item = world.disputes[dispute]
        if form.size == "large" and form.war:
            war.join_war(world, turn, me, form.target, form.war, event)
        elif form.size == "large":
            war.start(world, turn, me, form.target, form.aims, "an open war", event)
        elif form.size == "medium" and world.year - 1 in item["clashes"] and not war.between(world, *pair.split("–")):
            first = item["orders"][0].rsplit(" ", 1)[0]  # the player that used force first is the attacker
            war.start(world, turn, first, world.other_of(pair, first), [], "force again over a clash", event)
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

    if len(turn.wars) > 1:
        world.tell("world war", f"{len(turn.wars)} wars between players at the same time: a world war.")
    for (pair, dispute), events in clashes.items():
        if not war.between(world, *pair.split("–")):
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


def _quiet(world: World, turn: Turn, active: set[str]):
    """A clash ends when neither side uses force over it in the next year. The argument can last."""
    for key, item in world.disputes.items():
        if world.year - 1 in item["clashes"] and key not in active and not war.between(world, *item["pair"].split("–")):
            sides = join(item["pair"].split("–"))
            event = world.tell("clash", f"{sides} used no force over #{item['matter']} this year. The clash is over.")
            world.set(f"disputes/{key}/open", False, "a quiet year", [event])


def _add(world: World, dispute: str, event, **items):
    for name, item in items.items():
        held = world.disputes[dispute][name]
        if item not in held:
            world.set(f"disputes/{dispute}/{name}", [*held, item], "the dispute goes on", [event])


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
        gdp = max(loss.gdp, 100 * (1 - share))  # the dead make nothing
        text = f"{name} loses {persons(loss.dead)} dead and {gdp:.3g}% of its GDP. {decision.reason}"
        event = world.tell("nuclear losses", text, None, events, "referee", **loss.model_dump() | {"gdp": gdp})
        for number, group in world.groups.items():
            if group["at"] == name:
                world.set(f"groups/{number}/size", group["size"] * share, "survivors", [event])
        world.set(f"players/{name}/food_total", p["food_total"] * share, "fewer people make food", [event])
        people.leave_alive(world, name, alive, "nuclear attack", event)
        turn.gdp_lost[name] = gdp
        turn.killed[name] = loss.dead
        turn.food_lost[name].append((loss.food, "nuclear attack", event))
        for land, points in loss.land.items():
            move_land(world, name, land, "other", points, "nuclear attack", event, for_ever=True)
        people.displace(world, name, loss.displaced, "nuclear attack", event)
    for pair, word in decision.pairs.items():
        world.set(f"pairs/{pair}/word", word, "the referee, after a nuclear attack", events)
        world.set(f"pairs/{pair}/year", world.year, "the referee, after a nuclear attack", events)
        a, b = pair.split("–")
        if word.strip().lower() == "war" and not war.between(world, a, b) and {a, b} <= set(world.alive):
            first = next((event.actor for event in events if event.actor in (a, b)), a)
            other = world.other_of(pair, first)  # the referee gave the losses of this year
            war.start(world, turn, first, other, [], "a nuclear attack", events[0], damage=False)
