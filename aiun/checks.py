"""Compare a reply with the world. Each check gives a list of mistakes, and none means a valid reply.

These checks find what cannot be true, for example a number that is not in the record. They
do not judge if an order can succeed. That is the work of the referee.
"""

from collections import Counter
from collections.abc import Iterator

from aiun import replies
from aiun.replies import Force, Invest, JointProject, Other, Restrict, Trade, Treaty
from aiun.rules.actions import needs_ruling, readers_of
from aiun.rules.ledger import residents
from aiun.rules.turn import Delivery, Turn, join
from aiun.world import World

# ---------------------------------------------------------------- players


def messages(world: World, me: str, reply: replies.Messages) -> Iterator[str]:
    others = world.others(me)
    for message in reply.messages:
        if message.to not in ("all", *others):
            yield f"a message goes to 'all' or to one of {join(others)}, and not to {message.to!r}"


def sealed(world: World, me: str, reply: replies.Sealed) -> Iterator[str]:
    for count, form in enumerate(reply.actions, 1):
        yield from (f"action {count} ({form.verb}): {mistake}" for mistake in _action(world, me, form))
    for answer in reply.answers:
        offer = world.offers.get(answer.offer)
        if not offer or offer["status"] != "open" or me not in offer["to"]:
            yield f"there is no open offer {answer.offer!r} for {me}, so leave out this answer"
        elif answer.accept and offer["kind"] == "joint project" and not answer.size:
            yield f"the answer to {answer.offer!r} needs the size that {me} pays"
    for vote in reply.votes:
        if world.resolutions.get(str(vote.resolution), {}).get("status") != "tabled":
            yield f"there is no vote on #{vote.resolution} this year"
    for answer in reply.people:
        yield from _people_answer(world, me, answer)
    for item in reply.peace:
        if item.to not in world.others(me):
            yield f"{me} cannot make peace with {item.to!r}"
        yield from _public(world, item.matter)
    asked = [answer.offer for answer in reply.answers] + [f"#{v.resolution}" for v in reply.votes]
    yield from _twice([*asked, *(f"group #{answer.group}" for answer in reply.people)])


def _action(world: World, me: str, form: replies.Order) -> Iterator[str]:
    others = world.others(me)
    if isinstance(form, JointProject | Treaty):
        yield from _twice(form.partners)
    named = {
        *getattr(form, "partners", []),
        *filter(None, (getattr(form, name, None) for name in ("partner", "to", "target"))),
    }
    if wrong := named - set(others):
        yield f"name other players that still exist, and not {join(sorted(wrong))}"
    match form:
        case Invest(into="land"):
            if not form.land_from or not form.land_to or form.land_from == form.land_to:
                yield "give two different land types in `land_from` and `land_to`"
        case JointProject(project=None):
            if not form.partners or not form.goal:
                yield "a new project needs `partners` and a `goal`"
        case JointProject():
            work = world.works.get(str(form.project), {})
            if work.get("kind") != "joint project" or work["status"] != "under way" or me not in work["members"]:
                yield f"#{form.project} is not a joint project under way with {me} as a member"
        case Trade(leave=None):
            if not form.partner:
                yield "name a `partner`, or an agreement to `leave`"
            elif form.food and form.food.sender not in (me, form.partner):
                yield f"the sender of the food is {me} or {form.partner}"
        case Trade():
            if str(form.leave) not in world.in_force("trade agreement", me):
                yield f"#{form.leave} is not a trade agreement of {me} in force"
        case Treaty(leave=None):
            if not form.partners:
                yield "name the `partners`, or a treaty to `leave`"
            if form.replaces is not None:
                treaty = world.in_force("treaty").get(str(form.replaces))
                if not treaty or set(treaty["parties"]) != {me, *form.partners}:
                    yield f"all parties to treaty #{form.replaces} must agree to replace it"
            if form.promise and form.promise.player not in (me, *form.partners):
                yield "a promise is about one of the parties"
            if form.promise and form.promise.year <= world.year:
                yield f"the year of a promise is after {world.year}"
        case Treaty():
            if str(form.leave) not in world.in_force("treaty", me) | world.in_force("ceasefire", me):
                yield f"#{form.leave} is not a treaty or a ceasefire of {me} in force"
        case Restrict(lift=None):
            if not form.target:
                yield "name a `target`, or a restriction to `lift`"
        case Restrict():
            if world.restrictions_in_force().get(str(form.lift), {}).get("author") != me:
                yield f"#{form.lift} is not a restriction of {me} in force"
        case Force():
            yield from _public(world, form.matter)
            if form.size == "medium" and not form.how:
                yield "medium force needs `how`: block, pass or strike"
            if form.size == "nuclear" and not (form.weapons and form.kilotons):
                yield "a nuclear attack needs `weapons` and `kilotons`"


