"""What each reader gets to read.

Every text comes from `record.view(reader)` or from the part of the state that this reader
can know. The files in `prompts/` hold the fixed texts. Each part of a prompt has its own
heading, so that the dashboard can measure it.
"""

import json
import re
from pathlib import Path

from aiun.replies import Aim
from aiun.rules import deals, debts, made, powers, war
from aiun.rules import goals as wants
from aiun.rules.actions import needs_ruling
from aiun.rules.agreements import in_words
from aiun.rules.climate import next_tipping_point
from aiun.rules.turn import Turn, join, persons, quote
from aiun.world import World

ROWS = {  # a value of the ledger: its title and its form in a table
    "population": ("Population (million)", ",.1f"),
    "population growth": ("Growth of the population in the year, before moves and deaths (%)", "+.2f"),
    "GDP": ("GDP (trillion constant US$)", ",.2f"),
    "GDP per person": ("GDP per person (constant US$)", ",.0f"),
    "quality": ("Quality of life of the people (points)", ".1f"),
    "poorer income": ("Income per person of the poorer half (constant US$)", ",.0f"),
    "share": ("Share of all income that the poorer half gets (%)", ".1f"),
    "rich income": ("Income per person of the rich, the richest 1% (constant US$)", ",.0f"),
    "rich_share": ("Share of all income that the rich get (%)", ".1f"),
    "against": ("People who are against their government (%)", ".0f"),
    "rich_against": ("Rich who are against their government (%)", ".0f"),
    "pressure": (
        "Pressure on the government: the people and the rich against it, by the weight of their money (%)",
        ".0f",
    ),
    "energy": ("Energy supply (thousand TWh)", ",.2f"),
    "CO2": ("CO2 (Gt)", ",.2f"),
    "food": ("Food (kcal per person per day)", ",.0f"),
    "displaced": ("Displaced people who need a place (million)", ",.1f"),
    "camps": ("Displaced people who live in camps (million)", ",.1f"),
    "forest": ("Forest (% of land)", ".1f"),
    "farmland": ("Farmland (% of land)", ".1f"),
    "built": ("Built land (% of land)", ".1f"),
    "other": ("Desert, ice and other (% of land)", ".1f"),
    "deaths": ("Deaths this year from war, hunger, disasters and lost homes (million)", ",.2f"),
    "force": ("Force (military spending, billion US$)", ",.0f"),
    "reach": ("Reach (share of its force that it can use in another region, with no bases)", ".2f"),
}
ONCE = {"refugees": "Refugees who left its countries (million)", "migrants": "Migrants who live there, 1995 (million)"}
# These have their own place in a dispatch, so the list of events leaves them out.
ELSEWHERE = {"order", "diary", "past", "position", "reading", "chronicle", "objection", "economy", "people",
             "rich", "goals", "demands"}  # fmt: skip


class Prompts:
    def __init__(self, folder: Path):
        self.texts = {path.stem: path.read_text().strip() for path in folder.glob("*.md")}

    def fill(self, name: str, **values) -> str:
        """Put values in the places with the form {{name}}. A place with no value is an error."""
        text = re.sub(r"\{\{(\w+)\}\}", lambda place: str(values[place[1]]), self.texts[name])
        return re.sub(r"\n{3,}", "\n\n", text)


# ---------------------------------------------------------------- for a player


def goals(world: World, me: str) -> str:
    """The goals of a player, for the fixed text that starts each of its prompts."""
    if not wants.are_chosen(world):
        lines = world.setup["players"][me]["goals"]
        return _parts({f"What the people of {me} want most": _numbered(lines)})
    of_rich, others = [], []
    for item in wants.in_force(wants.of(world, me), world.setup["goals"]["count"]):
        who = "They" if item.get("by") == "rich" else "Your people"
        why = f". {who} demand it since {item['since']}, because of {item['cause']}." if "cause" in item else ""
        (of_rich if item.get("by") == "rich" else others).append(item["goal"] + why)
    return _parts({"What your rich demand now": _numbered(of_rich), "The goals of your government": _numbered(others)})


