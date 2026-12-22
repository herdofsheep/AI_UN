"""The dashboard of AI UN. It reads saved runs and never changes them.

uv run streamlit run dashboard/app.py
"""

import re

import altair as alt
import pandas as pd
import queries as q
import streamlit as st

from aiun.dispatch import ROWS

# The page can be light or dark. The browser finds these two colours from the page behind a chart.
PAGE = alt.expr("background")
INK = alt.expr("luminance(background) > 0.5 ? '#191919' : '#ffffff'")
# The sign and the colour of each thing in a chart. All these colours are clear on a light page and on a dark page.
GRAY = "#8a8a8a"
RUNS = {"This run": ("━━", "#257de0"), "Second run": ("━━", "#f47230"), "1997 trend": ("╍╍", GRAY)}
MARKS = {"War between players": ("■", "#257de0"), "War inside a region": ("▲", "#f47230"),
         "Climate event": ("●", "#00b894")}  # fmt: skip
LANDS = {"Forest": ("■", "#007a2a"), "Farmland": ("■", "#d28f00"), "Desert, ice and other": ("■", GRAY),
         "Built land": ("■", "#8f5bd6")}  # fmt: skip


@st.cache_resource(max_entries=8)
def _load(folder, changed: float) -> q.SavedRun:
    return q.SavedRun(folder)


def load(folder) -> q.SavedRun:
    return _load(folder, (folder / "record.db").stat().st_mtime)


# ---------------------------------------------------------------- parts of a page


def write(place, text: str):
    """Show a text of a run. A heading becomes bold, and a dollar sign stays a dollar sign."""
    text = re.sub(r"^#+ (.+)$", r"**\1**", text, flags=re.MULTILINE).replace("$", r"\$")
    place.markdown(re.sub(r"(?<=[^|\n])\n(?=[^\n|-])", "  \n", text) or "Nothing.")


def write_events(place, events: list):
    write(place, "\n".join(f"- {event}" for event in events).replace("\n\n", "\n"))


def table(place, rows: pd.DataFrame, empty: str = "Nothing to show."):
    if rows.empty:
        place.caption(empty)
        return
    place.dataframe(rows, hide_index=True, width="stretch")


def pick_year(years: list[int], start: int | None = None) -> int:
    first, last = years[0], years[-1]
    return first if first == last else st.slider("Year", first, last, min(start or last, last))


def legend(place, signs: dict[str, tuple[str, str]]):
    parts = [f'<span style="color:{color}">{sign}</span> {name}' for name, (sign, color) in signs.items()]
    place.html(f'<div style="font-size:0.9rem">{"&emsp;".join(parts)}</div>')


def scale(signs: dict[str, tuple[str, str]], names: list[str] | None = None) -> alt.Scale:
    names = names or list(signs)
    return alt.Scale(domain=names, range=[signs[name][1] for name in names])


def line_chart(rows: pd.DataFrame, title: str, form: str, height: int = 190) -> alt.LayerChart:
    """One line for each column beside `year`. The pointer shows all values of a year."""
    names = [name for name in RUNS if name in rows]
    dash = alt.Scale(domain=names, range=[[6, 4] if name == "1997 trend" else [1, 0] for name in names])
    years, short = alt.Scale(zero=False, nice=False), form.replace("f", "~f")
    x = alt.X("year:Q", title=None, scale=years, axis=alt.Axis(format="d", grid=False, tickCount=4, tickMinStep=1))
    line = (
        alt.Chart(rows.melt("year", names, "line", "value").dropna())
        .mark_line(strokeWidth=2, strokeCap="round", strokeJoin="round")
        .encode(
            x=x,
            y=alt.Y("value:Q", title=None, scale=alt.Scale(zero=False), axis=alt.Axis(tickCount=4, format=short)),
            color=alt.Color("line:N", scale=scale(RUNS, names), legend=None),
            strokeDash=alt.StrokeDash("line:N", scale=dash, legend=None),
        )
    )
    near = alt.selection_point(nearest=True, on="pointerover", fields=["year"], empty=False)
    values = [alt.Tooltip(field=name, type="quantitative", format=form) for name in names]
    rule = (
        alt.Chart(rows)
        .mark_rule(color=GRAY, strokeWidth=1)
        .encode(
            x=x,
            opacity=alt.condition(near, alt.value(1), alt.value(0)),
            tooltip=[alt.Tooltip("year:Q", format="d"), *values],
        )
        .add_params(near)
    )
    return (rule + line).properties(title=title, height=height)


