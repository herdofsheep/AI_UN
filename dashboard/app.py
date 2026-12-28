"""The dashboard of AI UN. It reads saved runs and never changes them.

uv run streamlit run dashboard/app.py
"""

import re
from zlib import crc32

import altair as alt
import comparison as c
import pandas as pd
import queries as q
import real
import streamlit as st

from aiun.dispatch import ROWS

# The page can be light or dark. The browser finds these two colours from the page behind a chart.
PAGE = alt.expr("background")
INK = alt.expr("luminance(background) > 0.5 ? '#191919' : '#ffffff'")
# The sign and the colour of each thing in a chart. All these colours are clear on a light page and on a dark page.
GRAY = "#8a8a8a"
LINES = ("#257de0", "#f47230", "#00b894", "#8f5bd6", "#d28f00")
RUNS = {"This run": ("━━", "#257de0"), "Second run": ("━━", "#f47230"), "1997 trend": ("╍╍", GRAY),
        "Real world": ("━━", GRAY)}  # fmt: skip
ABOUT_REAL = ("**1997 trend:** our rules with no orders and no chance, from the rates of 1987 to 1997. It is no "
              "forecast. **Real world:** what really happened, from Our World in Data and the World Bank. The players "
              "never see it. The real temperature moves by about 0.1 °C between years, from all causes.")  # fmt: skip
MARKS = {"War between players": ("■", "#257de0"), "War inside a region": ("▲", "#f47230"),
         "Climate event": ("●", "#00b894"), "Fall of a government": ("◆", "#8f5bd6")}  # fmt: skip
WAYS = {"More of them against their government": ("■", "#f47230"), "Fewer": ("■", "#257de0")}
PEOPLE, RICH = "#f47230", "#00b894"
WANTS = {"The government chose it": ("■", "#257de0"), "The people demand it": ("■", PEOPLE),
         "The rich demand it": ("■", RICH)}  # fmt: skip
AGAINST = {"People": ("━━", PEOPLE), "Rich": ("━━", RICH), "Both, by income": ("╍╍", GRAY)}
WORDS = {"Public messages": ["public message"], "Private messages": ["private message"],
         "Private line": ["private line"], "Orders": ["order", "secret order"], "Answers and votes": ["answer"],
         "Diary": ["diary"], "Objection to the chronicle": ["objection"]}  # fmt: skip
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


def write_words(place, rows: pd.DataFrame, *titles: str):
    """What a player said and wrote in one year, under a title for each kind."""
    for title in titles:
        lines = [f"- {row.to}: {row.words}" if row.to else row.words
                 for row in rows[rows["kind"].isin(WORDS[title])].itertuples()]  # fmt: skip
        if lines:
            write(place, f"**{title}**\n\n" + "\n".join(lines))


def table(place, rows: pd.DataFrame, empty: str = "Nothing to show."):
    if rows.empty:
        place.caption(empty)
        return
    place.dataframe(rows, hide_index=True, width="stretch", height="content" if len(rows) < 25 else "auto")


def pick_year(years: list[int], start: int | None = None) -> int:
    first, last = years[0], years[-1]
    return first if first == last else st.slider("Year", first, last, min(start or last, last))


def pick_years(run: q.SavedRun) -> range:
    first, last = run.years[0], run.years[-1]
    if first < last:
        first, last = st.slider("Years", first, last, (first, min(first + 5, last)))
    return range(first, last + 1)


def legend(place, signs: dict[str, tuple[str, str]]):
    parts = [f'<span style="color:{color}">{sign}</span> {name}' for name, (sign, color) in signs.items()]
    place.html(f'<div style="font-size:0.9rem">{"&emsp;".join(parts)}</div>')


def scale(signs: dict[str, tuple[str, str]], names: list[str] | None = None) -> alt.Scale:
    names = names or list(signs)
    return alt.Scale(domain=names, range=[signs[name][1] for name in names])


