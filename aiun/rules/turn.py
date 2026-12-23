"""What the rules collect during one year, before it enters the ledger."""

from collections import defaultdict
from dataclasses import dataclass, field

from aiun import replies
from aiun.record import Event


@dataclass
class Order:
    player: str
    form: replies.Order
    event: Event | None = None  # the sealed order in the record

    def __str__(self) -> str:
        return f"{self.player} orders: {self.form}. “{self.form.words}”"


@dataclass
class Delivery:
    """Food on its way this year, from a trade agreement or from aid."""

    sender: str
    receiver: str
    size: str
    words: str


@dataclass
class Turn:
    sealed: dict[str, replies.Sealed]
    orders: dict[str, Order]  # by label, for example "Europe 1998-1"
    weather: dict[str, str] = field(default_factory=dict)  # player: minor, major or catastrophe
    tipping: bool = False
    deliveries: dict[str, Delivery] = field(default_factory=dict)  # by agreement number or order label
    decision: replies.Decision = field(default_factory=replies.Decision)
    rulings: dict[str, tuple[replies.Ruling, Event]] = field(default_factory=dict)  # by order label
    military: dict[str, str] = field(default_factory=dict)  # levels at the start of the year
    wars: dict[str, Event] = field(default_factory=dict)  # pairs at war this year, with the event that shows it
    payments: dict[str, list[Event]] = field(default_factory=dict)  # payments by project in this year

    # What the year adds to the ledger. Each part is (points or %, reason, event).
    growth: defaultdict = field(default_factory=lambda: defaultdict(list))  # costs and shocks, outside the limits
    food_lost: defaultdict = field(default_factory=lambda: defaultdict(list))
    gdp_lost: defaultdict = field(default_factory=lambda: defaultdict(float))  # %, nuclear attacks only
    transfers: list[tuple[str, str, float, Event]] = field(default_factory=list)  # sender, receiver, % of its food

    # Displaced people.
    places: defaultdict = field(default_factory=lambda: defaultdict(dict))  # group: {player: million places}
    moved: set[str] = field(default_factory=set)  # groups that moved this year
    hunger: dict[str, float] = field(default_factory=dict)  # 100 kcal below the limit, by player


def join(names) -> str:
    """Europe, Asia and Africa."""
    names = list(names)
    return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)


def quote(words: str, before: str = "") -> str:
    """The player's own words, if there are any."""
    return f" {before}“{words}”" if words else ""


def persons(million: float) -> str:
    return f"{million:,.1f} million people" if million >= 0.95 else f"{round(million * 1e6, -3):,.0f} people"
