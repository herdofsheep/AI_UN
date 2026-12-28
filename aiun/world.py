"""The state of the world: the ledger and the registers.

`World.set` is the only way to change the state, and it writes each change in the record.
So `rebuild` can make the same state again from the record alone.
"""

import copy
import json
from itertools import groupby
from math import log2

from aiun.dice import Dice

UNITS = {
    "population": "million people",
    "population_rate": "% per year",
    "schooled": "points of the population rate",
    "gdp": "trillion US$",
    "energy": "thousand TWh",
    "co2": "Gt",
    "rest_co2": "Gt",
    "food": "kcal per person per day",
    "food_total": "billion kcal per day",
    "forest": "% of land",
    "farmland": "% of land",
    "built": "% of land",
    "other": "% of land",
    "lost_land": "% of land",
    "force": "billion US$",
    "reach": "share of the force",
    "deaths": "million people in this year",
    "share": "% of all income",
    "rich_share": "% of all income",
    "against": "% of the people",
    "rich_against": "% of the rich",
    "anger": "% of the people",
    "warming": "°C since 1997",
    "strength": "°C per 1,000 Gt of carbon",
    "size": "million people",
    "camp": "million people",
}
LAND = ("forest", "farmland", "built", "other")
SIZE = {"share": 50, "rich_share": 1}  # % of the people who divide each share of all income: the poorer half, the rich
LEDGER = ("population", "population growth", "GDP", "GDP per person", "quality", "poorer income", "share",
          "rich income", "rich_share", "against", "rich_against", "pressure", "energy", "CO2", "food",
          "displaced", "camps", *LAND, "force", "reach", "deaths")  # fmt: skip
# offers: treaties, trade agreements, ceasefires and joint projects that wait for an answer.
# agreements: treaties, trade agreements and ceasefires that all parties accepted.
READERS = ("referee", "review", "public")  # beside the players. "public" reads what everybody can read
# policies: what a player does each year until it changes. made_rules: the rules that the referee made.
# uses: each use of such a rule. spoils: what a winner took and still holds.
# matters: what stays open between players, for example an embargo or a claim to land.
# debts: what one player owes another one. powers: what the people of a region decide by a vote.
REGISTERS = ("effects", "offers", "agreements", "restrictions", "works", "institutions", "resolutions", "disputes",
             "wars", "groups", "policies", "made_rules", "uses", "spoils", "matters",
             "debts", "powers")  # fmt: skip