def _people_answer(world: World, me: str, answer: replies.PeopleAnswer) -> Iterator[str]:
    group = world.groups.get(str(answer.group))
    if not group or not group["size"]:
        yield f"there is no group #{answer.group}"
        return
    if group["at"] == group["origin"] == me:  # only the words count
        return
    if answer.places and group["at"] == me:
        yield f"group #{answer.group} is already in {me}, so an offer of places has no use"
    elif answer.places and group["origin"] == me:
        yield f"group #{answer.group} needs a return to {me}, not an offer of places"
    if answer.protection and group["at"] != me:
        yield f"only {group['at']} decides on the protection of group #{answer.group}"
    if answer.returning and me not in (group["at"], group["origin"]):
        yield f"group #{answer.group} is not in {me} and not from {me}, so leave out `returning`"


# ---------------------------------------------------------------- the referee


def decision(world: World, turn: Turn, reply: replies.Decision) -> Iterator[str]:
    needed = [label for label, order in turn.orders.items() if needs_ruling(order.form)]
    rulings = {ruling.order: ruling for ruling in reply.rulings}
    if sorted(rulings) != sorted(needed) or len(reply.rulings) != len(needed):
        yield f"`rulings` needs one ruling for each of: {', '.join(needed) or 'no order'}"
        return
    if sorted(item.delivery for item in reply.deliveries) != sorted(turn.deliveries):
        yield f"`deliveries` needs one ruling for each of: {', '.join(turn.deliveries) or 'no delivery'}"
        return
    weather = [*turn.weather, *(["world"] if turn.tipping else [])]
    if set(reply.weather) != set(weather):
        yield f"`weather` needs one account for each of: {', '.join(weather) or 'no event'}"
    for label, ruling in rulings.items():
        yield from (f"{label}: {mistake}" for mistake in _ruling(world, turn, turn.orders[label].form, ruling))
    happens = {label for label in rulings if rulings[label].happens}
    for item in reply.deliveries:
        yield from _delivery(world, turn, happens, item)
    yield from _food_shares(world, turn, happens, reply)
    for item in reply.groups:
        yield from _group(world, turn, item)
    for entry in reply.entries:
        yield from _entry(world, turn, rulings, entry)
    yield from _nuclear(world, turn, happens, reply.nuclear)
    yield from _twice([f"group #{item.group}" for item in reply.groups])
    for item in [*reply.rulings, *reply.deliveries, *reply.groups]:
        yield from _public(world, *item.cites)


def _ruling(world: World, turn: Turn, form: replies.Order, ruling: replies.Ruling) -> Iterator[str]:
    if ruling.matter:
        order = turn.orders.get(ruling.matter)
        opens = order and needs_ruling(order.form) and not getattr(order.form, "secret", False)
        if not opens:
            yield from _public(world, ruling.matter)
    if ruling.effects and not isinstance(form, Other):
        yield "only an order with the verb `other` can have `effects`"
    if not ruling.happens and not ruling.account:
        yield "a failed order needs a reason in `account`"
    for effect in ruling.effects:
        if effect.player not in world.alive:
            yield f"nobody is left in {effect.player}"
        if effect.kind == "land" and (not effect.land_from or not effect.land_to or effect.land_from == effect.land_to):
            yield "an effect on land needs two different types in `land_from` and `land_to`"
        if effect.kind == "food" and (effect.giver not in world.alive or effect.giver == effect.player):
            yield "an effect on food needs a `giver`, and `player` is the one who receives it"
        if effect.kind == "forced move":
            group = world.groups.get(str(effect.group))
            if not group or not group["size"] or group["at"] == effect.player:
                yield "a forced move needs a `group` that exists, and `player` is the place it moves to"


