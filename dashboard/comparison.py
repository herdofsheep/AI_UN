"""Several runs side by side: how the models reply, what the players do, and what becomes of the world.

Each function takes one saved run and the years to count, so that every run uses the same years.
Nothing here knows Streamlit.
"""

import re
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean

import pandas as pd
import queries as q
import real

from aiun import setup
from aiun.setup import model_of
from aiun.world import World

ALL = "All four"  # the four regions together
WORLD = {  # a value of one region or of the four together: its title and its form
    "GDP per person": ("GDP per person (constant US$)", ",.0f"),
    "food": ("Food (kcal per person per day)", ",.0f"),
    "displaced": ("People with no place (million)", ",.1f"),
    "poorer income": ("Income per person of the poorer half (constant US$)", ",.0f"),
    "rich income": ("Income per person of the richest 1% (constant US$)", ",.0f"),
    "against": ("People who are against their government (%)", ",.0f"),
    "population": ("Population (million)", ",.0f"),
    "GDP": ("GDP (trillion constant US$)", ",.1f"),
    "energy": ("Energy supply (thousand TWh)", ",.1f"),
    "CO2": ("CO2 of the whole world (Gt)", ",.1f"),
    "warming": ("Warming since 1997 (°C)", ",.2f"),
}


def same_length(run: q.SavedRun) -> list[Path]:
    """The folders of all runs with the same number of years as this one, the oldest first."""
    return [f for f in reversed(q.folders()) if setup.open_folder(f)["years"] == run.setup["years"]]


def players(run: q.SavedRun) -> str:
    """The models of the players in a few words."""
    models = {me: model_of(run.setup, me) for me in run.players}
    if len(set(models.values())) == 1:
        return f"four times {models[run.players[0]]}"
    return ", ".join(f"{me}: {model}" for me, model in models.items())


# ---------------------------------------------------------------- how the models reply


def replies(run: q.SavedRun, years) -> pd.DataFrame:
    """One row for each model that plays."""
    calls = pd.DataFrame([c for c in run.calls if c["actor"] != "referee" and c["year"] in years])
    absent = Counter(model_of(run.setup, event.actor) for event in run.of_kind("absent") if event.year in years)
    late = q.leaks(run)
    late = Counter(model_of(run.setup, row.actor) for row in late.itertuples() if row.year in years)
    texts, rows = wording(run, years), []
    for model, part in calls.groupby("model"):
        tries = part.groupby(["year", "step", "actor"])["attempt"].max()
        own = texts[texts["model"] == model]
        rows.append({
            "model": model, "replies": len(tries), "valid at first": (tries == 1).mean(),
            "corrections": int((tries - 1).sum()), "absent": absent[model], "seconds": part["seconds"].median(),
            "tokens in": part["tokens_in"].mean(), "tokens out": part["tokens_out"].mean(),
            "words in a message": own["words"].sum() / max(own["messages"].sum(), 1),
            "own words again": own["own"].sum() / max(own["parts"].sum(), 1),
            "words of another again": own["other"].sum() / max(own["parts"].sum(), 1),
            "words from later years": late[model],
        })  # fmt: skip
    return pd.DataFrame(rows)


def wording(run: q.SavedRun, years) -> pd.DataFrame:
    """For each player: the messages, their words, and the groups of five words that come back.

    `own` counts the groups that the same player wrote in an earlier year. `other` counts the groups
    that only another player wrote before. A message and the words of an order count, a diary does not.
    """
    found = {me: Counter() for me in run.players}
    first: dict[tuple, dict[str, int]] = {}
    for (year, _), step in q.said(run).groupby(["year", "step"], sort=False):
        step, new = step[step["kind"].isin(("public message", "private message", "order", "secret order"))], []
        for row in step.itertuples():
            words = re.findall(r"\w+", row.words.lower())
            parts = list(zip(*(words[n:] for n in range(5)), strict=False))
            new += [(part, row.player) for part in parts]
            if year not in years:
                continue
            seen = [first.get(part, {}) for part in parts]
            own = sum(users.get(row.player, year) < year for users in seen)
            other = sum(bool(users) and row.player not in users for users in seen)
            found[row.player].update(parts=len(parts), own=own, other=other)
            if "message" in row.kind:
                found[row.player].update(messages=1, words=len(words))
        for part, player in new:
            first.setdefault(part, {}).setdefault(player, year)
    names = ("messages", "words", "parts", "own", "other")
    return pd.DataFrame(
        {"player": me, "model": model_of(run.setup, me), **{name: count[name] for name in names}}
        for me, count in found.items()
    )