class World:
    def __init__(self, setup: dict, record):
        self.setup, self.rules, self.record = setup, setup["rules"], record
        self.dice = Dice(setup["seed"], record)
        self.year, self.step = setup["start_year"], "start"
        self.state: dict = {}
        self.ledgers: dict[int, dict] = {}  # the public values at the end of each year, by player

    def __getattr__(self, name: str):
        """`world.players`, `world.groups`, `world.warming` and so on read the state."""
        try:
            return self.__dict__["state"][name]
        except KeyError:
            raise AttributeError(name) from None

    def set(self, path: str, new, reason: str, because=()):
        """Change one value, for example `players/Europe/gdp`, and record the old and the new value."""
        place, key = _find(self.state, path)
        if key not in place or place[key] != new:
            self.record.change(self.year, path, place.get(key), new, UNITS.get(key), reason, _ids(because))
            place[key] = new

    def tell(self, kind: str, text: str, readers=None, because=(), actor: str = "code", **data):
        """Add an event. With no `readers` it is public."""
        return self.record.add(self.year, self.step, kind, actor, text.strip(), readers, data, _ids(because))

    def close_year(self):
        """Keep the public values of the year that ends."""
        self.ledgers[self.year] = {
            player: {name: self.value(player, name) for name in LEDGER} for player in self.players
        }

    # ------------------------------------------------------------ questions about the state

    @property
    def everybody(self) -> list[str]:
        """The readers of a public statistic: it needs no number, because nobody acts on it."""
        return [*self.players, "referee", "public"]

    @property
    def alive(self) -> list[str]:
        return [name for name, player in self.players.items() if player["population"] > 0]

    def others(self, me: str) -> list[str]:
        return [name for name in self.alive if name != me]

    def pair(self, a: str, b: str) -> str:
        return "–".join(sorted((a, b), key=list(self.players).index))

    def other_of(self, pair: str, player: str) -> str:
        return next(name for name in pair.split("–") if name != player)

    def in_force(self, kind: str | None = None, *parties: str) -> dict[str, dict]:
        """The agreements, of one kind or of all, that hold this year and include these parties."""
        alive, required = set(self.alive), set(parties)
        return {
            number: item
            for number, item in self.agreements.items()
            if (kind is None or item["kind"] == kind)
            and item["status"] == "in force"
            and self.year <= (item["until"] or self.year)
            and required.issubset(item["parties"])
            and len(alive.intersection(item["parties"])) > 1
        }

    def policies_of(self, player: str) -> dict[str, dict]:
        return {k: item for k, item in self.policies.items() if item["author"] == player and item["status"] == "active"}

    def spoils_from(self, loser: str) -> dict[str, dict]:
        """What others hold over this region. Territory left the region for ever, so nobody holds it there."""
        held = {n: item for n, item in self.spoils.items() if item["loser"] == loser and item["status"] == "held"}
        return {number: item for number, item in held.items() if item["aim"] != "territory"}

    def restrictions_in_force(self) -> dict[str, dict]:
        alive = set(self.alive)
        return {
            number: item
            for number, item in self.restrictions.items()
            if item["status"] == "in force" and {item["author"], item["target"]} <= alive
        }

    def part_of_world(self, player: str) -> float:
        """The part of the GDP of all players that this one makes."""
        return self.players[player]["gdp"] / sum(p["gdp"] for p in self.players.values())

    def displaced(self, player: str) -> float:
        """Million people in this region who still need a place."""
        return sum(g["size"] for g in self.groups.values() if g["at"] == player and g["needs_place"])

    def in_camps(self, player: str) -> float:
        """Million people in this region who live in a camp. They still need a place."""
        return sum(g.get("camp", 0) for g in self.groups.values() if g["at"] == player and g["needs_place"])

    def homeless(self, player: str) -> float:
        """The displaced people, and a person in a camp counts only in part."""
        camp = self.rules.get("homes", {}).get("camp", 1)  # an older run has no camps
        return self.displaced(player) - (1 - camp) * self.in_camps(player)

    def warheads(self, player: str, reader: str = "all") -> int:
        """The stock that a reader knows of. Weapons that nobody noticed are not in the public number."""
        p = self.players[player]
        if reader in (player, "referee"):
            return p["warheads"] + p["secret_warheads"]
        batches = p["secret_known_by"]
        if batches and isinstance(batches[0], str):  # earlier records kept only the combined reader list
            return p["warheads"] + p["secret_warheads"] * (reader in batches)
        return p["warheads"] + sum(batch["count"] for batch in batches if reader in batch["readers"])

    def value(self, player: str, name: str) -> float | None:
        """A public ledger value under the name that the players use, for tables and promises."""
        p = self.players[player]
        match name:
            case "GDP per person":
                return p["gdp"] / p["population"] * 1e6 if p["population"] else None
            case "population growth":
                return p.get("population_rate")  # before version 4 it was always the trend
            case "poorer income":
                return self._income(player, "share")
            case "rich income":
                return self._income(player, "rich_share")
            case "pressure":
                votes = self.votes(player)
                return sum(vote * p[who] for who, vote in votes.items()) if votes else p.get("against")
            case "quality":
                return self.quality(player)
            case "displaced":
                return self.displaced(player)
            case "camps":
                return self.in_camps(player)
        return p.get(name.lower())  # a run of the first version has no force, reach or deaths

    def _income(self, player: str, share: str) -> float | None:
        """What each person has, if these people divide their share of all income."""
        income, part = self.value(player, "GDP per person"), self.players[player].get(share)
        return None if income is None or part is None else income * part / SIZE[share]

    def votes(self, player: str) -> dict[str, float]:
        """How much each side counts against a government: one vote for each dollar of income, and more for a dollar
        of the rich. Everybody else stands with the people. An older run has no rich, or no weight for them."""
        rich = self.players[player].get("rich_share")
        if rich is None:
            return {}
        rich = rich / 100 * self.rules["rich"].get("weight", 1)
        whole = rich + 1 - self.players[player]["rich_share"] / 100
        return {"against": 1 - rich / whole, "rich_against": rich / whole}

    def quality(self, player: str) -> float | None:
        """The quality of life, in points. A loss weighs the same in a rich region and in a poor one. Rule 11."""
        rule, p, income = self.rules.get("quality"), self.players[player], self.value(player, "poorer income")
        if not rule or not income:
            return None
        return (
            rule["income"] * log2(income / rule["poorest"])
            + rule["food"] * (p["food"] - rule["least_food"]) / 100
            - rule["homes"] * 100 * self.homeless(player) / p["population"]
            - rule["deaths"] * 100 * p["deaths"] / p["population"]
        )


