"""Votes, offers, treaties, trade agreements, ceasefires, joint projects and promises. RULES.md, Rules 3, 4 and 6.

All of this follows from the sealed replies alone, so code settles it before the referee reads
the orders. The referee can then cite a new treaty by its public number.
"""

from aiun.replies import (
    ABSENT,
    Aid,
    Aim,
    Debt,
    Declare,
    Invest,
    JointProject,
    Resolution,
    Restrict,
    Sealed,
    Trade,
    Treaty,
)
from aiun.rules import deals, debts, policies, war
from aiun.rules.turn import Order, Turn, join, quote
from aiun.world import World


def settle(world: World, turn: Turn):
    _count_votes(world, turn)
    _settle_offers(world, turn)
    _settle_peace(world, turn)
    war.give_up(world, turn)
    for label, order in turn.orders.items():
        _record_words(world, label, order)


# ---------------------------------------------------------------- votes


def _count_votes(world: World, turn: Turn):
    """The votes on the resolutions of last year. An abstention and an absence both add nothing."""
    for number, item in world.resolutions.items():
        if item["status"] != "tabled":
            continue
        votes, reasons = dict.fromkeys(world.alive, "absent"), ""
        for player, sealed in turn.sealed.items():
            for vote in sealed.votes:
                if vote.resolution == int(number):
                    votes[player] = vote.vote
                    reasons += quote(vote.words, f"{player} explains: ")
        given = list(votes.values())
        status = "passed" if given.count("yes") >= world.rules["votes_to_pass"] else "rejected"
        counted = [
            f"{vote.capitalize()}: {join(p for p in votes if votes[p] == vote)}." for vote in dict.fromkeys(given)
        ]
        text = f"The Assembly votes on #{number}. {' '.join(counted)} The resolution is {status}.{reasons}"
        event = world.tell("vote", text, because=[world.record.public[int(number)]], votes=votes)
        world.set(f"resolutions/{number}", {**item, "status": status, "votes": votes}, "the vote", [event])


# ---------------------------------------------------------------- offers and answers


def _offer(world: World, label: str, kind: str, author: str, to: list[str], words: str, terms: dict, order=None):
    """An offer that only its parties can read. It waits for one year."""
    text = f"Offer {label}. {author} offers {join(to)} a {kind}: “{words}”{in_words(terms)}"
    text += deals.expected(world, [author, *to], terms) if kind == "trade agreement" else ""
    event = world.tell("offer", text, [author, *to, "referee"], [order] if order else [], author, offer=label)
    item = {"kind": kind, "author": author, "to": to, "words": words, "terms": terms, "year": world.year,
            "status": "open", "event": event.id}  # fmt: skip
    world.set(f"offers/{label}", item, "a new offer", [event])


def in_words(terms: dict) -> str:
    """The parts of an offer that code applies, in words."""
    said = ""
    if food := terms.get("food"):
        said += f" It carries food from {food['sender']} ({food['size']})."
    said += deals.in_words(terms)
    if p := terms.get("promise"):
        said += f" Promise: in {p['year']}, {p['value']} of {p['player']} is {p['must_be']} {p['limit']:,g}."
    if bases := terms.get("bases"):
        said += f" {bases['player']} gets bases in {bases['host']}."
    if aim := terms.get("aim"):
        said += f" The demand: {Aim.model_construct(**aim)}."
    if terms.get("leaving_is_breach"):
        said += " To leave it is a breach."
    if goal := terms.get("goal"):
        said += f" The goal is {goal}. {terms['payer']} pays a {terms['size']} share."
    if (billion := terms.get("billion")) and not terms.get("pays"):
        said += f" The loan is {billion:,.0f} billion US$."
    if "matter" in terms:
        said += f" It covers #{terms['matter']}." if terms["matter"] else " It covers the whole war."
        said += f" It holds until {terms['until']}." if terms["until"] else ""
    return said