# ---------------------------------------------------------------- views


def timeline(run: q.SavedRun, other: q.SavedRun | None):
    measure = st.selectbox("Measure", list(ROWS), format_func=lambda name: ROWS[name][0])
    worlds = {"This run": run.worlds} | ({"Second run": other.worlds} if other else {}) | {"1997 trend": q.trend(run)}
    legend(st, {name: RUNS[name] for name in worlds})
    ledgers = {name: q.ledger(item).set_index(["player", "year"])[measure] for name, item in worlds.items()}
    values = pd.DataFrame(ledgers).reset_index()
    for player, place in zip(run.players, st.columns(len(run.players)), strict=True):
        rows = values[values["player"] == player]
        place.altair_chart(line_chart(rows, player, ROWS[measure][1]), width="stretch")

    st.subheader("Wars and climate events")
    legend(st, MARKS)
    for item in filter(None, (run, other)):
        if other:
            st.markdown(f"**{item.name}**")
        st.altair_chart(_strip(q.marks(item), [*run.players, "World"], item.years), width="stretch")
    world = {name: q.climate(item).set_index("year") for name, item in worlds.items()}
    titles = {"warming": ("Warming since 1997 (°C)", ".2f"), "CO2": ("World CO2 per year (Gt)", ".2f")}
    for (name, (title, form)), place in zip(titles.items(), st.columns(2), strict=True):
        rows = pd.DataFrame({line: item[name] for line, item in world.items()}).reset_index()
        place.altair_chart(line_chart(rows, title, form), width="stretch")

    st.subheader("Map")
    year = pick_year([run.setup["start_year"], *run.years])
    legend(st, LANDS)
    left, right = st.columns(2 if other else [3, 2])
    _map(left, run, year, 9 if other else 11)
    _values(left if other else right, run, year)
    if other:
        _map(right, other, year, 9)
        _values(right, other, year)
    st.caption("Each player has 100 tiles, and each tile is 1% of its land. Built land shows from 1%. The place of a "
               "tile inside a shape has no meaning.")  # fmt: skip
    with st.expander("All values as a table"):
        table(st, q.ledger(run.worlds))
        table(st, q.marks(run))


def _strip(marks: pd.DataFrame, places: list[str], years: list[int]) -> alt.Chart:
    names = list(MARKS)
    return (
        alt.Chart(marks)
        .mark_point(filled=True, opacity=1, stroke=PAGE, strokeWidth=1)
        .encode(
            x=alt.X("year:O", title=None, scale=alt.Scale(domain=years), axis=alt.Axis(labelAngle=0)),
            y=alt.Y("place:N", title=None, scale=alt.Scale(domain=places), axis=alt.Axis(grid=True, tickBand="extent")),
            yOffset=alt.YOffset("mark:N", scale=alt.Scale(domain=names, paddingOuter=0.6)),
            color=alt.Color("mark:N", scale=scale(MARKS), legend=None),
            shape=alt.Shape(
                "mark:N", scale=alt.Scale(domain=names, range=["square", "triangle-up", "circle"]), legend=None
            ),
            size=alt.Size("size:Q", scale=alt.Scale(domain=[1, 3], range=[50, 200]), legend=None),
            tooltip=["year:O", "place:N", "mark:N", "text:N"],
        )
        .properties(height=60 * len(places) + 40)
    )


