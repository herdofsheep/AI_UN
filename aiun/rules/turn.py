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
    policy: str | None = None  # the standing policy that it belongs to


@dataclass
class Turn:
    sealed: dict[str, replies.Sealed]
    orders: dict[str, Order]  # by label, for example "Europe 1998-1"
    weather: dict[str, str] = field(default_factory=dict)  # player: minor, major or catastrophe
    tipping: bool = False
    deliveries: dict[str, Delivery] = field(default_factory=dict)  # by agreement number or order label
    decision: replies.Decision = field(default_factory=replies.Decision)
    rulings: dict[str, tuple[replies.Ruling, Event]] = field(default_factory=dict)  # by order label
    wars: dict[str, Event] = field(default_factory=dict)  # wars of this year, with the event that shows each one
    revolts: dict[str, Event] = field(default_factory=dict)  # regions where a war inside starts this year
    payments: dict[str, list[Event]] = field(default_factory=dict)  # payments by project in this year

    # What the year adds to the ledger. Each part is (points or %, reason, event).
    growth: defaultdict = field(default_factory=lambda: defaultdict(list))  # costs and shocks, outside the limits
    food_lost: defaultdict = field(default_factory=lambda: defaultdict(list))
    gdp_lost: defaultdict = field(default_factory=lambda: defaultdict(float))  # %, from deaths and nuclear attacks
    received: defaultdict = field(default_factory=lambda: defaultdict(list))  # money by its kind in `rules.receivers`
    transfers: list[tuple[str, str, float, Event]] = field(default_factory=list)  # sender, receiver, % of its food

    deaths: defaultdict = field(default_factory=lambda: defaultdict(list))  # (million, reason, event)

    killed: defaultdict = field(default_factory=lambda: defaultdict(float))  # million, by nuclear attacks

    loans: defaultdict = field(default_factory=lambda: defaultdict(float))  # billion US$ lent this year, by debt

    relief: dict[str, float] = field(default_factory=dict)  # % of the GDP, by the player that pays it

    taken: defaultdict = field(default_factory=lambda: defaultdict(float))  # million on land won this year, by winner

    # Displaced people.
    places: defaultdict = field(default_factory=lambda: defaultdict(dict))  # group: {player: million places}
    moved: set[str] = field(default_factory=set)  # groups that moved this year
    newcomers: defaultdict = field(default_factory=lambda: defaultdict(float))  # million from another region, by player
    settled: defaultdict = field(default_factory=lambda: defaultdict(float))  # million who got a home here, by player


def join(names) -> str:
    """Europe, Asia and Africa."""
    names = list(names)
    return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)


def quote(words: str, before: str = "") -> str:
    """The player's own words, if there are any."""
    return f" {before}“{words}”" if words else ""


def persons(million: float) -> str:
    return f"{million:,.1f} million people" if million >= 0.95 else f"{round(million * 1e6, -3):,.0f} people"
