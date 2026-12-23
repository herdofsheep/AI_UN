"""What each reader gets to read.

Every text comes from `record.view(reader)` or from the part of the state that this reader
can know. The files in `prompts/` hold the fixed texts. Each part of a prompt has its own
heading, so that the dashboard can measure it.
"""

import json
import re
from pathlib import Path

from aiun.rules.actions import needs_ruling
from aiun.rules.agreements import in_words
from aiun.rules.climate import next_tipping_point
from aiun.rules.turn import Turn, join, persons, quote
from aiun.world import World

ROWS = {  # a value of the ledger: its title and its form in a table
    "population": ("Population (million)", ",.1f"),
    "GDP": ("GDP (trillion constant US$)", ",.2f"),
    "GDP per person": ("GDP per person (constant US$)", ",.0f"),
    "energy": ("Energy supply (thousand TWh)", ",.2f"),
    "CO2": ("CO2 (Gt)", ",.2f"),
    "food": ("Food (kcal per person per day)", ",.0f"),
    "displaced": ("Displaced people who need a place (million)", ",.1f"),
    "forest": ("Forest (% of land)", ".1f"),
    "farmland": ("Farmland (% of land)", ".1f"),
    "built": ("Built land (% of land)", ".1f"),
    "other": ("Desert, ice and other (% of land)", ".1f"),
}
ONCE = {"refugees": "Refugees who left its countries (million)", "migrants": "Migrants who live there, 1995 (million)"}
# These have their own place in a dispatch, so the list of events leaves them out.
ELSEWHERE = {"order", "diary", "reading", "history folder", "chronicle", "objection"}


class Prompts:
    def __init__(self, folder: Path):
        self.texts = {path.stem: path.read_text().strip() for path in folder.glob("*.md")}

    def fill(self, name: str, **values) -> str:
        """Put values in the places with the form {{name}}. A place with no value is an error."""
        text = re.sub(r"\{\{(\w+)\}\}", lambda place: str(values[place[1]]), self.texts[name])
        return re.sub(r"\n{3,}", "\n\n", text)


# ---------------------------------------------------------------- for a player


def dispatch(world: World, me: str, library: str) -> str:
    """What a player reads at the start of a year. The texts that only grow come first."""
    last, memory = world.year - 1, world.setup["turn"]["memory_years"]
    return f"# Dispatch for {me} at the end of {last}\n\n" + _parts(
        {
            "Chronicles": _chronicles(world, me),
            "Your diary": "\n\n".join(f"{e.year}. {e.text}" for e in world.record.view(me, kinds={"diary"})),
            f"The last {memory} years": events(world, me, world.year - memory, last),
            "Registers": registers(world, me),
            f"The numbers at the end of {last}": ledger(world, me),
            "Displaced people": groups(world),
            "Your offers that wait for the others": _lines(_offers(world, me, mine=True)),
            "Waiting for your answer": _lines([*_offers(world, me, mine=False), *_votes(world)]),
            "From your library": library,
        }
    )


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


def ledger(world: World, reader: str) -> str:
    """The numbers of all players at the end of the last year, and the last years of the reader's own region."""
    now, names = max(world.ledgers), list(world.players)
    rows = [[title, *(_number(world.ledgers[now][p][key], form) for p in names)] for key, (title, form) in ROWS.items()]
    rows.append(["Military level", *(world.players[p]["military"] for p in names)])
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
            for key, (title, form) in ROWS.items()
        ]
        text += "\n\n" + _table([reader, *map(str, years)], rows)
    return text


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
    return _parts(
        {
            "Treaties, trade agreements and ceasefires": _lines(in_force),
            "Agreements that ended": ", ".join(ended),
            "Restrictions": _lines(restrictions),
            "Works": _entries(world.works, reader),
            "Institutions": _entries(world.institutions, reader),
            "Resolutions that passed": _lines(passed),
            "Conflicts": _conflicts(world),
        },
        "###",
    )


def _entries(register: dict, reader: str) -> str:
    """The works or the institutions that this reader knows of. A secret one has no public number."""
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
    lines += [
        f"War of {join(pair.split('–'))}, since {war['since']}" + (f", ended in {war['until']}" if war["until"] else "")
        for pair, war in world.wars.items()
    ]
    for item in world.disputes.values():
        text = f"Dispute of {join(item['pair'].split('–'))} over #{item['matter']}. Last force: {item['last_force']}."
        text += f" Clashes: {join(map(str, item['clashes']))}." if item["clashes"] else ""
        lines.append(text + "".join(quote(words, f"{player}: ") for player, words in item["claims"].items()))
    return _lines(lines)


def groups(world: World) -> str:
    """Displaced people. The groups with no news share a line, so that the list stays short in a long run."""
    since, lines, quiet = world.year - world.setup["turn"]["memory_years"], [], {}
    for number, group in world.groups.items():
        size, place, origin, wants = persons(group["size"]), group["at"], group["origin"], group["wants"]
        if not group["size"] or (place == origin and not group["needs_place"]):
            continue
        state = ""
        if place == origin and wants == "a place" and group["year"] < since:
            state = "still wait for a place"
        elif place != origin and wants != "to return" and not group["needs_place"]:
            state = "have temporary protection" if group["protection"] == "temporary" else "have a place"
        if state and not group["danger"]:
            quiet.setdefault((place, origin, state), []).append(f"#{number} ({size})")
            continue
        text = f"Group #{number}: {size} from {origin}, now in {place}. "
        text += f"Displaced in {group['year']}: {group['cause']}. It wants {wants}."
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


def _line(event) -> str:
    return f"#{event.public}: {event.text}" if event.public else event.text


def _number(value: float | None, form: str) -> str:
    return "no value" if value is None else f"{value:{form}}"


def _table(head: list[str], rows: list[list[str]]) -> str:
    return "\n".join("| " + " | ".join(row) + " |" for row in [head, ["---"] * len(head), *rows])