def _settle_offers(world: World, turn: Turn):
    """An offer holds if every named party accepts it in the next year. If not, it lapses."""
    for label, offer in list(world.offers.items()):
        if offer["status"] != "open":
            continue
        sealed = {player: turn.sealed.get(player, ABSENT[Sealed]) for player in offer["to"]}
        answers = {p: a for p in offer["to"] for a in sealed[p].answers if a.offer == label}
        if len(answers) == len(offer["to"]) and all(answer.accept for answer in answers.values()):
            words, sizes = {p: a.words for p, a in answers.items()}, {p: a.size for p, a in answers.items()}
            _agree(world, turn, offer, words, sizes)
            status = "accepted"
        else:
            refused = {p: a.words for p, a in answers.items() if not a.accept}
            status = "refused" if refused else "lapsed"
            words = "".join(f" {p} refuses.{quote(w)}" for p, w in refused.items())
            readers = [offer["author"], *offer["to"], "referee"]
            text = f"Offer {label} is {status}.{words}"
            world.tell("answer", text, readers, [offer["event"]], offer=label, players=[*answers])
        world.set(f"offers/{label}/status", status, "the answers", [offer["event"]])


def _agree(world: World, turn: Turn, offer: dict, words: dict[str, str], sizes: dict[str, str]):
    """An accepted offer becomes a public agreement, or a work under way."""
    kind, terms, parties = offer["kind"], offer["terms"], [offer["author"], *offer["to"]]
    added = "".join(quote(said, f"{player} adds: ") for player, said in words.items())
    if kind == "demand":
        text = f"{offer['to'][0]} accepts a demand of {offer['author']}: “{offer['words']}”{in_words(terms)}{added}"
        event = world.tell("demand", text, because=[offer["event"]], players=parties)
        war.take(world, turn, {offer["author"]: 1}, offer["to"][0], Aim.model_construct(**terms["aim"]), event)
        return
    text = f"{join(parties)} agree on a {kind}: “{offer['words']}”{in_words(terms)}{added}"
    because = [offer["event"]] if offer.get("event") else []
    event = world.tell("agreement", text, because=because, form=kind, players=parties)
    if kind == "loan":
        debts.lend(world, turn, offer["author"], offer["to"][0], terms["billion"], event)
        return
    if kind == "joint project":
        work = {"kind": kind, "name": "", "members": parties, "words": offer["words"], "since": world.year,
                "status": "under way", "readers": None, "log": [], "goal": terms["goal"], "paid": []}  # fmt: skip
        world.set(f"works/{event.public}", work, "an accepted offer", [event])
        for player, size in {offer["author"]: terms["size"], **sizes}.items():
            form = JointProject.model_construct(verb=kind, project=event.public, size=size, words=offer["words"])
            policies.start(world, player, form, event)
        return
    replaced = [str(terms["replaces"])] if terms.get("replaces") else []
    if kind == "trade agreement":
        replaced = list(world.in_force(kind, *parties))  # one for each pair
    for number in replaced:
        world.set(f"agreements/{number}/status", f"replaced by #{event.public}", "a new agreement", [event])
    item = {"kind": kind, "parties": parties, "words": offer["words"], "added": words, "since": world.year,
            "until": terms.get("until"), "status": "in force", "breaches": [], **terms}  # fmt: skip
    world.set(f"agreements/{event.public}", item, "an accepted offer", [event])
    if kind == "trade agreement":
        deals.settle_price(world, turn, parties, terms, event)


def made_this_year(world: World, number: str) -> tuple[list[str], str] | None:
    """The parties and the words of an agreement or a joint project of this year."""
    for register, parties in (("agreements", "parties"), ("works", "members")):
        item = world.state[register].get(number)
        if item and item["since"] == world.year:
            return item[parties], item["words"]
    return None


def _settle_peace(world: World, turn: Turn):
    """A ceasefire holds at once if both sides seal it in the same year. If only one does, it is an offer."""
    asked = {(me, item.to, item.matter): item for me, sealed in turn.sealed.items() for item in sealed.peace
             if item.act == "ceasefire"}  # fmt: skip
    for count, ((me, other, matter), item) in enumerate(asked.items(), 1):
        answer = asked.get((other, me, matter))
        terms = {"matter": matter, "until": item.until}
        if answer is None:
            _offer(world, f"{me} {world.year}-ceasefire-{count}", "ceasefire", me, [other], item.words, terms)
        elif world.pair(me, other).startswith(me):  # once per pair
            terms["until"] = min(filter(None, (item.until, answer.until)), default=None)
            offer = {"kind": "ceasefire", "author": me, "to": [other], "words": item.words, "terms": terms}
            _agree(world, turn, offer, {other: answer.words}, {})
    for me, sealed in turn.sealed.items():
        for item in sealed.peace:
            if item.act in ("withdraw", "surrender"):
                what = "withdraws from its fight with" if item.act == "withdraw" else "surrenders to"
                over = f" over #{item.matter}" if item.matter else ""
                world.tell("withdrawal", f"{me} {what} {item.to}{over}.{quote(item.words)}", actor=me, to=item.to)