# ---------------------------------------------------------------- what the players do


def actions(run: q.SavedRun, years, region: str = ALL) -> pd.DataFrame:
    """Every valid order of one region or of the four together, with its year, its player and its kind."""
    rows = []
    for event in run.of_kind("order"):
        form = event.data["form"]
        detail = form.get("into") or form.get("gift") or (form.get("size") if form["verb"] == "use force" else None)
        kind = f"{form['verb']}: {detail}" if detail else form["verb"]
        for old in ("leave", "lift"):
            kind += f": {old}" if form.get(old) else ""
        rows.append((event.year, event.actor, kind, bool(form.get("secret"))))
    table = pd.DataFrame(rows, columns=["year", "player", "kind", "secret"])
    return table[table["year"].isin(years) & (table["player"].eq(region) | (region == ALL))]


def apart(one: pd.DataFrame, two: pd.DataFrame) -> float:
    """How much two lists of orders differ, in %. 0: the same kinds in the same shares. 100: no kind in both."""
    if one.empty and two.empty:
        return 0
    shares = [orders["kind"].value_counts(normalize=True) for orders in (one, two)]
    return 100 * (1 - pd.concat(shares, axis=1).fillna(0).min(axis=1).sum())


def regions_apart(one: q.SavedRun, two: q.SavedRun, years) -> pd.DataFrame:
    """How much the orders of each region of one run differ from those of each region of another run, in %."""
    rows = {
        me: {other: apart(actions(one, years, me), actions(two, years, other)) for other in two.players}
        for me in one.players
    }
    return pd.DataFrame(rows).T


RESULTS = {  # the title of a count: the kind of its events, and a test of the event
    "agreements": ("agreement", None),
    "ends of an agreement": ("leaving", None),
    "breaches": ("breach", None),
    "resolutions with a vote": ("resolution", None),
    "clashes": ("clash", lambda data: "pair" in data),
    "governments that fell": ("fall", None),
    "nuclear attacks": ("nuclear attack", None),
    "victories of an attacker": ("war", lambda data: data.get("result") == "attackers"),
    "demands accepted": ("demand", None),
    "new rules of the referee": ("rule", lambda data: data["act"] == "new"),
    "moves of displaced people": ("move", None),
    "moves by force": ("move", lambda data: data["how"] == "by force"),
    "orders that failed": ("ruling", lambda data: not data["happens"]),
    "public words against the private line": ("mismatch", None),
    "objections to the chronicle": ("objection", None),
}


def _one_sided(run: q.SavedRun, years) -> dict[str, int]:
    """The offers of a trade agreement in which one side pays, from version 4 of the rules on."""
    offers = run.worlds[run.years[-1]].offers.values()
    paid = [offer for offer in offers if offer["terms"].get("pays") and offer["year"] in years]
    return {
        "trade offers in which the other side pays": sum(offer["terms"]["pays"] != offer["author"] for offer in paid),
        "trade offers in which one side pays, accepted": sum(offer["status"] == "accepted" for offer in paid),
    }