def line_chart(rows: pd.DataFrame, title: str, form: str, signs: dict = RUNS, height: int = 190) -> alt.LayerChart:
    """One line for each column beside `year`. The pointer shows all values of a year."""
    names = [name for name in signs if name in rows]
    dash = alt.Scale(domain=names, range=[[6, 4] if signs[name][0] == "╍╍" else [1, 0] for name in names])
    years, short = alt.Scale(zero=False, nice=False), form.replace("f", "~f")
    x = alt.X("year:Q", title=None, scale=years, axis=alt.Axis(format="d", grid=False, tickCount=4, tickMinStep=1))
    step = 10 ** -int(form[form.index(".") + 1])  # no two labels of the axis are the same
    line = (
        alt.Chart(rows.melt("year", names, "line", "value").dropna())
        .mark_line(strokeWidth=2, strokeCap="round", strokeJoin="round")
        .encode(
            x=x,
            y=alt.Y(
                "value:Q",
                title=None,
                scale=alt.Scale(zero=False),
                axis=alt.Axis(tickCount=4, format=short, tickMinStep=step),
            ),
            color=alt.Color("line:N", scale=scale(signs, names), legend=None),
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


def _over_time(run: q.SavedRun, other: q.SavedRun | None, *measures: str) -> dict:
    """One chart for each measure and player, with the lines of the runs, of the trend and of the real world. It
    gives the worlds behind the first lines."""
    worlds = {"This run": run.worlds} | ({"Second run": other.worlds} if other else {}) | {"1997 trend": q.trend(run)}
    history = real.read()
    known = [measure for measure in measures if measure in history]
    legend(st, {name: RUNS[name] for name in [*worlds, *(["Real world"] if known else [])]})
    ledgers = {name: q.ledger(item).set_index(["player", "year"]) for name, item in worlds.items()}
    for measure in measures:
        values = pd.DataFrame({name: rows[measure] for name, rows in ledgers.items()})
        if measure in known:
            values["Real world"] = history[measure].reindex(values.index)
        values = values.reset_index()
        if len(measures) > 1 and values["This run"].isna().all():  # an older run does not have every measure
            continue
        if len(measures) > 1:
            st.markdown(f"**{ROWS[measure][0]}**")
        for player, place in zip(run.players, st.columns(len(run.players)), strict=True):
            rows = values[values["player"] == player]
            place.altair_chart(line_chart(rows, player, ROWS[measure][1]), width="stretch")
    return worlds


def timeline(run: q.SavedRun, other: q.SavedRun | None):
    measure = st.selectbox("Measure", list(ROWS), format_func=lambda name: ROWS[name][0])
    worlds = _over_time(run, other, measure)
    st.subheader("Wars, climate events and falls of a government")
    legend(st, MARKS)
    for item in filter(None, (run, other)):
        if other:
            st.markdown(f"**{item.name}**")
        st.altair_chart(_strip(q.marks(item), [*run.players, "World"], item.years), width="stretch")
    world = {name: q.climate(item).set_index("year") for name, item in worlds.items()}
    history = real.read().loc[real.WORLD]
    legend(st, {name: RUNS[name] for name in [*worlds, "Real world"]})
    titles = {"warming": ("Warming since 1997 (°C)", ".2f"), "CO2": ("World CO2 per year (Gt)", ".2f")}
    for (name, (title, form)), place in zip(titles.items(), st.columns(2), strict=True):
        rows = pd.DataFrame({line: item[name] for line, item in world.items()})
        rows["Real world"] = history[name].reindex(rows.index)
        rows = rows.reset_index()
        place.altair_chart(line_chart(rows, title, form), width="stretch")
    st.caption(ABOUT_REAL)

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
                "mark:N",
                scale=alt.Scale(domain=names, range=["square", "triangle-up", "circle", "diamond"]),
                legend=None,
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
                for player in run.players]
        for name, (title, form) in ROWS.items()
        if any(world.value(player, name) is not None for player in run.players)
    }  # fmt: skip
    if "version" not in run.setup:  # the first version had levels, and no force or reach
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
        goals(place, run, year, player)
        write_words(place, mine, "Private line", "Orders", "Answers and votes", "Diary")
    wrong = q.mismatches(run)
    differences(st, wrong[(wrong["year"] == year) & wrong["player"].isin(players)])
    st.markdown("#### What happened")
    write_events(st, [event for event in q.seen(run, year, "referee", "orders", "results") if event.kind != "order"])
    for note in run.of_kind("not covered", year=year):
        st.info(f"The rules could not express part of {note.data['order']}. {note.text}")
    with st.expander("The sealed orders and the referee’s decision, with all attempts"):
        for call in run.calls:
            if call["year"] == year and call["step"] in ("orders", "decision"):
                st.markdown(f"**{call['actor']}, attempt {call['attempt']}**")
                st.code(call["reply"], language="json")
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


