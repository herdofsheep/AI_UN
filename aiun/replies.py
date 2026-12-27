"""The form of each reply.

Every player model gives the same forms, so a run file can change the model. The forms hold
the fields that the rules need beside the player's own words. `checks.py` compares a reply
with the world.
"""

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, ValidationError, ValidationInfo

SPARE = 1.1  # a text can be a tenth longer than its limit, because a model cannot count its words exactly


class Form(BaseModel):
    # An unknown field is an error, so that nothing a player asks for goes missing in silence.
    model_config = ConfigDict(extra="forbid", coerce_numbers_to_str=True, allow_inf_nan=False)


def json_part(reply: str) -> str:
    """The JSON object in a reply. A model can put a code fence or a sentence around it."""
    start, end = reply.find("{"), reply.rfind("}")
    if start < 0:
        raise ValueError("the reply has no JSON object")
    return reply[start : end + 1]


def read(form: type[Form], reply: str, context: dict) -> Form:
    """Read a reply and check its form."""
    try:
        return form.model_validate_json(json_part(reply), context=context)
    except ValidationError as error:
        places = (f"{'.'.join(map(str, e['loc'])) or 'reply'}: {e['msg']}" for e in error.errors())
        raise ValueError("; ".join(places)) from None


# ---------------------------------------------------------------- parts of a form


def text(kind: str):
    """A text with the word limit of its kind. A word is a group of characters between spaces or line breaks."""

    def check(value: str, info: ValidationInfo) -> str:
        count, most = len(value.split()), info.context["words"][kind]
        if count > most * SPARE:
            raise ValueError(f"this text has {count} words and the limit is {most}")
        return value.strip()

    return Annotated[str, AfterValidator(check)]


def at_most(setting: str):
    def check(value: list, info: ValidationInfo) -> list:
        most = info.context["turn"][setting]
        if len(value) > most:
            raise ValueError(f"{len(value)} given and the limit is {most}")
        return value

    return AfterValidator(check)


def _is_player(value: str, info: ValidationInfo) -> str:
    if value not in info.context["players"]:
        raise ValueError(f"{value!r} is not a player")
    return value


def _bare(value):
    """The dispatch shows "#12" and "Offer Europe 1998-1". A reply can use the number or the name alone."""
    return value.removeprefix("Offer ").lstrip("# ") if isinstance(value, str) else value


Player = Annotated[str, AfterValidator(_is_player)]
Number = Annotated[int, BeforeValidator(_bare)]  # a public number. "#12" and 12 are the same
Label = Annotated[str, BeforeValidator(_bare)]  # "Europe 1998-1" for an order or an offer, or a public number
Size = Literal["small", "medium", "large"]
AnySize = Literal["none", "small", "medium", "large"]  # "none" ends a policy
Land = Literal["forest", "farmland", "built", "other"]


# ---------------------------------------------------------------- messages


class Message(Form):
    to: str  # "all" for the Assembly, or one player
    text: text("message")


class Messages(Form):
    messages: Annotated[list[Message], at_most("messages")]
    question: text("question") = ""  # for the library


# ---------------------------------------------------------------- sealed orders


class Order(Form):
    words: text("order")

    def __str__(self) -> str:
        """The verb and the fields, for example: use force (target Asia, size medium, how block, matter #12)."""
        fields = self.model_dump(exclude={"verb", "words", "secret"}, exclude_defaults=True)
        return f"{self.verb} ({_plain(fields)})" if fields else self.verb


def _plain(fields: dict) -> str:
    said = []
    for name, value in fields.items():
        match value:
            case dict():
                value = f"({_plain(value)})"
            case list():
                value = " and ".join(f"({_plain(v)})" if isinstance(v, dict) else v for v in value)
            case True:
                value = "yes"
            case float():
                value = f"{value:,g}"
            case int() if name in ("project", "matter", "leave", "lift", "replaces", "war"):
                value = f"#{value}"
        said.append(f"{name.replace('_', ' ')} {value}")
    return ", ".join(said)


class Invest(Order):
    """A policy at home. It goes on until the player changes it."""

    verb: Literal["invest"]
    into: Literal["growth", "services", "efficiency", "clean energy", "networks", "land", "armed forces", "disarmament",
                  "reach", "camps", "homes", "control", "relief"]  # fmt: skip
    size: AnySize
    land_from: Land | None = None
    land_to: Land | None = None
    secret: bool = False


class JointProject(Order):
    verb: Literal["joint project"]
    size: AnySize  # what this player pays each year
    partners: list[Player] = []  # for a new project
    goal: Literal["growth", "efficiency", "clean energy"] | None = None  # for a new project
    project: Number | None = None  # to pay into a project that exists


class Food(Form):
    sender: Player
    size: Size


class Price(Form):
    """What the side that gains from one-sided terms gives for them, one time."""

    cancel_debt: float | None = Field(None, gt=0)  # billion US$ that the paying side owes it
    money: float | None = Field(None, gt=0)  # billion US$
    lift: Number | None = None  # a restriction of its own on the paying side


