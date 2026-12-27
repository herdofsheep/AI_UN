"""Loans and debts between players. RULES.md, Rule 12.

A pair has one debt in each direction. The rates of 1987 to 1997 already hold what Africa paid in those
years, so only the distance from the planned payments changes the growth of a player.
"""

from aiun.rules.ledger import growth_from
from aiun.rules.turn import Turn, quote
from aiun.world import World


def key(debtor: str, creditor: str) -> str:
    return f"{debtor} to {creditor}"


def between(world: World, me: str, other: str) -> str | None:
    """The open debt that this player owes to the other one."""
    name = key(me, other)
    return name if world.debts.get(name, {}).get("billion", 0) > 0 else None


def in_default(world: World, player: str) -> bool:
    return any(item["debtor"] == player and item["default"] and item["billion"] > 0 for item in world.debts.values())


def mistakes(world: World, me: str, form):
    """What an order about a debt cannot do."""
    if form.act in ("lend", "pause", "cancel"):
        name, most = between(world, form.partner, me), world.players[me]["gdp"] * world.rules["debt"]["lend_most"] * 10
        if form.act == "lend":
            if not form.billion or form.billion > most:
                yield f"a loan needs `billion`, and {me} can lend {most:,.0f} billion US$ at most"
            if in_default(world, form.partner):
                yield f"{form.partner} does not pay its debts, so nobody lends to it"
        elif not name:
            yield f"{form.partner} owes nothing to {me}, and only a lender can {form.act} a debt"
        elif form.act == "pause" and not form.years:
            yield "a pause needs `years`"
    elif not (name := between(world, me, form.partner)):
        yield f"{me} owes nothing to {form.partner}"
    elif bool(world.debts[name]["default"]) == (form.act == "default"):
        yield f"{me} {'does not pay' if form.act == 'default' else 'pays'} this debt already"


def change(world: World, me: str, form, because: list):
    """A pause, a cancelled debt, a default, or the end of a default. It holds from this year on."""
    lender, gone = form.act in ("pause", "cancel"), 0
    name = key(form.partner, me) if lender else key(me, form.partner)
    item = world.debts[name]
    match form.act:
        case "pause":
            new = {"paused_until": world.year + form.years - 1}
            text = f"{me} asks {form.partner} for no payments until {new['paused_until']}. The interest goes on."
        case "cancel":
            gone = min(form.billion or item["billion"], item["billion"])
            new = {"billion": item["billion"] - gone}
            text = f"{me} cancels {gone:,.0f} billion US$ of the debt of {form.partner}, "
            text += f"and {new['billion']:,.0f} are left."
        case "default":
            new = {"default": world.year}
            text = f"{me} stops paying its debt to {form.partner}, {item['billion']:,.0f} billion US$."
        case "pay":
            new = {"default": None}
            text = f"{me} pays its debt to {form.partner} again."
    event = world.tell("debt", text + quote(form.words), None, because, me, players=[me, form.partner], act=form.act,
                       billion=gone)  # fmt: skip
    world.set(f"debts/{name}", {**item, **new}, text, [event])


def lend(world: World, turn: Turn, lender: str, borrower: str, billion: float, event):
    """An accepted loan. The borrower has the money in this year, and pays from the next year on."""
    name = key(borrower, lender)
    item = world.debts.get(name) or {"debtor": borrower, "creditor": lender, "billion": 0, "since": world.year,
                                     "planned": 0, "paused_until": 0, "default": None}  # fmt: skip
    turn.loans[name] += billion
    world.set(f"debts/{name}", {**item, "billion": item["billion"] + billion}, "a loan", [event])


def pay(world: World, turn: Turn):
    """The payments of the year, the interest, and what both do to growth."""
    rule = world.rules["debt"]
    for name, item in world.debts.items():
        debtor, creditor, lent = item["debtor"], item["creditor"], turn.loans.get(name, 0)
        if not {debtor, creditor} <= set(world.alive):
            continue
        owed = item["billion"] - lent
        paid = 0 if item["default"] or item["paused_until"] >= world.year else owed * rule["payment"] / 100
        extra = lent + item["planned"] * rule["payment"] / 100 - paid  # what the debtor has more than in the plan
        for player, sign in ((debtor, 1), (creditor, -1)):
            points = sign * growth_from(world, extra / 10 / world.players[player]["gdp"])
            if abs(points) >= 0.0005:
                turn.growth[player].append((points, f"debt of {debtor} to {creditor}", None))
        if item["default"] and world.year < item["default"] + rule["default_years"]:
            turn.growth[debtor].append((-rule["default"], f"no credit after the default to {creditor}", None))
        rest = {
            "billion": owed * (1 + rule["interest"] / 100) - paid + lent,
            "planned": item["planned"] * (1 + (rule["interest"] - rule["payment"]) / 100),
        }
        world.set(f"debts/{name}", {**item, **rest}, "interest and payments")


def in_words(world: World) -> list[str]:
    """The open debts, for the registers."""
    lines = []
    for item in world.debts.values():
        if item["billion"] < 0.5:
            continue
        text = f"{item['debtor']} owes {item['creditor']} {item['billion']:,.0f} billion US$, since {item['since']}. "
        if item["default"]:
            text += f"It does not pay since {item['default']}."
        elif item["paused_until"] >= world.year:
            text += f"No payments until {item['paused_until']}."
        else:
            text += f"It pays {item['billion'] * world.rules['debt']['payment'] / 100:,.0f} billion a year."
        lines.append(text)
    return lines
