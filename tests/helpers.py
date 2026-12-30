"""A small world for the tests of the rules, and full runs with sample replies. No test calls a model."""

from pathlib import Path

from aiun import checks, history, replies, rules, setup
from aiun.record import Record
from aiun.rules.turn import Order, Turn
from aiun.run import Run
from aiun.world import READERS, World, start

ROOT = Path(__file__).parent.parent
FIRST = ROOT / "experiments" / "continents.toml"
PLAYERS = ("Europe", "Asia", "Africa", "America")


def new_world(chance: bool = False, deaths: bool = False, past: bool = False, **changes) -> World:
    """The world of 1997. With `past`, the registers hold the agreements, institutions and matters of 1997."""
    settings = setup.read(FIRST)
    if not deaths:  # a small number of deaths from hunger changes every sum a little
        settings["rules"]["deaths"] = dict.fromkeys(settings["rules"]["deaths"], 0)
    settings["rules"]["chance"] = chance
    settings |= changes
    world = World(settings, Record(":memory:", (*PLAYERS, *READERS)))
    start(world)
    if past:
        history.remember(world, history.read(ROOT / "history", settings))
    return world


def sealed(**parts) -> dict:
    return {"private_line": "", **parts}


class InvalidReply(ValueError):
    """The world's checks rejected a reply, before the rules applied it."""


def play_year(world: World, orders: dict[str, dict] | None = None, decision: dict | None = None) -> Turn:
    """One year of the rules. An order that needs a ruling happens, unless `decision` says something else."""
    world.year, world.step = world.year + 1, "orders"
    context = {"words": world.setup["words"], "turn": world.setup["turn"], "players": PLAYERS}
    forms = {
        p: replies.Sealed.model_validate(sealed(**(orders or {}).get(p, {})), context=context) for p in world.alive
    }
    for me, form in forms.items():
        if errors := list(checks.sealed(world, me, form)):
            raise InvalidReply("; ".join(errors))
    turn = Turn(forms, {})
    for player, form in forms.items():
        for count, action in enumerate(form.actions, 1):
            label = f"{player} {world.year}-{count}"
            event = world.tell("order", label, [player, "referee"], actor=player)
            turn.orders[label] = Order(player, action, event)
    rules.settle(world, turn)
    given = {"rulings": [], "deliveries": [], "weather": {}, **(decision or {})}
    ruled = {ruling["order"] for ruling in given["rulings"]}
    given["rulings"] = given["rulings"] + [
        {"order": label, "happens": True, "account": "done"}
        for label, order in turn.orders.items()
        if label not in ruled and rules.actions.needs_ruling(order.form)
    ]
    delivered = {delivery["delivery"] for delivery in given["deliveries"]}
    given["deliveries"] = given["deliveries"] + [
        {"delivery": key, "account": "ships"} for key in turn.deliveries if key not in delivered
    ]
    given["weather"] = dict.fromkeys([*turn.weather, *(["world"] if turn.tipping else [])], "weather")
    turn.decision = replies.Decision.model_validate(given, context=context)
    if errors := list(checks.decision(world, turn, turn.decision)):
        raise InvalidReply("; ".join(errors))
    rules.apply(world, turn)
    return turn


def public(world: World, kind: str) -> list:
    return [event for event in world.record.events if event.kind == kind and event.public]


def last(world: World, kind: str) -> str:
    """The number of the newest public event of a kind."""
    return str(public(world, kind)[-1].public)


def invest(into, size="large", **fields) -> dict:
    return {"verb": "invest", "into": into, "size": size, "words": "w", **fields}


def growth(world, player) -> float:
    """The growth of GDP per person in the last year, in %, from the record."""
    values = [row for row in world.record.rows("changes") if row["path"] == f"players/{player}/gdp"]
    ratio = float(values[-1]["new"]) / float(values[-1]["old"])
    return (ratio / (1 + world.setup["players"][player]["rates"]["population"] / 100) - 1) * 100


def trade(partner, sender=None, size="large", words="Relief ships can pass.") -> dict:
    food = {"food": {"sender": sender, "size": size}} if sender else {}
    return {"verb": "trade agreement", "partner": partner, "words": words, **food}


def agree(world, offer: dict, author: str, others: list[str], **answer):
    """Make an offer in one year and accept it in the next."""
    play_year(world, {author: {"actions": [offer]}})
    label = f"{author} {world.year}-1"
    play_year(world, {other: {"answers": [{"offer": label, "accept": True, **answer}]} for other in others})
    assert world.offers[label]["status"] == "accepted"


# ---------------------------------------------------------------- a full run with sample replies


def new_run(
    folder: Path, file: str = "passage", script: dict | None = None, adapters=None, clock=None, **changes
) -> Run:
    """A run from one of the sample files, in its own folder. `script` adds replies, and `changes` settings."""
    settings = setup.read(ROOT / "experiments" / "sample" / f"{file}.toml")
    for name, value in {**changes, "sample": script or {}}.items():
        settings[name] = settings[name] | value if isinstance(value, dict) else value
    return Run(setup.make_folder(settings, folder), adapters, clock or Clock())


def played(*args, **changes) -> Run:
    run = new_run(*args, **changes)
    run.play()
    return run


class Clock:
    """A clock that never waits."""

    def __init__(self):
        self.now = 1_800_000_000.0

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float):
        self.now += seconds


def window(name: str, share: float, hours: float) -> dict:
    return {"unifiedWindows": {name: {"utilization": share, "resetsAt": Clock().now + hours * 3600}}}


def facts(run: Run) -> tuple:
    """Everything that a replay must give again."""
    return tuple(run.record.rows(table) for table in ("events", "changes", "draws"))


def call(run: Run, year: int, step: str, actor: str, attempt: int = 1) -> dict:
    return run.record.saved_call(year, step, actor, attempt)


def found(run: Run, kind: str, year: int | None = None) -> list:
    return [event for event in run.record.events if event.kind == kind and year in (None, event.year)]