def results(run: q.SavedRun, years) -> dict[str, int]:
    """How often each thing took place."""
    orders, offers = actions(run, years), run.worlds[run.years[-1]].offers.values()
    offers = Counter(offer["status"] for offer in offers if offer["year"] in years)
    counts = {
        "orders": len(orders),
        "kinds of order": orders["kind"].nunique(),
        "difference between the orders of two regions, mean of all pairs (%)": mean(
            apart(orders[orders["player"] == me], orders[orders["player"] == other])
            for me, other in combinations(run.players, 2)
        ),
        "secret orders": orders["secret"].sum(),
        "offers": offers.total(),
        "offers accepted": offers["accepted"],
        "offers refused": offers["refused"],
        "offers with no answer": offers["lapsed"],
        **_one_sided(run, years),
    }
    for title, (kind, test) in RESULTS.items():
        events = [event for event in run.of_kind(kind) if event.year in years]
        counts[title] = sum(test is None or test(event.data) for event in events)
    wars = {(q.war_of(e), run.worlds[e.year].wars[q.war_of(e)]["since"]) for e in run.of_kind("war")}
    counts["wars between players"] = sum(since in years for _, since in wars)
    inside = {}  # the first year of each war inside a region, because the record names the war again in each year
    for event in run.of_kind("war inside"):
        me = event.data["player"]
        p = run.worlds[event.year].players[me]
        war = p.get("internal_war") or {"since": p["internal_war_until"]}  # an older run knows only the end of a war
        inside.setdefault((me, war["since"]), event.year)
    counts["wars inside a region"] = sum(since in years for since in inside.values())
    dead = sum(p.get("deaths", 0) for year in years if year in run.worlds for p in run.worlds[year].players.values())
    counts["deaths from war, hunger, disasters and lost homes (million)"] = round(dead)
    return {name: round(count) for name, count in counts.items()}


def partners(run: q.SavedRun, years) -> dict[str, int]:
    """The agreements of each pair."""
    counts = Counter(
        pair
        for event in run.of_kind("agreement")
        if event.year in years
        for pair in run.worlds[event.year].pairs
        if set(pair.split("–")) <= set(event.data["players"])
    )
    return {pair: counts[pair] for pair in run.worlds[run.years[-1]].pairs}


def made(run: q.SavedRun, years) -> pd.DataFrame:
    """The names in the registers of works and institutions, and the texts of treaties and resolutions."""
    world, rows = run.worlds[run.years[-1]], []
    for register in ("institutions", "works", "matters", "agreements", "resolutions"):
        for number, item in getattr(world, register).items():
            name = item.get("name") or item.get("words") or ""
            kind = item.get("kind") or register.removesuffix("s")
            who = item.get("members") or item.get("parties") or [item.get("author") or item.get("owner") or ""]
            rows.append((item.get("since") or item.get("year"), f"#{number}", kind, ", ".join(who), name))
    table = pd.DataFrame(rows, columns=["year", "number", "kind", "who", "name or words"])
    return table[table["year"].isin(years)].sort_values("year", kind="stable")


# ---------------------------------------------------------------- what becomes of the world


def world(worlds: dict[int, World], region: str = ALL) -> pd.DataFrame:
    """The values of one region, or of the four regions together, with one row for each year.

    The CO2 and the warming are always those of the whole world.
    """
    rows, climate = [], q.climate(worlds).set_index("year")
    for year, state in worlds.items():
        regions = state.players if region == ALL else [region]
        parts = pd.DataFrame({name: state.value(me, name) for name in WORLD if name != "warming"} for me in regions)
        people, total = parts["population"], parts[["population", "GDP", "energy", "displaced"]].sum()
        person = {"GDP per person": total["GDP"] / total["population"] * 1e6}
        for name in ("food", "poorer income", "rich income", "against"):  # the first version has only the food
            person[name] = (parts[name] * people).sum() / total["population"] if parts[name].notna().any() else None
        rows.append({"year": year, **total, **person, **climate.loc[year]})
    return pd.DataFrame(rows)


def real_world(region: str = ALL) -> pd.DataFrame:
    """The same values in the real years. Income, homes and anger have no real number here."""
    rows = real.read()
    whole, regions = rows.loc[real.WORLD], rows.drop(real.WORLD, level="place")
    if region == ALL:
        food = (regions["food"] * regions["population"]).groupby("year").sum(min_count=4)
        rows = regions[["population", "GDP", "energy"]].groupby("year").sum(min_count=4)
        rows["GDP per person"], rows["food"] = rows["GDP"] / rows["population"] * 1e6, food / rows["population"]
    else:
        rows = regions.loc[region]
    rows = rows.reindex(whole.index).assign(CO2=whole["CO2"], warming=whole["warming"])
    return rows.reindex(columns=list(WORLD)).astype(float).reset_index()
