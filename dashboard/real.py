"""The real years since 1997, for the line "Real world" of the dashboard. No player and no referee reads them.

uv run python dashboard/real.py downloads the numbers again and writes real.csv.

The sources are those of docs/DESIGN.md, section 2: Our World in Data, and the World Bank for the GDP. The regions
are the same too: Russia is in Europe, the Middle East is in Asia, and America is North and South America.
"""

import io
import json
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

FILE = Path(__file__).parent / "real.csv"
FIRST = 1997
CHART = "https://ourworldindata.org/grapher/{}.csv?csvType=full"
GDP = "https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.KD?format=json&date=1997:2024&per_page=20000"
CONTINENTS = {"Europe": "Europe", "Asia": "Asia", "Africa": "Africa", "North America": "America",
              "South America": "America"}  # fmt: skip
WORLD = "World"
CO2, POPULATION, WARMING = "CO2", "population", "warming"


def _get(address: str) -> bytes:
    with urlopen(Request(address, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as reply:
        return reply.read()


def _chart(name: str) -> pd.DataFrame:
    """One value for each place and year. The first four columns are the place, its code, the year and the value."""
    rows = pd.read_csv(io.BytesIO(_get(CHART.format(name)))).iloc[:, :4]
    return rows.set_axis(["place", "code", "year", "value"], axis=1).query("year >= @FIRST")


def _of_regions(rows: pd.DataFrame) -> pd.Series:
    rows = rows[rows["place"].isin(CONTINENTS)]
    return rows.groupby([rows["place"].map(CONTINENTS), "year"])["value"].sum()


def _gdp() -> pd.Series:
    """Trillion US$ of 2015. Only countries with a value for every year count, so no country enters or leaves."""
    rows = [(row["countryiso3code"], int(row["date"]), row["value"]) for row in json.loads(_get(GDP))[1]]
    region = _chart("continents-according-to-our-world-in-data").dropna(subset="code").set_index("code")["value"]
    table = pd.DataFrame(rows, columns=["code", "year", "value"])
    table = table[table["code"].isin(region.index)].pivot(index="code", columns="year", values="value").dropna()
    return table.groupby(table.index.map(region).map(CONTINENTS)).sum().stack().rename_axis(["place", "year"]) / 1e12


def download() -> pd.DataFrame:
    people, co2 = _chart("population"), _chart("annual-co2-emissions-per-country")
    warm = _chart("temperature-anomaly").query("place == @WORLD").set_index("year")["value"]
    food, parts = _chart("daily-per-capita-caloric-supply"), people.set_index(["place", "year"])["value"]
    food["value"] *= [parts.get((row.place, row.year)) for row in food.itertuples()]
    measures = {
        POPULATION: _of_regions(people) / 1e6,
        "GDP": _gdp(),
        "energy": _of_regions(_chart("primary-energy-cons")) / 1e3,
        CO2: _of_regions(co2) / 1e9,
        "food": (_of_regions(food) / _of_regions(people)).replace(0, None).dropna(),
    }
    measures["GDP per person"] = (measures["GDP"] / measures[POPULATION] * 1e6).dropna()
    measures["population growth"] = (measures[POPULATION].groupby(level=0).pct_change() * 100).dropna()
    rows = [(place, year, name, value) for name, item in measures.items() for (place, year), value in item.items()]
    world = co2[co2["place"] == WORLD].set_index("year")["value"] / 1e9
    now = pd.Timestamp.now().year  # the mean temperature of this year is not complete
    rows += [(WORLD, year, CO2, value) for year, value in world.items()]
    rows += [(WORLD, year, WARMING, value - warm[FIRST]) for year, value in warm.items() if year < now]
    return pd.DataFrame(rows, columns=["place", "year", "measure", "value"])


def read() -> pd.DataFrame:
    """One row for each place and year, and one column for each measure."""
    return pd.read_csv(FILE).pivot(index=["place", "year"], columns="measure", values="value")


if __name__ == "__main__":
    download().to_csv(FILE, index=False, float_format="%.5g")