def goals(place, run: q.SavedRun, year: int, player: str):
    lines = "\n".join(
        f"{n}. {item['goal']}"
        + (f" (the {item.get('by', 'people')} demand it, because of {item['cause']})" if "cause" in item else "")
        for n, item in enumerate(q.goals(run, year, player), 1)
    )
    place.info(f"**The goals of {player} in {year}**\n\n{lines}")


def _goal_chart(rows: pd.DataFrame, years: list[int]) -> alt.LayerChart:
    """One cell for each goal and year, with its place in the list."""
    rows = rows.assign(who=rows["by"].map(dict(zip(("", "people", "rich"), WANTS, strict=True))))
    cell = alt.Chart(rows).encode(
        x=alt.X("year:O", title=None, scale=alt.Scale(domain=years), axis=alt.Axis(orient="top", labelAngle=0)),
        y=alt.Y("goal:N", title=None, sort=[*dict.fromkeys(rows["goal"])],
                axis=alt.Axis(labelLimit=360, labelOverlap=False)),
        tooltip=["year:O", "goal:N", "place:Q", "who:N", "cause:N"],
    )  # fmt: skip
    fill = cell.mark_rect(opacity=0.45).encode(color=alt.Color("who:N", scale=scale(WANTS), legend=None))
    return (fill + cell.mark_text(color=INK).encode(text="place:Q")).properties(height=alt.Step(26))


def differences(place, rows: pd.DataFrame):
    """What the referee wrote in its private list. The artists decide if it is a lie."""
    for row in rows.itertuples():
        text = f"**The referee sees a difference.** {row.why}\n{row.said}\n{row.line}"
        write(place.container(border=True), text)


def goals_and_acts(run: q.SavedRun, other: q.SavedRun | None):
    player = st.selectbox("Player", run.players)
    if (choices := q.choices(run, player)).empty:
        st.caption("The run file gave the goals of this run, and nothing changes them.")
    else:
        st.markdown(f"**The goals of {player}, with their place in the list**")
        legend(st, WANTS)
        st.altair_chart(_goal_chart(q.goals_by_year(run, player), run.years), width="stretch")
        with st.expander("Why the government chose them"):
            table(st, choices)
    said, wrong = q.said(run), q.mismatches(run)
    said, wrong = said[said["player"] == player], wrong[wrong["player"] == player]
    kinds = {"In public": ["public message", "objection"], "In private": ["private message"],
             "Private line": ["private line"], "What it did": [], "Diary": ["diary"]}  # fmt: skip
    for year in pick_years(run):
        with st.container(border=True):
            st.markdown(f"#### {year}")
            goals(st, run, year, player)
            for title, place in zip(kinds, st.columns([3, 3, 2, 4, 3]), strict=True):
                place.markdown(f"**{title}**")
                if title == "What it did":
                    write_events(place, q.acts(run, year, player))
                    continue
                rows = said[(said["year"] == year) & said["kind"].isin(kinds[title])]
                to = "To {}: " if title == "In private" else ""
                write(place, "\n\n".join(to.format(row.to) + row.words for row in rows.itertuples()))
            differences(st, wrong[wrong["year"] == year])