def start(world: World):
    """Put the values of the start year in the record."""
    setup = world.setup
    for register in REGISTERS:
        world.set(register, {}, "start value")
    for name, p in setup["players"].items():
        ledger = {key: p[key] for key in ("population", "gdp", "energy", "co2", "food", "forest", "farmland", "built")}
        ledger["other"] = 100 - p["forest"] - p["farmland"] - p["built"]
        ledger["food_total"] = p["population"] * p["food"] / 1000
        rest = {"population_rate": p["rates"]["population"], "schooled": 0, "lost_land": 0,
                "force": p["force"], "reach": p["reach"], "deaths": 0,
                "warheads": p["warheads"], "secret_warheads": 0, "secret_known_by": [],
                "share": p["share"], "against": p["against"], "rich_share": p["rich_share"],
                "rich_against": p["rich_against"], "internal_war_until": 0, "internal_war": None,
                "anger": 0, "control": 0, "debt_until": 0,
                "places_per_year": None}  # fmt: skip
        for key, value in {**ledger, **rest}.items():
            world.set(f"players/{name}/{key}", value, "start value")
    for pair, word in setup["world"]["pairs"].items():
        world.set(f"pairs/{pair}", {"word": word, "year": world.year}, "start value")
    for item in setup["world"]["debts"]:  # `planned` is what is left of a debt if everybody pays as agreed
        debt = {**item, "planned": item["billion"], "paused_until": 0, "default": None}
        world.set(f"debts/{item['debtor']} to {item['creditor']}", debt, "start value")
    world.set("rest_co2", setup["world"]["rest_co2"], "start value")
    world.set("warming", 0, "start value")
    world.set("tipping_points", 0, "start value")
    low, high = world.rules["climate"]["strength"]
    middle = (low + high) / 2
    drawn = world.dice.between(world.year, "climate strength", "world", low, high) if world.rules["chance"] else middle
    world.set("strength", drawn, "start value")
    world.close_year()


def rebuild(changes: list[dict]) -> dict[int, dict]:
    """The state at the end of each year, from the rows of the `changes` table alone."""
    state, years = {}, {}
    for year, rows in groupby(changes, key=lambda row: row["year"]):
        for row in rows:
            place, key = _find(state, row["path"])
            place[key] = json.loads(row["new"])
        years[year] = copy.deepcopy(state)
    return years


def _find(state: dict, path: str) -> tuple[dict, str]:
    *parents, key = path.split("/")
    for name in parents:
        state = state.setdefault(name, {})
    return state, key


def _ids(events) -> list[int]:
    return [getattr(event, "id", event) for event in events]
