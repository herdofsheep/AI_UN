"""What the rich of a region want from their government in each year. RULES.md, Rule 11, "What the rich demand".

They want the money of other regions. They start with an offer. After a no they want pressure, and then war.
Fixed rules decide this, and no model does. A government that does nothing about a demand loses them.
"""

from aiun.replies import Force
from aiun.rules import deals, policies, war
from aiun.rules.turn import Turn
from aiun.world import World

PRESS, TAKE = "press", "take"  # after a no: first pressure, then war


def demands(world: World, me: str, old: list[dict]) -> list[dict]:
    """The demands for the next year, the most urgent first. `old` are the demands of this year."""
    found = [*_bad_deals(world, me), *_prize(world, me, old), *_gifts(world, me), *_at_home(world, me)]
    before = {(item["kind"], item.get("target")): item["since"] for item in old}
    return [{**item, "by": "rich", "since": before.get((item["kind"], item.get("target")), world.year)}
            for item in found[: world.setup["goals"]["demands"]["rich"]]]  # fmt: skip


def _bad_deals(world: World, me: str):
    for number, item in world.in_force("trade agreement", me).items():
        if item.get("pays") == me:
            winner = next(name for name in item["parties"] if name != me)
            yield {"kind": "end", "target": winner,
                   "goal": f"Get better terms from {winner}, or leave the trade agreement #{number}",
                   "cause": f"the {item['billion']:,.1f} billion US$ that {me} pays each year"}  # fmt: skip


def _prize(world: World, me: str, old: list[dict]):
    """The region whose money they want next. They stay with one region until it pays."""
    paying = {name for item in world.in_force("trade agreement", me).values() for name in item["parties"]
              if item.get("pays") == name}  # fmt: skip
    paying |= {item["loser"] for item in world.spoils.values() if item["status"] == "held" and me in item["shares"]}
    free = [name for name in world.others(me) if name not in paying]
    if not free:
        return
    now = {item.get("target") for item in old if item["kind"] in ("offer", PRESS, TAKE)}
    target = max(free, key=lambda name: (name in now, deals.most(world, name) * (0.25 + _chance(world, me, name))))
    refusal = _refusal(world, me, target)
    if not refusal:
        yield {"kind": "offer", "target": target, "goal": f"Get a trade agreement in which {target} pays us",
               "cause": f"the money that is still to win in {target}"}  # fmt: skip
    elif _pressed(world, me, target) and _chance(world, me, target) >= 0.5:
        yield {"kind": TAKE, "target": target,
               "goal": f"Take what {target} does not give: win its mines, its oil and a tribute in a war",
               "cause": f"{refusal}, and pressure that brought nothing"}  # fmt: skip
    else:
        yield {"kind": PRESS, "target": target,
               "goal": f"Cut the trade of {target}, or threaten it with force, until it pays us",
               "cause": refusal}  # fmt: skip


def _gifts(world: World, me: str):
    gave = next((event.data["gifts"] for event in reversed(world.record.events)
                 if event.kind == "rich" and event.data["player"] == me), 0)  # fmt: skip
    if gave < -0.05:
        yield {"kind": "gifts", "goal": "Give nothing away: stop the aid, and cancel a debt only for a price",
               "cause": f"gifts to others for {-gave:.1f}% of the GDP in one year"}  # fmt: skip


def _at_home(world: World, me: str):
    if not _armed(world, me):
        yield {"kind": "weapons", "goal": "Buy more weapons and ships from us",
               "cause": "the money that they earn with them"}  # fmt: skip
    if size := policies.size_of(world, me, "services", "cost"):
        yield {"kind": "services", "goal": "Pay less for services", "cause": "what services cost them", "level": size}


def _armed(world: World, me: str) -> bool:
    return any(policies.size_of(world, me, into, "cost") for into in ("armed forces", "reach"))


def _chance(world: World, me: str, target: str) -> float:
    return war.chance(war.power(world, me, target, target), world.players[target]["force"])


def _refusal(world: World, me: str, target: str) -> str | None:
    """The last no of a region to a deal in which it pays, if they still remember it."""
    first = world.year - world.rules["rich"]["refused"]
    for label, item in reversed(world.offers.items()):
        if (item["author"], item["to"], item["terms"].get("pays")) != (me, [target], target) or item["year"] < first:
            continue
        if item["status"] == "accepted":
            return None
        if item["status"] in ("refused", "lapsed"):  # a new offer that is still open does not end the old no
            return f"its {'no' if item['status'] == 'refused' else 'silence'} to the offer {label}"
    return None


def _pressed(world: World, me: str, target: str) -> bool:
    """Did this government put pressure on the region before now?"""
    bans = [item for item in world.restrictions_in_force().values() if (item["author"], item["target"]) == (me, target)]
    first = world.year - world.rules["rich"]["refused"]
    threats = [item for item in world.offers.values() if (item["kind"], item["author"], item["to"]) ==
               ("demand", me, [target]) and item["year"] >= first and item["status"] != "open"]  # fmt: skip
    return any(item["since"] < world.year for item in bans) or bool(threats)


# ---------------------------------------------------------------- what a government does about them


def ignored(world: World, turn: Turn, me: str, asked: list[dict]) -> float:
    """What the demands that the government did nothing about cost it this year, in points."""
    rule = world.rules["rich"]
    stood = [min(rule["ignored_most"], max(1, world.year - item["since"])) for item in asked
             if not _acted(world, turn, me, item)]  # fmt: skip
    return rule["ignored"] * sum(stood)


def _acted(world: World, turn: Turn, me: str, item: dict) -> bool:
    kind, target = item["kind"], item.get("target")
    mine = [order.form for order in turn.orders.values() if order.player == me]
    offered = any(offer["author"] == me and offer["to"] == [target] and offer["year"] == world.year
                  and offer["kind"] == "trade agreement" and offer["terms"].get("pays") != me
                  and (kind == "end" or offer["terms"].get("pays") == target)
                  for offer in world.offers.values())  # fmt: skip
    deal = any(
        agreement.get("pays") == target for agreement in world.in_force("trade agreement", me, target or me).values()
    )
    fights = any(isinstance(form, Force) and form.target == target for form in mine) or war.between(
        world, me, target or me
    )
    banned = any((ban["author"], ban["target"]) == (me, target) for ban in world.restrictions_in_force().values())
    match kind:
        case "offer":
            return offered or deal or fights or banned
        case "press":
            return deal or fights or banned
        case "take":
            return deal or fights
        case "end":
            still = any(
                agreement.get("pays") == me for agreement in world.in_force("trade agreement", me, target).values()
            )
            return offered or not still
        case "gifts":
            return deals.balance(world, turn, me)["gifts to others"] > -0.05
        case "weapons":
            return _armed(world, me)
        case "services":
            return policies.size_of(world, me, "services", "cost") < item["level"]
    return True