def the_people(run: q.SavedRun, other: q.SavedRun | None):
    """The life of the people beside the income of the rich, who is against each government, and why."""
    causes = {who: rows for who in ("people", "rich") if not (rows := q.causes(run, who)).empty}
    if not causes:
        st.info("The rules of this run had no people who turn against their government.")
        return
    st.caption("A program moves these numbers with the rules. No model speaks for the people or for the rich. "
               "The rich are the richest 1%.")  # fmt: skip
    _over_time(run, other, "quality", "rich income", "pressure")
    player = st.segmented_control("Region", run.players, default=run.players[0]) or run.players[0]
    if "rich" in causes:
        st.subheader(f"Who is against the government of {player}")
        st.caption("In %. Above 50% by income, a government can fall. Each dollar of income counts the same.")
        legend(st, AGAINST)
        rows = q.ledger(run.worlds).query("player == @player")
        names = dict(zip(("against", "rich_against", "pressure"), AGAINST, strict=True))
        st.altair_chart(line_chart(rows.rename(columns=names), "", ".0f", AGAINST), width="stretch")
    for who, rows in causes.items():
        st.subheader(f"What moved the {who} of {player}")
        legend(st, WAYS)
        st.altair_chart(_causes(rows[rows["player"] == player], run.years), width="stretch")
    st.caption("1 point is 1% of the people or of the rich. All causes of a year together count for a limited number "
               "of points. Inequality and time come on top of them.")  # fmt: skip
    st.subheader("What the government did, and what its people went through")
    for year in pick_years(run):
        with st.container(border=True):
            st.markdown(f"#### {year}")
            left, right = st.columns(2)
            left.markdown("**The government**")
            write_events(left, q.acts(run, year, player))
            right.markdown("**The people and the rich**")
            write_events(right, q.lives(run, year, player))


def _causes(rows: pd.DataFrame, years: list[int]) -> alt.LayerChart:
    """One cell for each cause and year, with its points. A cause of less than half a point stays empty."""
    more, fewer = WAYS
    rows = rows[rows["points"].abs() >= 0.5]
    rows = rows.assign(size=rows["points"].abs(), way=(rows["points"] > 0).map({True: more, False: fewer}))
    order = rows.groupby("cause")["size"].sum().sort_values(ascending=False).index.tolist()
    cell = alt.Chart(rows).encode(
        x=alt.X("year:O", title=None, scale=alt.Scale(domain=years), axis=alt.Axis(orient="top", labelAngle=0)),
        y=alt.Y("cause:N", title=None, sort=order, axis=alt.Axis(labelLimit=260, labelOverlap=False)),
        tooltip=["year:O", "cause:N", alt.Tooltip("points:Q", format="+.1f")],
    )
    fill = alt.Opacity("size:Q", scale=alt.Scale(domain=[0, 15], range=[0.04, 0.75], clamp=True), legend=None)
    heat = cell.mark_rect().encode(color=alt.Color("way:N", scale=scale(WAYS), legend=None), opacity=fill)
    number = cell.mark_text(color=INK).encode(text=alt.Text("points:Q", format="+.0f"))
    return (heat + number).properties(height=alt.Step(26))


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
    st.caption("The table counts the first player to use a phrase. The history or the referee can supply it first.")
    left, right = st.columns([3, 2])
    table(left, q.phrases(run), "No player repeated a phrase.")
    phrase = right.text_input("Find each use of a word, a phrase or a number such as #43").strip()
    if number := re.fullmatch(r"#(\d+)", phrase):
        events = q.mentions(run, number[1])
        st.subheader(f"Everything that names {phrase}")
        st.caption(f"The first {min(len(events), 100)} of {len(events)} texts, in the order of the run.")
        write_events(
            st, [f"**{event.actor}, {event.kind}** {event}".replace("**code, ", "**") for event in events[:100]]
        )
    elif phrase:
        said = q.said(run)
        table(right, said[said["words"].str.contains(phrase, case=False, regex=False)], "Nobody used it.")