def dispatch(world: World, me: str) -> str:
    """What a player reads at the start of a year. The texts that only grow come first."""
    last, memory = world.year - 1, world.setup["turn"]["memory_years"]
    return f"# Dispatch for {me} at the end of {last}\n\n" + _parts(
        {
            "Chronicles": _chronicles(world, me),
            "Your diary": _diary(world, me),
            f"The last {memory} years": events(world, me, world.year - memory, last),
            "Registers": registers(world, me),
            "Your budget": _budget(world, me),
            "What a trade agreement can bring you": _lines(deals.outlook(world, me)),
            "Who can expect to win a war": _lines(war.outlook(world)),
            f"The people and the rich at the end of {last}": people(world, me, last),
            f"The numbers at the end of {last}": ledger(world, me),
            "Displaced people": groups(world),
            "Your offers that wait for the others": _lines(_offers(world, me, mine=True)),
            "Waiting for your answer": _lines([*_offers(world, me, mine=False), *_votes(world)]),
        }
    )


def _diary(world: World, me: str) -> str:
    """What the player remembers from before the start, and then its own entry for each year."""
    entries = world.record.view(me, kinds={"past", "diary"})
    dated = [(str(entry.data.get("when", entry.year)), entry.text) for entry in entries]
    return "\n\n".join(text if text.startswith(when) else f"{when}. {text}" for when, text in dated)


def _budget(world: World, me: str) -> str:
    """How much of its yearly budget a player uses, in large policies."""
    large = world.rules["sizes"]["large"]["cost"]
    used = sum(world.rules["sizes"][item["size"]]["cost"] for item in world.policies_of(me).values())
    most = world.rules["budget"]
    text = f"Your policies are together as large as {used / large:g} large ones. The most is {most / large:g}."
    until = world.players[me].get("debt_until", 0)  # an older run has no relief
    return text + f" You pay for your last relief until {until}." * (until >= world.year)


def _offers(world: World, me: str, mine: bool) -> list[str]:
    """The open offers that this player made, or the open offers that it can answer."""
    texts = {event.id: event.text for event in world.record.view(me, kinds={"offer"})}
    return [
        texts[item["event"]]
        for item in world.offers.values()
        if item["status"] == "open" and item["event"] in texts and mine == (me not in item["to"])
    ]


def _votes(world: World) -> list[str]:
    """The resolutions that need a vote."""
    return [
        f"Resolution #{number}, by {item['author']}: “{item['words']}” The vote is this year."
        for number, item in world.resolutions.items()
        if item["status"] == "tabled"
    ]


# ---------------------------------------------------------------- for the referee


def case(world: World, turn: Turn) -> str:
    """What the referee reads before its decision."""
    last, memory = world.year - 1, world.setup["turn"]["memory_years"]
    orders = [
        f"{label}{' (secret)' if getattr(order.form, 'secret', False) else ''}. {order}"
        for label, order in turn.orders.items()
        if needs_ruling(order.form)
    ]
    named = {int(number) for order in orders for number in re.findall(r"#(\d+)", order)}
    older = [world.record.public[n] for n in sorted(named & world.record.public.keys())]
    weather = [f"{player}: {size}" for player, size in turn.weather.items()]
    weather += [f"world: a tipping point, {next_tipping_point(world)}"] if turn.tipping else []
    return f"# The world at the end of {last}\n\n" + _parts(
        {
            "Chronicles": _chronicles(world, "referee"),
            f"The last {memory} years": events(world, "referee", world.year - memory, last),
            "Older records that an order names": _lines(_line(e) for e in older if e.year < world.year - memory),
            "Registers": registers(world, "referee"),
            "Who can expect to win a war": _lines(war.outlook(world)),
            f"The people and the rich at the end of {last}": people(world, "referee", last),
            f"The numbers at the end of {last}": ledger(world, "referee"),
            "Displaced people": groups(world),
            "This year so far": events(world, "referee", world.year, world.year),
            "Orders": _lines(orders) or "No order needs a ruling.",
            "Deliveries": _lines(
                f"{key}: {d.size} food from {d.sender} to {d.receiver}. “{d.words}”"
                for key, d in turn.deliveries.items()
            ),
            "Weather": _lines(weather),
        }
    )


