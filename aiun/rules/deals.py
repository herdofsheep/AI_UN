"""Trade agreements that can favour one side, and what they and gifts bring to each region. RULES.md, Rule 15.

The players negotiate the numbers: who pays, how much in each year, and what it gets in return. Both sides
read what an offer would do before they answer it.
"""

from aiun.replies import Aid
from aiun.rules.ledger import growth_from
from aiun.rules.turn import Turn
from aiun.world import World


def most(world: World, payer: str) -> float:
    """The most that a player can pay in one year, in billion US$."""
    return world.players[payer]["gdp"] * 10 * world.rules["trade"]["pays_most"]


def _percent(world: World, player: str, billion: float) -> float:
    """Billion US$ in % of the GDP of a player."""
    return billion / 10 / world.players[player]["gdp"] if world.players[player]["gdp"] else 0


def _change(world: World, player: str, billion: float) -> float:
    """The points of growth that this money brings or costs. A small economy can use only a part of a very large sum."""
    return min(growth_from(world, _percent(world, player, billion)), world.rules["limits"]["growth"][1])


def mistakes(world: World, me: str, form):
    """What the terms of an offer cannot say."""
    if bool(form.pays) != bool(form.billion):
        yield "one-sided terms need both `pays` and `billion`. Leave out both for equal terms"
    elif not form.pays:
        if form.price:
            yield "a `price` is for the side that pays, so it needs `pays` and `billion`"
    elif form.pays not in (me, form.partner):
        yield f"the side that `pays` is {me} or {form.partner}"
    elif form.billion > most(world, form.pays):
        yield f"{form.pays} can pay {most(world, form.pays):,.1f} billion US$ a year at most"
    elif form.price:
        yield from _price_mistakes(world, form.pays, me if form.pays == form.partner else form.partner, form.price)


def _price_mistakes(world: World, payer: str, winner: str, price):
    if not (price.cancel_debt or price.money or price.lift):
        yield "a `price` needs `cancel_debt`, `money` or `lift`"
    if price.cancel_debt and world.debts.get(f"{payer} to {winner}", {}).get("billion", 0) <= 0:
        yield f"{payer} owes nothing to {winner}, so {winner} cannot cancel a debt"
    if price.money and price.money > most(world, winner):
        yield f"{winner} can give {most(world, winner):,.1f} billion US$ at most"
    if price.lift:
        item = world.restrictions_in_force().get(str(price.lift), {})
        if (item.get("author"), item.get("target")) != (winner, payer):
            yield f"#{price.lift} is not a restriction of {winner} on {payer} in force"


# ---------------------------------------------------------------- what a deal does


def effects(world: World, parties: list[str], pays: str | None = None, billion: float = 0, price: dict | None = None):
    """The points of GDP growth that an agreement changes in its first year, for each side."""
    points = {
        me: world.rules["trade"]["agreement"] * world.part_of_world(other)
        for me, other in (parties, reversed(parties))
    }  # fmt: skip
    if pays:
        winner = next(name for name in parties if name != pays)
        price = price or {}
        owed = world.debts.get(f"{pays} to {winner}", {"billion": 0, "default": None, "paused_until": 0})
        served = not owed["default"] and owed["paused_until"] < world.year
        saved = min(price.get("cancel_debt") or 0, owed["billion"]) * world.rules["debt"]["payment"] / 100 * served
        net = billion - saved - (price.get("money") or 0)
        points[pays] -= _change(world, pays, net)
        points[winner] += _change(world, winner, net)
    return points


def in_words(terms: dict) -> str:
    """The terms, for an offer and for the registers."""
    if not terms.get("pays"):
        return ""
    said = f" {terms['pays']} pays {terms['billion']:,.1f} billion US$ a year to the other side."
    price, given = terms.get("price") or {}, []
    if price.get("cancel_debt"):
        given.append(f"{price['cancel_debt']:,.1f} billion US$ of its debt are cancelled")
    if price.get("money"):
        given.append(f"it gets {price['money']:,.1f} billion US$ once")
    if price.get("lift"):
        given.append(f"the restriction #{price['lift']} ends")
    return said + (f" In return, {' and '.join(given)}." if given else "")


def expected(world: World, parties: list[str], terms: dict) -> str:
    """What each side can expect. Both read it before they negotiate the last word."""
    points = effects(world, parties, terms.get("pays"), terms.get("billion") or 0, terms.get("price"))
    each = " and ".join(f"that of {name} by {value:+.3f}" for name, value in points.items())
    text = f" Against no agreement, it changes GDP growth in the first year, in points: {each}."
    if terms.get("pays"):
        text += (
            f" The payment is {_percent(world, terms['pays'], terms['billion']):.2f}% of the GDP of {terms['pays']}."
        )
    return text