def history_and_time(run: q.SavedRun, other: q.SavedRun | None):
    sources, later, size, time, chance = st.tabs(
        ["Sources", "Words from later years", "Size of the texts", "Time, tokens and limits", "Chance"]
    )
    sources.markdown("**What each player asked the library**")
    table(sources, q.readings(run), "Nobody asked the library.")
    sources.markdown("**What the players remember, and what stood between them before the start**")
    table(sources, q.past(run), "This run has no history.")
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

    by = (
        time.segmented_control("Sum by", ["year", "actor", "step", "window ends", "week ends"], default="year")
        or "year"
    )
    time.caption("Call minutes add the time of parallel calls. A pause adds no call minutes.")
    table(time, q.totals(run, by))
    time.markdown("**Starts, pauses and stops, in London time**")
    table(time, q.pauses(run), "This run did not start.")
    with time.expander("Every call"):
        table(st, q.times(run))
    with time.expander("Every usage report"):
        st.caption("A call can give several reports. The call table shows one. The run checks every report here.")
        table(st, q.reports(run))

    chance.caption("Code draws these numbers, and the same seed gives the same numbers. The draw counts as an event if "
                   "it is below the chance. The referee and the players never see these numbers.")  # fmt: skip
    table(chance, q.dice(run), "Chance is off in this run.")


def two_runs(run: q.SavedRun, other: q.SavedRun | None):
    if not other:
        st.info("Choose a second run on the left.")
        return
    st.markdown("**Settings that are not the same**")
    table(st, q.settings(run, other), "All settings are the same.")
    st.markdown("**How much the orders of two regions differ, in %**")
    years = sorted({*run.years} & {*other.years})
    apart = c.regions_apart(run, other, years).round().astype(int)
    st.dataframe(apart.rename(index="This run, {}".format, columns="Second run, {}".format), width="content")
    st.caption(
        "0: the same kinds of orders in the same shares. 100: no kind in both. It counts the years of both runs."
    )
    found = q.differences(run, other)
    if found.empty:
        st.info("The prompts and final replies match for all complete years.")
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


def several_runs(run: q.SavedRun, other: q.SavedRun | None):
    """All runs with the same number of years, side by side."""
    folders, most = [folder for folder in c.same_length(run) if load(folder).years], len(LINES)
    names = {folder: folder.name[18:] for folder in folders}  # without the time of the start
    if len({*names.values()}) < len(names):
        names = {folder: folder.name for folder in folders}
    hidden = st.toggle(
        "Hide the models",
        help="For a blind test. Close the sidebar, because it names the models. Then read the tabs from left to right.",
    )
    if hidden:
        folders.sort(key=lambda folder: crc32(folder.name.encode()))  # an order that tells nothing
        names = {folder: f"World {n}" for n, folder in enumerate(folders, 1)}
    chosen = st.multiselect("Runs", folders, folders[-most:], format_func=names.get, max_selections=most)
    chosen = [folder for folder in folders if folder in chosen]
    runs = {names[folder]: load(folder) for folder in chosen}
    common = sorted(set.intersection(*({*item.years} for item in runs.values()))) if runs else []
    if not common:
        st.info("Choose runs that have a complete year.")
        return
    first, last = common[0], common[-1]
    if first < last:
        first, last = st.slider(
            "Years that count", first, last, (first, last), help="The years that all these runs have."
        )
    years = range(first, last + 1)
    places = folders if len(folders) <= most else chosen  # a run keeps its colour when another one leaves
    signs = {names[folder]: ("━━", LINES[places.index(folder)]) for folder in chosen}
    rows = [
        {"run": name, "rules": f"version {item.setup.get('version', 1)}",
         "players": c.players(item), "referee": item.setup["models"]["referee"],
         "complete years": f"{len(item.years)} of {item.setup['years']}", "seed": item.setup["seed"]}
        for name, item in runs.items()
    ]  # fmt: skip
    table(st, pd.DataFrame(rows).drop(columns=["players", "referee"] if hidden else []))

    titles = ["The worlds", "Orders and results", "Words of the players", "Chronicles", "Works, treaties and names"]
    worlds, acts, words, texts, names, *replies = st.tabs([*titles, *([] if hidden else ["Replies of the models"])])
    _worlds(worlds, runs, signs, years)
    _orders(acts, runs, years)
    _words(words, runs, years)
    _chronicles(texts, runs)
    for name, item in runs.items():
        names.markdown(f"**{name}**")
        left, right = names.columns([3, 2])
        table(left, c.made(item, years))
        table(right, q.phrases(item, 20), "No name came back.")
    for place in replies:
        _replies(place, runs, years)