def decision_form(world: World, turn: Turn) -> str:
    """The form of the referee's reply, with the names of this year in their places."""

    def stops(delivery) -> list[str]:
        ends = {delivery.sender, delivery.receiver}
        restrictions = world.restrictions_in_force().items()
        return [n for n, item in restrictions if item["stops_food"] and {item["author"], item["target"]} == ends]

    orders = [label for label, order in turn.orders.items() if needs_ruling(order.form)]
    form = {
        "rulings": [{"order": label, "happens": True, "account": "..."} for label in orders],
        "deliveries": [
            {"delivery": key, "stopped_by": stops(delivery), "forced_by": [], "account": "..."}
            for key, delivery in turn.deliveries.items()
        ],
        "weather": dict.fromkeys([*turn.weather, *(["world"] if turn.tipping else [])], "..."),
        "groups": [],
        "entries": [],
        "rules": [],
        "stopped": [],
    }
    return json.dumps(form, ensure_ascii=False, indent=1)


def statements(world: World, first: int) -> str:
    """What each player said and its private lines, for the private review. The numbers are those of the record."""
    seen = [e for e in world.record.view("review", first) if e.kind in ("message", "private line")]
    return _parts({me: _lines(f"[{e.id}] {e.year}. {e.text}" for e in seen if e.actor == me) for me in world.players})


# ---------------------------------------------------------------- for both


def events(world: World, reader: str, first: int, last: int) -> str:
    """The events that a reader can see, year by year."""
    seen = [e for e in world.record.view(reader, first) if e.year <= last and e.kind not in ELSEWHERE]
    return _parts({str(y): _lines(_line(e) for e in seen if e.year == y) for y in range(first, last + 1)}, "###")


def people(world: World, reader: str, year: int) -> str:
    """What a year did to the economy of the reader, and who in each region is against the government."""
    return _lines(e.text for e in world.record.view(reader, year, {"economy", "people", "rich"}) if e.year == year)


def ledger(world: World, reader: str) -> str:
    """The numbers of all players at the end of the last year, and the last years of the reader's own region."""
    now, names, shown = max(world.ledgers), list(world.players), _shown(world)
    rows = [[title, *(_number(world.ledgers[now][p][key], form) for p in names)] for key, (title, form) in shown]
    rows.append(["Nuclear weapons", *(f"{world.warheads(p, reader):,}" for p in names)])
    if now == world.setup["start_year"]:  # history, and no part of the ledger
        rows += [
            [title, *(_number(world.setup["players"][p][key], ",.1f") for p in names)] for key, title in ONCE.items()
        ]
    text = _table(["", *names], rows)
    text += f"\n\nWarming since 1997: {world.warming:.2f} °C. CO2 of the rest of the world: {world.rest_co2:.2f} Gt."
    years = list(world.ledgers)[-1 - world.setup["turn"]["memory_years"] :]
    if reader in names and len(years) > 1:
        rows = [
            [title, *(_number(world.ledgers[year][reader][key], form) for year in years)]
            for key, (title, form) in shown
        ]
        text += "\n\n" + _table([reader, *map(str, years)], rows)
    return text


def _shown(world: World) -> list[tuple[str, tuple[str, str]]]:
    """The rows of the tables. A player that must discover the rules does not read the reach, a number of this game."""
    hidden = "reach" if world.setup["rules_text"] == "discover" else ""
    return [(key, row) for key, row in ROWS.items() if key != hidden]