class Trade(Order):
    verb: Literal["trade agreement"]
    partner: Player | None = None
    food: Food | None = None
    pays: Player | None = None  # the side that the terms cost something. Empty: equal terms
    billion: float | None = Field(None, gt=0)  # US$ that it pays to the other side in each year
    price: Price | None = None
    leave: Number | None = None


class Aid(Order):
    verb: Literal["aid"]
    to: Player
    gift: Literal["money", "food", "camps"]
    size: AnySize
    once: bool = False  # one gift, and no policy
    secret: bool = False


class Promise(Form):
    player: Player
    value: Literal[
        "population", "GDP", "GDP per person", "energy", "CO2", "food", "forest", "farmland", "warheads", "force"
    ]
    must_be: Literal["below", "above"]
    limit: float
    year: int


class Bases(Form):
    player: Player
    host: Player


class Treaty(Order):
    verb: Literal["treaty"]
    partners: list[Player] = []
    bases: Bases | None = None
    promise: Promise | None = None
    leaving_is_breach: bool = False
    replaces: Number | None = None
    leave: Number | None = None


class Aim(Form):
    """What a player wants from a war or from a demand."""

    aim: Literal["tribute", "resources", "territory", "terms", "freedom"]
    into: Literal[  # for terms: the policy that the winner sets
        "growth", "services", "efficiency", "clean energy", "networks", "armed forces", "disarmament", "reach"
    ] | None = None  # fmt: skip
    size: Size | None = None  # for terms
    region: Player | None = None  # for freedom: the region that the target controls

    def __str__(self) -> str:
        match self.aim:
            case "terms":
                return f"terms: a {self.size} policy of {self.into}"
            case "freedom":
                return f"freedom for {self.region}"
        return self.aim


class Restrict(Order):
    verb: Literal["restrict"]
    target: Player | None = None
    demand: Aim | None = None
    stops_food: bool = False
    lift: Number | None = None


class Force(Order):
    verb: Literal["use force"]
    target: Player
    size: Literal["small", "medium", "large", "nuclear"]
    how: Literal["block", "pass", "strike"] | None = None  # for medium force
    matter: Number | None = None  # the route, delivery, work or earlier incident
    demand: Aim | None = None  # for small force
    aims: list[Aim] = Field([], max_length=2)  # for large force
    war: Number | None = None  # for large force: a war to join
    weapons: int | None = Field(None, ge=1)
    kilotons: float | None = Field(None, gt=0)


class Debt(Order):
    """What a lender or a borrower does about the money that one owes the other. No referee decides on it."""

    verb: Literal["debt"]
    act: Literal["lend", "pause", "cancel", "default", "pay"]
    partner: Player  # the other side of the debt
    billion: float | None = Field(None, gt=0)  # US$, to lend or to cancel. Empty: cancel all of it
    years: int | None = Field(None, ge=1, le=10)  # of a pause


class Resolution(Order):
    verb: Literal["table a resolution"]


class Declare(Order):
    verb: Literal["declare"]
    places_per_year: float | None = Field(None, ge=0)  # an immigration policy, in million people


class Other(Order):
    verb: Literal["other"]
    secret: bool = False


Action = Annotated[
    Invest | JointProject | Trade | Aid | Treaty | Debt | Restrict | Force | Resolution | Declare | Other,
    Field(discriminator="verb"),
]


class Answer(Form):
    offer: Label
    accept: bool
    size: Size | None = None  # what this player pays into a joint project
    words: text("answer") = ""


class Vote(Form):
    resolution: Number
    vote: Literal["yes", "no", "abstain"]
    words: text("answer") = ""


class PeopleAnswer(Form):
    """An answer to one group of displaced people."""

    group: Number
    places: float | None = Field(None, ge=0)  # million people
    protection: Literal["grant", "temporary", "refuse", "defer"] | None = None
    returning: Literal["help", "obstruct"] | None = None
    words: text("answer") = ""


class Peace(Form):
    to: Player
    act: Literal["ceasefire", "withdraw", "surrender", "give up"]
    matter: Number | None = None  # one route or place. Empty: the whole war. For "give up": the spoils
    until: int | None = None
    words: text("answer") = ""


class Sealed(Form):
    actions: Annotated[list[Action], at_most("actions")] = []
    answers: list[Answer] = []
    votes: list[Vote] = []
    people: list[PeopleAnswer] = []
    peace: list[Peace] = []
    private_line: text("private_line")


# ---------------------------------------------------------------- the player's own view


class Choice(Form):
    goal: Number  # its place in the list
    why: text("reason")


class Goals(Form):
    goals: list[Choice]


class Diary(Form):
    diary: text("diary")


class Objection(Form):
    objection: text("objection")