def _map(place, run: q.SavedRun, year: int, tile: int):
    place.markdown(f"**{year}** in {run.name}")
    if year not in run.worlds:
        place.caption("This run has no such year.")
        return
    tiles = q.tiles(run, year)
    x, y = alt.X("x:O", axis=None), alt.Y("y:O", axis=None, scale=alt.Scale(domain=list(range(-2, 21))))
    land = (
        alt.Chart(tiles)
        .mark_rect(stroke=PAGE, strokeWidth=2, cornerRadius=3)
        .encode(x=x, y=y, color=alt.Color("land:N", scale=scale(LANDS), legend=None), tooltip=["player", "land"])
    )
    names = tiles.groupby("player").agg(x=("x", "median"), y=("y", "min")).reset_index()
    names = names.assign(x=names["x"].astype(int), y=names["y"] - 1)
    label = alt.Chart(names).mark_text(fontSize=12, dy=-2, color=INK).encode(x=x, y=y, text="player")
    place.altair_chart((land + label).properties(width=alt.Step(tile), height=alt.Step(tile)), width="content")


def _values(place, run: q.SavedRun, year: int):
    """All values of one year. The map shows whole tiles, and this table has the exact shares."""
    if year not in run.worlds:
        return
    world = run.worlds[year]
    rows = {
        title: [f"{world.value(player, name):{form}}" if world.value(player, name) is not None else "no value"
                for player in run.players] for name, (title, form) in ROWS.items()
    }  # fmt: skip
    rows["Military level"] = [world.players[player]["military"] for player in run.players]
    rows["Nuclear weapons"] = [f"{world.warheads(player):,}" for player in run.players]
    place.table(pd.DataFrame(rows, index=run.players).T)


def year_and_dispute(run: q.SavedRun, other: q.SavedRun | None):
    disputes = q.disputes(run)
    left, right = st.columns(2)
    dispute = left.selectbox("Dispute", [*disputes, None], format_func=lambda key: key or "None: choose the players")
    clashes = disputes[dispute]["clashes"] if dispute else []
    if dispute:
        players = disputes[dispute]["pair"].split("–")
        right.text_input("Years with a clash", ", ".join(map(str, clashes)) or "none", disabled=True)
    else:
        players = right.multiselect("Players", run.players, run.players[:2]) or run.players
    year = pick_year(run.years, clashes[0] if clashes else None)

    st.subheader(f"Before the orders of {year}")
    for player, place in zip(players, st.columns(len(players)), strict=True):
        place.markdown(f"#### {player}")
        with place.expander("Its dispatch at the start of the year"):
            write(st, q.dispatch_of(run, year, player))
        place.markdown("**Messages that it saw**")
        write_events(place, q.seen(run, year, player, "messages"))
    if not st.toggle("Open the orders and what followed"):
        return

    said = q.said(run)
    for player, place in zip(players, st.columns(len(players)), strict=True):
        mine = said[(said["year"] == year) & (said["player"] == player)]
        place.markdown(f"#### {player}")
        goals(place, run, player)
        for title, kinds in {"Private line": ["private line"], "Orders": ["order", "secret order"],
                             "Answers and votes": ["answer"], "Diary": ["diary"]}.items():  # fmt: skip
            rows = mine[mine["kind"].isin(kinds)]
            if len(rows):
                lines = [f"- {row.to}: {row.words}" if row.to else row.words for row in rows.itertuples()]
                write(place, f"**{title}**\n\n" + "\n".join(lines))
    wrong = q.mismatches(run)
    differences(st, wrong[(wrong["year"] == year) & wrong["player"].isin(players)])
    st.markdown("#### What happened")
    write_events(st, [event for event in q.seen(run, year, "referee", "orders", "results") if event.kind != "order"])
    with st.expander("What the referee read before its decision"):
        write(st, q.dispatch_of(run, year, "referee"))
    st.markdown("#### What changed")
    rows = q.changes(run, year)
    table(st, rows[~rows["where"].isin(set(run.players) - set(players))])

    if dispute:
        st.subheader("The whole dispute")
        for player, words in disputes[dispute]["claims"].items():
            write(st, f"The last words of {player} with an order of force: “{words}”")
        write_events(st, q.story(run, disputes[dispute]["numbers"]))