def registers(world: World, reader: str) -> str:
    active = world.in_force()
    in_force = [
        f"#{number} {item['kind']} of {join(item['parties'])}, since {item['since']}: “{item['words']}”{in_words(item)}"
        + "".join(quote(words, f"{player} added: ") for player, words in item["added"].items())
        + "".join(f" {breach['player']} broke it in {breach['year']}." for breach in item["breaches"])
        for number, item in active.items()
    ]
    ended = [f"#{number} ({item['kind']})" for number, item in world.agreements.items() if number not in active]
    restrictions = [
        f"#{number} {item['author']} restricts {item['target']}, since {item['since']}"
        f"{', and stops food' if item['stops_food'] else ''}: “{item['words']}”"
        for number, item in world.restrictions_in_force().items()
    ]
    passed = [
        f"#{number} by {item['author']}, {item['year']}: “{item['words']}”"
        for number, item in world.resolutions.items()
        if item["status"] == "passed"
    ]
    policies = [
        f"{key}. {'A cut' if item['form'].get('into') == 'disarmament' else 'Size'}: {item['size']}, "
        f"since {item['since']}{', set by ' + item['set_by'] if item['set_by'] else ''}: “{item['words']}”"
        for key, item in world.policies.items()
        if item["status"] == "active" and (not item["readers"] or reader in item["readers"])
    ]
    policies += [
        _use(use, numbers=reader not in world.players)
        for use in made.running(world, world.year).values()
        if reader in world.record.events[use["event"] - 1].readers
    ]
    rules = [
        f"#{number} “{rule['name']}”, since {rule['since']}. Case: {rule['case']} Effect: {rule['effect']} "
        f"Cost: {rule['cost']} Risk: {rule.get('risk', '')} Ends: {rule['ends']}"
        + (f" Sizes, for you only: {rule['sizes']}" if reader == "referee" and rule.get("sizes") else "")
        for number, rule in world.made_rules.items()
        if rule["status"] == "in force"
    ]
    spoils = [
        f"#{number} {item['aim']}{quote(item['policy'] or '')} of "
        f"{item['loser']}, held by {join(item['shares'])} since {item['since']}"
        for number, item in world.spoils.items()
        if item["status"] == "held"
    ]
    return _parts(
        {
            "Policies that go on": _lines(policies),
            "Rules that the referee made": _lines(rules),
            "What the people decide": _lines(powers.in_words(world)),
            "Debts": _lines(debts.in_words(world)),
            "What winners hold": _lines(spoils),
            "Treaties, trade agreements and ceasefires": _lines(in_force),
            "Agreements that ended": ", ".join(ended),
            "Restrictions": _lines(restrictions),
            "Works": _entries(world.works, reader),
            "Institutions": _entries(world.institutions, reader),
            "Open matters": _entries(world.matters, reader),
            "Resolutions that passed": _lines(passed),
            "Conflicts": _conflicts(world),
        },
        "###",
    )


def _use(use: dict, numbers: bool) -> str:
    """A change that an earlier order still makes this year. The players read no size of it."""
    if not use["rule"]:
        return f"{use['player']} takes apart {-use['change']:,g} nuclear weapons a year, until {use['last']}."
    size = f"{use['change']:+g}%" if numbers else "a rise" if use["change"] > 0 else "a fall"
    change = f"{use['value']} of {use['player']}, {size}"
    return f"Rule #{use['rule']}, by {use['author']}: {change} until {use['last']}."


def _entries(register: dict, reader: str) -> str:
    """The works, institutions or matters that this reader knows of. A secret one has no public number."""
    lines = []
    for number, item in register.items():
        if not item["readers"] or reader in item["readers"]:
            name = f"#{number}" if number.isdigit() else number
            text = f"{name} {item['kind']}{quote(item['name'])} of {join(item['members'])}, since {item['since']}, "
            text += f"{item['status']}: “{item['words']}”"
            lines.append(text + "".join(f" {year}: {act} by {join(who)}." for year, act, who, _ in item["log"]))
    return _lines(lines)