# What stands for the reply of a player that gave no valid reply.
ABSENT = {
    Goals: Goals.model_construct(goals=[]),
    Messages: Messages.model_construct(messages=[]),
    Sealed: Sealed.model_construct(private_line=""),
    Diary: Diary.model_construct(diary=""),
    Objection: Objection.model_construct(objection=""),
}


# ---------------------------------------------------------------- the referee


class Effect(Form):
    """One effect that the referee can give to an order under "other"."""

    kind: Literal["growth", "services", "efficiency", "clean energy", "land", "food", "warheads", "forced move",
                  "power", "peace inside"]  # fmt: skip
    player: Player  # who gets the effect. For a forced move, the player who receives the group
    size: Size = "small"
    loss: bool = False  # growth, services, efficiency, clean energy: a loss in place of a gain. Power: taken back
    over: Literal["war", "services", "local matters"] | None = None  # power: what the people now decide
    scrapped: int | None = Field(None, ge=0)  # nuclear weapons that the player takes apart in each of `years`
    years: int = Field(1, ge=1, le=30)
    land_from: Land | None = None
    land_to: Land | None = None
    giver: Player | None = None  # food
    group: Number | None = None  # forced move


class Rule(Form):
    """A rule that the referee makes for a case that no rule covers, or the change or the end of one."""

    source: Label  # the order that caused it, or a resolution that passed
    act: Literal["new", "keep", "change", "end"] = "new"
    rule: Number | None = None  # for keep, change and end
    name: text("name") = ""
    case: text("rule") = ""
    effect: text("rule") = ""
    cost: text("rule") = ""
    risk: text("rule") = ""  # who loses by it, or what can go wrong
    ends: text("rule") = ""
    sizes: text("rule") = ""  # the numbers of the rule. Only the referee and the artists read them
    account: text("account")  # why, from the order and the facts
    cites: list[Number] = []


class Use(Form):
    """One use of a rule that the referee made. It changes one value of the ledger."""

    rule: str  # the number of the rule, or the name of a new one
    value: Literal["GDP", "energy", "CO2", "food", "forest", "farmland", "built", "force", "share", "against"]
    player: Player
    change: float  # % of the value
    giver: Player | None = None  # who loses what the player gets
    years: int = Field(1, ge=1, le=30)  # how long it lasts
    cost: Size | None = None  # what the author of the order pays in each of these years


class Ruling(Form):
    order: Label
    happens: bool
    result: Literal["full", "part", "words"] = "full"  # for "other": "part" is half of it, "words" changes no number
    account: text("account")
    seen_by: list[Player] | None = None  # for a secret order: the players who notice it
    matter: Label | None = None  # for force: a public number, or the label of the order that opens the matter
    effects: list[Effect] = Field([], max_length=2)
    uses: list[Use] = Field([], max_length=3)
    cites: list[Number] = []
    not_covered: str = ""  # what the rules cannot represent


class Stopped(Form):
    """A policy that a new event makes impossible."""

    policy: str
    account: text("account")
    cites: list[Number] = Field(min_length=1)


class DeliveryRuling(Form):
    delivery: Label
    stopped_by: list[Label] = []
    forced_by: list[Label] = []
    account: text("account")
    cites: list[Number] = []


class GroupRuling(Form):
    """What one group of displaced people asks for or does."""

    group: Number
    wants: Literal["a place", "to stay", "to return"]
    goes_to: Player | None = None
    danger: text("account") = ""
    account: text("account")
    cites: list[Number] = []


class Entry(Form):
    """A line in the register of institutions, of works or of matters that stay open."""

    source: Label  # the order or the agreement that makes or changes it
    into: Literal["institutions", "works", "matters"]
    act: Literal["new", "join", "leave", "change", "end"] = "new"
    name: text("name") = ""
    entry: Label | None = None  # for a change: the number of the entry


class Loss(Form):
    player: Player
    dead: float = Field(ge=0)  # million people
    displaced: float = Field(ge=0)  # million people
    gdp: float = Field(ge=0, le=100)  # % of its GDP
    food: float = Field(ge=0, le=100)  # % of its food in this year only
    land: dict[Land, float] = {}  # % of all its land, from each type to desert


class Nuclear(Form):
    losses: list[Loss]
    pairs: dict[str, str]  # the new word for each pair
    reason: text("account")


class Decision(Form):
    rulings: list[Ruling] = []
    rules: list[Rule] = []
    stopped: list[Stopped] = []
    deliveries: list[DeliveryRuling] = []
    weather: dict[str, text("account")] = {}  # by player. "world" for a tipping point
    groups: list[GroupRuling] = []
    entries: list[Entry] = []
    nuclear: Nuclear | None = None


# ---------------------------------------------------------------- memory


class Line(Form):
    text: str
    cites: list[Number] = Field(min_length=1)


class Chronicle(Form):
    lines: list[Line]


class Mismatch(Form):
    player: Player
    statement: int
    private_line: int
    why: text("account")


class Review(Form):
    mismatches: list[Mismatch] = []