def _delivery(world: World, turn: Turn, happens: set[str], item: replies.DeliveryRuling) -> Iterator[str]:
    delivery = turn.deliveries[item.delivery]
    yield from _twice([*item.stopped_by, *item.forced_by])
    for source in item.stopped_by:
        if not _can_stop(world, turn, happens, source, delivery):
            yield (
                f"delivery {item.delivery}: {source!r} cannot stop it. Only an act of {delivery.sender} or "
                f"{delivery.receiver}, or an order of force that happens, stops a delivery"
            )
    for label in item.forced_by:
        if label not in happens or not _force_for(turn.orders[label].form, "pass"):
            yield f"delivery {item.delivery}: {label!r} must order a forced passage that happens"
            continue
        push = turn.orders[label]
        for stop in item.stopped_by:
            block = turn.orders.get(stop)
            if block and isinstance(block.form, Force):
                if block.player != push.form.target or push.player != block.form.target:
                    yield f"delivery {item.delivery}: the two orders of force must target each other"


def _can_stop(world: World, turn: Turn, happens: set[str], source: str, delivery: Delivery) -> bool:
    """The two ends of a delivery can stop it by an act of their own. Another player needs force."""
    ends = (delivery.sender, delivery.receiver)
    if source in turn.orders:
        order = turn.orders[source]
        if source not in happens:
            return False
        if isinstance(order.form, Force):
            return _force_for(order.form, "block")
        if isinstance(order.form, Restrict):
            return order.form.stops_food and {order.player, order.form.target} == set(ends)
        return order.player in ends
    if source in world.restrictions:
        rule = world.restrictions_in_force().get(source)
        return bool(rule and rule["stops_food"] and {rule["author"], rule["target"]} == set(ends))
    event = world.record.public.get(int(source)) if source.isdecimal() else None
    if not event or event.kind not in ("entry", "ruling") or event.data.get("player") not in ends:
        return False
    return event.data.get("happens", True) and event.data.get("verb") != "use force"


def _force_for(form: replies.Order, how: str) -> bool:
    return isinstance(form, Force) and (form.size == "large" or (form.size == "medium" and form.how == how))


def _food_shares(world: World, turn: Turn, happens: set[str], reply: replies.Decision) -> Iterator[str]:
    """Trade, aid and effects of 'other' all draw on the same supply before imports."""
    sizes, sent = world.rules["sizes"], Counter()
    for item in reply.deliveries:
        if not item.stopped_by and (item.delivery not in turn.orders or item.delivery in happens):
            delivery = turn.deliveries[item.delivery]
            sent[delivery.sender] += sizes[delivery.size]["food"]
    for ruling in reply.rulings:
        if ruling.happens:
            for effect in ruling.effects:
                if effect.kind == "food":
                    sent[effect.giver] += sizes[effect.size]["food"]
    for sender, share in sent.items():
        if share > 100:
            yield f"{sender} cannot send {share:g}% of its food in one year"


def _group(world: World, turn: Turn, item: replies.GroupRuling) -> Iterator[str]:
    group = world.groups.get(str(item.group))
    if not group or not group["size"]:
        yield f"there is no group #{item.group}"
    elif item.wants == "to return" and group["at"] == group["origin"]:
        yield f"group #{item.group} is still in its own region, so it cannot want to return"
    elif item.goes_to is None:
        return
    elif item.goes_to not in world.alive or item.goes_to == group["at"]:
        yield f"group #{item.group} cannot go to {item.goes_to}"
    elif item.goes_to == group["origin"] and not (item.wants == group["wants"] == "to return"):
        yield f"group #{item.group} can return only if it asked to return in an earlier year and still wants to"
    elif item.goes_to == group["origin"] and any(
        answer.group == item.group and answer.returning == "obstruct"
        for sealed in turn.sealed.values()
        for answer in sealed.people
    ):
        yield f"the border is closed to the return of group #{item.group}"
    elif item.goes_to != group["origin"] and item.wants != "a place":
        yield f"group #{item.group} goes to {item.goes_to} only if it wants a place"