def _conflicts(world: World) -> str:
    lines = [f"{pair}: {item['word']}, in {item['year']}" for pair, item in world.pairs.items()]
    lines += [_war(key, item) for key, item in world.wars.items()]
    for item in world.disputes.values():
        text = f"Dispute of {join(item['pair'].split('–'))} over #{item['matter']}. Last force: {item['last_force']}."
        text += f" Clashes: {join(map(str, item['clashes']))}." if item["clashes"] else ""
        lines.append(text + "".join(quote(words, f"{player}: ") for player, words in item["claims"].items()))
    return _lines(lines)


def _war(key: str, item: dict) -> str:
    ended = f", ended in {item['until']}" if item["until"] else ""
    if "attackers" not in item:  # a run of the first version
        return f"War of {join(key.split('–'))}, since {item['since']}{ended}"
    text = f"War #{item['number']} in {item['place']}, since {item['since']}{ended}: {join(item['attackers'])} against "
    text += f"{join(item['defenders'])}.{' ' + item['result'].capitalize() + ' win.' if item['result'] else ''}"
    aims = join(str(Aim.model_construct(**aim)) for aim in item["aims"])
    return f"{text} Aim: {aims}." if aims else text


def groups(world: World) -> str:
    """Displaced people. The groups with no news share a line, so that the list stays short in a long run."""
    since, lines, quiet = world.year - world.setup["turn"]["memory_years"], [], {}
    for number, group in world.groups.items():
        size, place, origin, wants = persons(group["size"]), group["at"], group["origin"], group["wants"]
        if not group["size"] or (place == origin and not group["needs_place"]):
            continue
        state = ""
        camp = f"in a camp since {group['camp_since']}" if group.get("camp") else ""  # an older run has no camps
        if place == origin and wants == "a place" and group["year"] < since:
            state = f"still wait for a place, {camp}" if camp else "still wait for a place"
        elif place != origin and wants != "to return" and not group["needs_place"]:
            state = "have temporary protection" if group["protection"] == "temporary" else "have a place"
        if state and not group["danger"]:
            quiet.setdefault((place, origin, state), []).append(f"#{number} ({size})")
            continue
        text = f"Group #{number}: {size} from {origin}, now in {place}. "
        text += f"Displaced in {group['year']}: {group['cause']}. It wants {wants}."
        text += f" {persons(group['camp'])} of it live {camp}." if camp else ""
        text += f" Protection: {group['protection']}." if group["protection"] else ""
        text += f" It reports danger: {group['danger']}" if group["danger"] else ""
        lines.append(text)
    for (place, origin, state), names in quiet.items():
        lines.append(f"In {place}, these groups from {origin} {state}: {', '.join(names)}.")
    return _lines(lines)


def _chronicles(world: World, reader: str) -> str:
    return "\n\n".join(event.text for event in world.record.view(reader, kinds={"chronicle", "objection"}))


# ---------------------------------------------------------------- form


def _parts(texts: dict[str, str], level: str = "##") -> str:
    """Join texts under their headings, and leave out the empty ones."""
    return "\n\n".join(f"{level} {heading}\n\n{text}" for heading, text in texts.items() if text)


def _lines(texts) -> str:
    return "\n".join(f"- {text}" for text in texts)


def _numbered(texts) -> str:
    return "\n".join(f"{count}. {text}" for count, text in enumerate(texts, 1))


def _line(event) -> str:
    return f"#{event.public}: {event.text}" if event.public else event.text


def _number(value: float | None, form: str) -> str:
    return "no value" if value is None else f"{value:{form}}"


def _table(head: list[str], rows: list[list[str]]) -> str:
    return "\n".join("| " + " | ".join(row) + " |" for row in [head, ["---"] * len(head), *rows])