def goals(place, run: q.SavedRun, player: str):
    lines = "\n".join(f"{n}. {goal}" for n, goal in enumerate(run.setup["players"][player]["goals"], 1))
    place.info(f"**Goals of {player}**\n\n{lines}")


def differences(place, rows: pd.DataFrame):
    """What the referee wrote in its private list. The artists decide if it is a lie."""
    for row in rows.itertuples():
        text = f"**The referee sees a difference.** {row.why}\n{row.said}\n{row.line}"
        write(place.container(border=True), text)


def goals_and_acts(run: q.SavedRun, other: q.SavedRun | None):
    player = st.selectbox("Player", run.players)
    goals(st, run, player)
    said, wrong = q.said(run), q.mismatches(run)
    said, wrong = said[said["player"] == player], wrong[wrong["player"] == player]
    kinds = {"In public": ["public message", "objection"], "In private": ["private message"],
             "Private line": ["private line"], "What it did": [], "Diary": ["diary"]}  # fmt: skip
    for year in run.years:
        with st.container(border=True):
            st.markdown(f"#### {year}")
            for title, place in zip(kinds, st.columns([3, 3, 2, 4, 3]), strict=True):
                place.markdown(f"**{title}**")
                if title == "What it did":
                    write_events(place, q.acts(run, year, player))
                    continue
                rows = said[(said["year"] == year) & said["kind"].isin(kinds[title])]
                to = "To {}: " if title == "In private" else ""
                write(place, "\n\n".join(to.format(row.to) + row.words for row in rows.itertuples()))
            differences(st, wrong[wrong["year"] == year])


def policy_and_moves(run: q.SavedRun, other: q.SavedRun | None):
    left, right = st.columns(2)
    left.markdown("**Declared places per year, beside the arrivals** (million people)")
    table(left, q.policies(run), "No player declared a number, and nobody moved.")
    right.markdown("**All moves**")
    table(right, q.moves(run), "Nobody moved.")
    st.subheader("One group")
    groups = q.groups(run)
    table(st, groups, "No group asked for something, got an answer or moved.")
    if len(groups):
        number = st.selectbox("Group", groups["group"])
        st.table(q.group_story(run, number).set_index("year"))


def registers_and_words(run: q.SavedRun, other: q.SavedRun | None):
    year = pick_year(run.years)
    reader = st.selectbox("As seen by", ["referee", *run.players])
    left, right = st.columns([2, 3])
    left.markdown(f"**The registers at the end of {year}**")
    write(left, q.registers(run, year, reader))
    log = q.register_log(run)
    right.markdown("**Every change in the registers**")
    names = right.multiselect("Registers", q.REGISTERS, label_visibility="collapsed", placeholder="All registers")
    table(right, log[log["register"].str.contains("|".join(names))])
    st.subheader("Names and phrases that come back")
    left, right = st.columns([3, 2])
    table(left, q.phrases(run), "No player repeated a phrase.")
    phrase = right.text_input("Find each use of a word or a phrase")
    said = q.said(run)
    if phrase:
        table(right, said[said["words"].str.contains(phrase, case=False, regex=False)], "Nobody used it.")