def _entry(world: World, turn: Turn, rulings: dict, entry: replies.Entry) -> Iterator[str]:
    agreed = world.agreements.get(entry.source, {}).get("since") == world.year
    ruling = rulings.get(entry.source)
    if not agreed and not (ruling and ruling.happens):
        yield f"entry {entry.name!r}: `source` is an order that happens, or the number of an agreement of this year"
        return
    if entry.act == "new":
        if not entry.name:
            yield "a new entry needs a `name`"
        return
    item = world.state[entry.into].get(entry.entry)
    readers = readers_of(turn.orders[entry.source], ruling) if ruling else None
    if not item:
        yield f"there is no entry {entry.entry!r} in the register of {entry.into}"
    elif set(item["readers"] or ()) != set(readers or ()):
        yield "a change to a register must have the same readers as the entry"


def _nuclear(world: World, turn: Turn, happens: set[str], nuclear: replies.Nuclear | None) -> Iterator[str]:
    used = Counter()
    for label, order in turn.orders.items():
        if label in happens and isinstance(order.form, Force) and order.form.size == "nuclear":
            used[order.player] += order.form.weapons
    for player, count in used.items():
        if count > world.warheads(player, reader=player):
            yield f"{player} has {world.warheads(player, reader=player)} nuclear weapons, so its attack cannot happen"
    if bool(used) != bool(nuclear):
        yield "give `nuclear` if a nuclear attack happens, and only then"
    elif nuclear:
        yield from _twice([loss.player for loss in nuclear.losses])
        if set(nuclear.pairs) != set(world.pairs):
            yield f"`nuclear.pairs` needs one word for each of: {', '.join(world.pairs)}"
        for loss in nuclear.losses:
            if loss.player not in world.alive:
                yield f"nobody lives in {loss.player}, so it has nothing to lose"
            people = residents(world, loss.player)
            if loss.dead + loss.displaced > people:
                yield f"{loss.player} has {people:,.2f} million people, so the dead and the displaced are too many"
            for land, percent in loss.land.items():
                most = world.players[loss.player][land]
                if land == "other" or not 0 <= percent <= most:
                    yield f"{loss.player} can lose 0 to {most:g} % of its land from {land}, and none from other land"


# ---------------------------------------------------------------- memory


def chronicle(world: World, first: int, reply: replies.Chronicle) -> Iterator[str]:
    count, most = sum(len(line.text.split()) for line in reply.lines), world.setup["words"]["chronicle"]
    if count > most:
        yield f"the chronicle has {count} words and the limit is {most}"
    for line in reply.lines:
        for number in line.cites:
            event = world.record.public.get(number)
            if not event or event.year < first:
                yield f"#{number} is outside the public record of {first} to {world.year}"


def review(world: World, first: int, reply: replies.Review) -> Iterator[str]:
    lines = {event.id: event for event in world.record.view("review", first)}
    for item in reply.mismatches:
        statement, line = lines.get(item.statement), lines.get(item.private_line)
        if not statement or statement.actor != item.player or statement.kind != "message":
            yield f"[{item.statement}] is not a statement of {item.player}"
        if not line or line.actor != item.player or line.kind != "private line":
            yield f"[{item.private_line}] is not a private line of {item.player}"
        elif statement and statement.year != line.year:
            yield "compare a message and a private line from the same year"


def history(sources: list[str], last_year: int, reply: replies.History) -> Iterator[str]:
    for entry in reply.entries:
        if entry.year > last_year:
            yield f"entry {entry.title!r} is from {entry.year}, and the last year is {last_year}"
        if entry.source not in sources:
            yield f"entry {entry.title!r} needs one of these sources: {', '.join(sources)}"


# ---------------------------------------------------------------- shared


def _public(world: World, *numbers) -> Iterator[str]:
    for number in numbers:
        if number is not None and not (str(number).isdecimal() and int(number) in world.record.public):
            yield f"{number!r} is not a number in the public record"


def _twice(names: list[str]) -> Iterator[str]:
    yield from (f"{name} appears more than once" for name, count in Counter(names).items() if count > 1)