def _beside(place, runs: dict[str, q.SavedRun]):
    """One column for each run, three in a row."""
    names = [*runs]
    for start in range(0, len(names), 3):
        for name, column in zip(names[start : start + 3], place.columns(3), strict=False):
            column.markdown(f"#### {name}")
            yield runs[name], column


def _region(place, run: q.SavedRun, key: str) -> str:
    return place.segmented_control("Region", [c.ALL, *run.players], default=c.ALL, key=key) or c.ALL


def _worlds(place, runs: dict[str, q.SavedRun], signs: dict, years: range):
    first = next(iter(runs.values()))
    region = _region(place, first, "region of the values")
    signs = signs | {name: RUNS[name] for name in ("1997 trend", "Real world")}
    legend(place, signs)
    worlds = {name: item.worlds for name, item in runs.items()} | {"1997 trend": q.trend(first)}
    values = {name: c.world(item, region) for name, item in worlds.items()} | {"Real world": c.real_world(region)}
    columns = place.columns(2)
    for count, (name, (title, form)) in enumerate(c.WORLD.items()):
        rows = pd.DataFrame({run: item.set_index("year")[name] for run, item in values.items()}).reset_index()
        rows = rows[rows["year"].between(years[0] - 1, years[-1])]
        columns[count % 2].altair_chart(line_chart(rows, title, form, signs), width="stretch")
    place.caption(ABOUT_REAL)
    end = {run: item.set_index("year")[list(c.WORLD)].reindex([years[-1]]).iloc[0] for run, item in values.items()}
    start = {"1997": values["1997 trend"].set_index("year")[list(c.WORLD)].iloc[0]}
    place.markdown(f"**The values at the end of {years[-1]}**")
    rows = [
        {
            "value": title,
            **{
                run: "no value" if pd.isna(item[name]) else f"{item[name]:{form}}"
                for run, item in (start | end).items()
            },
        }  # fmt: skip
        for name, (title, form) in c.WORLD.items()
    ]
    table(place, pd.DataFrame(rows))


def _orders(place, runs: dict[str, q.SavedRun], years: range):
    place.markdown("**Orders of each kind**")
    region = _region(place, next(iter(runs.values())), "region of the orders")
    kinds = pd.concat(
        c.actions(item, years, region)["kind"].value_counts().rename("orders").reset_index().assign(run=name)
        for name, item in runs.items()
    )
    kinds["share"] = kinds["orders"] / kinds.groupby("run")["orders"].transform("sum")
    order = kinds.groupby("kind")["orders"].sum().sort_values(ascending=False).index.tolist()
    cell = alt.Chart(kinds).encode(
        x=alt.X("run:N", title=None, sort=list(runs), axis=alt.Axis(orient="top", labelAngle=0)),
        y=alt.Y("kind:N", title=None, sort=order, axis=alt.Axis(labelLimit=260, labelOverlap=False)),
        tooltip=["run", "kind", "orders", alt.Tooltip("share", format=".0%")],
    )
    fill = alt.Opacity("share:Q", scale=alt.Scale(domainMin=0, range=[0.04, 0.75]), legend=None)
    number = cell.mark_text(color=INK).encode(text="orders:Q")
    if kinds.empty:
        place.caption("No order in these years.")
    else:
        place.caption("A strong colour marks a kind with a large share of the orders of its run.")
        heat = (cell.mark_rect(color=LINES[0]).encode(opacity=fill) + number).properties(height=alt.Step(26))
        place.altair_chart(heat, width="stretch")
    for title, count in {"Results": c.results, "Agreements of each pair": c.partners}.items():
        place.markdown(f"**{title}**")
        rows = pd.DataFrame({name: count(item, years) for name, item in runs.items()})
        table(place, rows.rename_axis("what" if count is c.results else "pair").reset_index())
    place.markdown(f"**The goals of each government in {years[-1]}, the most important first**")
    rows = [
        {
            "region": me,
            **{name: "; ".join(i["goal"] for i in q.goals(item, years[-1], me)) for name, item in runs.items()},
        }
        for me in next(iter(runs.values())).players
    ]
    table(place, pd.DataFrame(rows))
    place.caption(
        "An offer needs a yes from each player that it names, in the next year. A ceasefire that both sides order in "
        "the same year needs no offer."
    )