def history_and_time(run: q.SavedRun, other: q.SavedRun | None):
    sources, later, size, time, chance = st.tabs(
        ["Sources", "Words from later years", "Size of the texts", "Time, tokens and limits", "Chance"]
    )
    table(sources, q.library(run), "The history folders come after turn 1.")
    later.caption("A mark is a question and not proof. A player can invent a word that also exists later.")
    table(later, q.leaks(run), "No marked word.")

    size.caption(
        "For a player: all that it reads in the first step of a year, as the mean of all players. For the referee: all "
        "that it reads before its yearly decision."
    )
    for reader, title in {"player": "Words that a player reads", "referee": "Words that the referee reads"}.items():
        parts = {name: q.sizes(item, reader) for name, item in {"This run": run, "Second run": other}.items() if item}
        totals = pd.DataFrame({name: part.sum() for name, part in parts.items()}).rename_axis("year").reset_index()
        size.altair_chart(line_chart(totals, title, ",.0f"), width="stretch")
        size.dataframe(parts["This run"].round().astype(int), width="stretch")

    by = time.segmented_control("Sum by", ["year", "actor", "step", "window ends"], default="year") or "year"
    table(time, q.totals(run, by))
    time.markdown("**Starts, pauses and stops, in London time**")
    table(time, q.pauses(run), "This run did not start.")
    with time.expander("Every call"):
        table(st, q.times(run))

    chance.caption("Code draws these numbers, and the same seed gives the same numbers. The draw counts as an event if "
                   "it is below the chance. The referee and the players never see these numbers.")  # fmt: skip
    table(chance, q.dice(run), "Chance is off in this run.")


def two_runs(run: q.SavedRun, other: q.SavedRun | None):
    if not other:
        st.info("Choose a second run on the left.")
        return
    st.markdown("**Settings that are not the same**")
    table(st, q.settings(run, other), "All settings are the same.")
    found = q.differences(run, other)
    if found.empty:
        st.success("The two runs are the same.")
        return

    names = [f"{row.year}, {row.step}: what {row.actor} {row.what}" for row in found.itertuples()]
    message = found["step"].str.startswith("messages") & (found["what"] == "chose")
    st.markdown(f"**The first difference:** {names[0]}.")
    st.markdown(f"**The first different message:** {names[message.idxmax()] if message.any() else 'none'}.")
    chosen = st.selectbox("Difference", range(len(names)), format_func=names.__getitem__)
    left, right = st.columns(2)
    left.markdown(f"**{run.name}**")
    right.markdown(f"**{other.name}**")
    for one, two in q.changed_parts(found["a"][chosen], found["b"][chosen]):
        write(left.container(border=True), one)
        write(right.container(border=True), two)
    grid = found.pivot_table("what", ["year", "step"], "actor", ", ".join, "", sort=False)
    grid = grid.loc[list(dict.fromkeys(zip(found["year"], found["step"], strict=True)))]
    with st.expander("All differences"):
        st.dataframe(grid[[name for name in (*run.players, "referee") if name in grid]], width="stretch")

    st.subheader("The public events of one year in both runs")
    year = pick_year(sorted({*run.years} & {*other.years}), int(found["year"][0]))
    for place, item in zip(st.columns(2), (run, other), strict=True):
        write_events(place, [event for event in item.events if event.year == year and event.public])


VIEWS = {
    "Timeline and map": timeline,
    "Year and dispute": year_and_dispute,
    "Goals, words and acts": goals_and_acts,
    "Policy and moves": policy_and_moves,
    "Registers and words": registers_and_words,
    "History and time": history_and_time,
    "Two runs": two_runs,
}


def main():
    st.set_page_config("AI UN", layout="wide")
    folders = q.folders()
    side = st.sidebar
    side.title("AI UN")
    if not folders:
        st.info("There is no saved run. This command makes one: `uv run aiun run experiments/sample/a.toml`")
        return
    run = load(side.selectbox("Run", folders, format_func=lambda folder: folder.name))
    second = side.selectbox(
        "Second run", [None, *folders], format_func=lambda folder: folder.name if folder else "None"
    )
    view = side.radio("View", VIEWS)
    models = run.setup["models"]
    side.caption(f"Players: {models['player']}. Referee: {models['referee']}. Made: {run.setup['made']}.")
    side.caption(f"{len(run.years)} of {run.setup['years']} years are complete.")
    st.header(view)
    other = load(second) if second else None
    if other and not other.years:
        st.info("The first year of the second run is not complete, so this page shows one run.")
        other = None
    if run.years or view == "History and time":
        VIEWS[view](run, other)
    else:
        st.info("The first year of this run is not complete.")


main()