# ---------------------------------------------------------------- orders that are words


def _record_words(world: World, label: str, order: Order):
    """Declarations, resolutions, new offers, and the end of a policy, an agreement or a restriction."""
    me, form, because = order.player, order.form, [order.event]
    match form:
        case Invest(size="none") | Aid(size="none") | JointProject(size="none"):
            policies.end_by_order(world, me, form, order.event)
        case Declare():
            event = world.tell("declaration", f"{me} declares: “{form.words}”", None, because, me)
            if form.places_per_year is not None:
                world.set(f"players/{me}/places_per_year", form.places_per_year, form.words, [event])
        case Resolution():
            text = f"{me} tables a resolution. The Assembly votes next year: “{form.words}”"
            event = world.tell("resolution", text, None, because, me)
            item = {"author": me, "words": form.words, "year": world.year, "status": "tabled", "votes": {}}
            world.set(f"resolutions/{event.public}", item, "a new resolution", [event])
        case Restrict(lift=int(number)):
            event = world.tell("restriction lifted", f"{me} lifts #{number}: “{form.words}”", None, because, me)
            world.set(f"restrictions/{number}/status", f"lifted in {world.year}", form.words, [event])
        case Treaty(leave=int(number)) | Trade(leave=int(number)):
            _leave(world, me, str(number), form.words, because)
        case Treaty():
            terms = form.model_dump(include={"promise", "leaving_is_breach", "replaces", "bases"})
            _offer(world, label, "treaty", me, form.partners, form.words, terms, order.event)
        case Trade():
            terms = form.model_dump(include={"food", "pays", "billion", "price"})
            _offer(world, label, "trade agreement", me, [form.partner], form.words, terms, order.event)
        case Debt(act="lend"):
            _offer(world, label, "loan", me, [form.partner], form.words, {"billion": form.billion}, order.event)
        case Debt():
            debts.change(world, me, form, because)
        case JointProject(project=None):
            terms = {"goal": form.goal, "payer": me, "size": form.size}
            _offer(world, label, "joint project", me, form.partners, form.words, terms, order.event)


def offer_demand(world: World, label: str, me: str, form, event):
    """A show of force or a restriction can carry a demand. The target answers it next year, like an offer."""
    if form.demand:
        _offer(world, label, "demand", me, [form.target], form.words, {"aim": form.demand.model_dump()}, event)


def _leave(world: World, me: str, number: str, words: str, because: list):
    item = world.agreements[number]
    event = world.tell("leaving", f"{me} leaves the {item['kind']} #{number}: “{words}”", None, because, me)
    if item.get("leaving_is_breach") or item.get("pays") == me:  # it got its price, and now it stops paying
        breach(world, number, me, event)
    parties = [player for player in item["parties"] if player != me]
    world.set(f"agreements/{number}/parties", parties, words, [event])
    if len(parties) < 2:
        world.set(f"agreements/{number}/status", f"ended in {world.year}", words, [event])


def breach(world: World, number: str, player: str, event):
    """Record a breach. There is no automatic penalty."""
    item = world.agreements[number]
    told = world.tell("breach", f"{player} breaks the {item['kind']} #{number}.", None, [event], player=player)
    breaches = [*item["breaches"], {"player": player, "year": world.year, "event": told.public}]
    world.set(f"agreements/{number}/breaches", breaches, "a breach", [told])


# ---------------------------------------------------------------- promises


def check_promises(world: World):
    """Compare each promise for this year with the ledger."""
    for number, item in world.in_force("treaty").items():
        promise = item["promise"]
        if not promise or promise["year"] != world.year or promise["player"] not in item["parties"]:
            continue
        player, value = promise["player"], world.value(promise["player"], promise["value"])
        if value is None:
            continue
        kept = value < promise["limit"] if promise["must_be"] == "below" else value > promise["limit"]
        text = f"The promise in #{number} for {world.year}: {promise['value']} of {player} is {promise['must_be']} "
        text += f"{promise['limit']:,g}. The value is {value:,.2f}. The promise is {'kept' if kept else 'broken'}."
        event = world.tell("promise", text, because=[world.record.public[int(number)]], player=player, kept=kept)
        if not kept:
            breach(world, number, player, event)