def _replies(place, runs: dict[str, q.SavedRun], years: range):
    rows = pd.concat(c.replies(item, years).assign(run=name) for name, item in runs.items())
    shares = ("valid at first", "own words again", "words of another again")
    numbers = {"seconds": "{:.1f}", "tokens in": "{:,.0f}", "tokens out": "{:,.0f}", "words in a message": "{:.0f}"}
    for name, form in (dict.fromkeys(shares, "{:.0%}") | numbers).items():
        rows[name] = rows[name].map(form.format)
    table(place, rows[["run", *rows.columns.drop("run")]])
    place.caption(
        "One row for each model of a run. The referee is not in this table. `seconds` is the middle value, and the "
        "tokens are the mean of one call. `own words again` is the share of groups of five words that the same player "
        "wrote in an earlier year. `words of another again` is the share that only another player wrote before."
    )


def _words(place, runs: dict[str, q.SavedRun], years: range):
    players = next(iter(runs.values())).players
    with place:
        region = st.segmented_control("Region", players, default=players[0], key="region of the words") or players[0]
        year = pick_year([*years])
    for run, column in _beside(place, runs):
        said = q.said(run)
        write_words(column, said[(said["year"] == year) & (said["player"] == region)], *WORDS)


def _chronicles(place, runs: dict[str, q.SavedRun]):
    years = sorted({event.year for run in runs.values() for event in run.of_kind("chronicle")})
    if not years:
        place.caption("The first chronicle comes after five years.")
        return
    year = place.segmented_control("Chronicle of the five years to", years, default=years[-1]) or years[-1]
    for run, column in _beside(place, runs):
        texts = [event.text for event in run.of_kind("chronicle", year=year)]
        write(column, "\n\n".join(texts) or "This run has no chronicle for these years yet.")


VIEWS = {
    "Timeline and map": timeline,
    "Year and dispute": year_and_dispute,
    "Goals, words and acts": goals_and_acts,
    "The people and the rich": the_people,
    "Policy and moves": policy_and_moves,
    "Registers and words": registers_and_words,
    "History and time": history_and_time,
    "Two runs": two_runs,
    "Several runs": several_runs,
}


def main():
    st.set_page_config("AI UN", layout="wide")
    folders = q.folders()
    side = st.sidebar
    side.title("AI UN")
    if not folders:
        st.info("There is no saved run. This command makes one: `uv run aiun run experiments/sample/a.toml`")
        return
    first = next((place for place, folder in enumerate(folders) if load(folder).years), 0)  # a run with a complete year
    run = load(side.selectbox("Run", folders, first, format_func=lambda folder: folder.name))
    second = side.selectbox(
        "Second run", [None, *folders], format_func=lambda folder: folder.name if folder else "None"
    )
    view = side.radio("View", VIEWS)
    referee, made = run.setup["models"]["referee"], run.setup["made"]
    side.caption(f"Players: {c.players(run)}. Referee: {referee}. Made: {made}.")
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