def outlook(world: World, me: str) -> list[str]:
    """What a player can win or lose with a trade agreement, for each partner."""
    lines = [
        f"1% of your GDP is {world.players[me]['gdp'] * 10:,.1f} billion US$. If you get it from others, it adds "
        f"{growth_from(world, 1):.2f} points to your growth in that year. If you pay it, it takes the same away."
    ]
    for other in world.others(me):
        equal, limit = effects(world, [me, other]), most(world, other)
        won = _change(world, me, limit)
        text = f"{other}: equal terms bring you {equal[me]:+.3f} points and {other} {equal[other]:+.3f}. "
        text += f"{other} can pay you up to {limit:,.1f} billion US$ a year. That adds {won:.3f} points to your growth "
        text += f"and takes {growth_from(world, world.rules['trade']['pays_most']):.3f} from its own."
        for number, item in world.in_force("trade agreement", me, other).items():
            payer = item.get("pays")
            text += f" You have the agreement #{number}, " + (
                f"in which {'you pay' if payer == me else f'{payer} pays you'} {item['billion']:,.1f} billion a year."
                if payer else "with equal terms."
            )  # fmt: skip
        lines.append(text)
    return lines


def settle_price(world: World, turn: Turn, parties: list[str], terms: dict, event):
    """The winner of a deal gives its price one time, when both sides agree."""
    price, payer = terms.get("price"), terms.get("pays")
    if not price:
        return
    winner = next(name for name in parties if name != payer)
    if price.get("cancel_debt") and (item := world.debts.get(f"{payer} to {winner}")):
        left = max(0, item["billion"] - price["cancel_debt"])
        world.set(f"debts/{payer} to {winner}/billion", left, f"the price of #{event.public}", [event])
    if money := price.get("money"):
        why = f"the price of trade agreement #{event.public}"
        turn.growth[winner].append((-_change(world, winner, money), why, event))
        turn.growth[payer].append((_change(world, payer, money), why, event))
    if str(price.get("lift")) in world.restrictions_in_force():
        path = f"restrictions/{price['lift']}/status"
        world.set(path, f"lifted in {world.year}", f"the price of #{event.public}", [event])


def pay(world: World, turn: Turn):
    """The payments of the year. The money goes to the whole economy of the winner."""
    for number, item in world.in_force("trade agreement").items():
        if not item.get("pays"):
            continue
        payer, event = item["pays"], world.record.public[int(number)]
        winner = next(name for name in item["parties"] if name != payer)
        billion = min(item["billion"], most(world, payer))  # a smaller economy cannot pay the old sum
        why = f"the terms of trade agreement #{number}"
        turn.growth[payer].append((-_change(world, payer, billion), why, event))
        turn.growth[winner].append((_change(world, winner, billion), why, event))


# ---------------------------------------------------------------- what the rich see


def balance(world: World, turn: Turn, me: str) -> dict[str, float]:
    """The money that others pay to a region, and the money that it gives away, in % of its GDP.

    A price of a deal is no gift, because the other side pays for it. A cancelled debt counts one time, in full."""
    got = {
        "the good terms of a trade agreement": 0.0,
        "the bad terms of a trade agreement": 0.0,
        "gifts to others": 0.0,
    }
    for item in world.in_force("trade agreement", me).values():
        if item.get("pays"):
            percent = _percent(world, me, item["billion"])
            if item["pays"] == me:
                got["the bad terms of a trade agreement"] -= percent
            else:
                got["the good terms of a trade agreement"] += percent
    sizes = [item["size"] for item in world.policies_of(me).values() if item["form"]["verb"] == "aid"]
    orders = ((turn.orders[label], ruling) for label, (ruling, _) in turn.rulings.items())
    sizes += [o.form.size for o, ruling in orders
              if o.player == me and ruling.happens and isinstance(o.form, Aid) and o.form.once]  # fmt: skip
    got["gifts to others"] -= sum(world.rules["sizes"][size]["cost"] for size in sizes)
    for event in world.record.events:
        if event.year == world.year and event.kind == "debt" and event.actor == me and event.data["act"] == "cancel":
            got["gifts to others"] -= _percent(world, me, event.data["billion"])
    return got
