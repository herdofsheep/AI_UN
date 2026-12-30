"""Rebuild the numeric inputs with the original World Bank and OWID series, before 1998.

Run from the repository root with python data/derive.py .context/tmp/data.
Print the inputs for review. Do not change an experiment when a source revises its data.
"""

import csv
import json
import subprocess
import sys
import tomllib
from pathlib import Path

WB = {"gdp": "NY.GDP.MKTP.KD", "mil": "MS.MIL.XPND.CD", "land": "AG.LND.TOTL.K2"}
OWID = {
    "pop": "population",
    "energy": "primary-energy-cons",
    "co2": "annual-co2-emissions-per-country",
    "food": "daily-per-capita-caloric-supply",
    "migrants": "migrant-stock-total",
    "ref": "refugee-population-by-country-or-territory-of-origin",
    "bottom": "incomes-of-the-richest.csv?quantile=_10_40_50&welfare_type=before_tax",
    "arms": "nuclear-warhead-stockpiles-lines",
    "built": "land-use-over-the-long-term",
    "forest": "forest-area-km",
    "farm": "total-agricultural-area-over-the-long-term",
    "cont": "continents-according-to-our-world-in-data",
}
folder = Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=True)


def read(file, url):
    path = folder / file
    if not path.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "2", url, "-o", str(path)], check=True)
    return path.read_text()


data = {}
for key, indicator in WB.items():
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=1987:1997&format=json&per_page=10000"
    meta, rows = json.loads(read(key + ".json", url))
    if meta["pages"] != 1:
        raise ValueError(f"{key}: the World Bank response has more than one page")
    data[key] = {(r["countryiso3code"], int(r["date"])): r["value"] for r in rows if r["value"] is not None}

for key, slug in OWID.items():
    url = "https://ourworldindata.org/grapher/" + slug + ("" if "?" in slug else ".csv")
    table = list(csv.reader(read(key + ".csv", url).splitlines()))[1:]
    if key == "cont":
        europe = {c for _, c, _, region in table if region == "Europe" and len(c) == 3} - {"RUS"}
        europe.add("XKX")
        continue
    if key == "bottom":
        data["top"] = {(c, int(y)): float(v) for _, c, y, v, *_ in table if v}
    data[key] = {
        ("XKX" if name == "Serbia and Kosovo" else c, int(y)): float(value)
        for name, c, y, *values in table
        if (value := values[-1 if key in {"built", "bottom"} else 0])
    }


def european(key, year, countries):
    absent = sorted(c for c in countries if (c, year) not in data[key])
    if absent:
        print(f"Europe {key} {year}, no row for:", *absent, file=sys.stderr)
    return sum(data[key][c, year] for c in sorted(countries - set(absent)))


def total(key, region, year):
    values = data[key]
    if region == "China":
        if key == "forest" and ("HKG", year) not in values:
            print("No Hong Kong forest row. Use mainland forest area.", file=sys.stderr)
            return values["CHN", year]
        return values["CHN", year] + values["HKG", year]
    if region == "Europe":
        return values["OWID_EUR", year] - values["RUS", year]
    return values[region, year]


def rate(before, after, start):
    return round(100 * ((after / before) ** (1 / (1997 - start)) - 1), 5)


def food(region, year):
    def supply(code):
        return data["food"][code, year] * data["pop"][code, year]

    if region == "Europe":
        return (supply("OWID_EUR") - supply("RUS")) / total("pop", region, year)
    if region == "China":
        return (supply("CHN") + supply("HKG")) / total("pop", region, year)
    return data["food"][region, year]


def baseline(region, start, wid, powers):
    year = 1997
    bottom, top = data["bottom"], data["top"]
    pop, energy, co2 = (total(k, region, year) for k in ("pop", "energy", "co2"))
    p0, e0, c0 = (total(k, region, start) for k in ("pop", "energy", "co2"))
    before, after = p0, pop
    if region == "Europe":
        gdp = european("gdp", year, europe)
        g0 = european("gdp", start, europe)
        matched = {c for c in europe if (c, start) in data["gdp"]}
        if any((c, year) not in data["gdp"] for c in matched):
            raise ValueError("Missing 1997 European GDP for a country in the trend")
        # Divide GDP by the population of exactly the same states at each endpoint.
        before, after = (sum(data["pop"][c, y] for c in sorted(matched)) for y in (start, year))
        print(f"Matched European population coverage {after / pop:.3%}", file=sys.stderr)
        g1 = european("gdp", year, matched)
        print(f"Matched European GDP coverage {g1 / gdp:.3%}", file=sys.stderr)
        force, refugees = (european(k, year, europe) for k in ("mil", "ref"))
        # Approximate missing Belgium/Luxembourg and former FR Yugoslavia, including Kosovo.
        land = european("land", year, europe) + 33000 + 102000
    else:
        gdp = g1 = total("gdp", region, year)
        g0 = total("gdp", region, start)
        force = data["mil"][powers[0], year]
        refugees = total("ref", region, year)
        land = total("land", region, year)
    food_start = max(start, 1992) if region in ("RUS", "Europe") else start
    return dict(
        population=round(pop / 1e6, 6),
        gdp=round(gdp / 1e12, 7),
        energy=round(energy / 1000, 7),
        co2=round(co2 / 1e9, 9),
        food=round(food(region, year), 2),
        refugees=refugees / 1e6,
        migrants=total("migrants", region, 1995) / 1e6,
        **{
            ("farmland" if k == "farm" else k): round(total(k, region, year) / land, 3)
            for k in ("forest", "farm", "built")
        },
        force=round(force / 1e9, 3),
        warheads=int(sum(data["arms"][c, year] for c in powers)),
        share=bottom[wid, year],
        rich_share=top[wid, year],
        against=round(60 - 2 * bottom[wid, year], 2),
        rates=dict(
            population=rate(p0, pop, start),
            growth=rate(g0 / before, g1 / after, start),
            energy=rate(e0 / g0, energy / g1, start),
            carbon=rate(c0 / e0, co2 / energy, start),
            food=rate(food(region, food_start), food(region, year), food_start),
            share=rate(bottom[wid, start], bottom[wid, year], start),
            rich_share=rate(top[wid, start], top[wid, year], start),
        ),
    )


regions = {
    "USA": ("USA", 1987, "USA", ["USA"]),
    "China": ("China", 1987, "CHN", ["CHN"]),
    "Europe": ("Europe", 1990, "WID_EUR", ["GBR", "FRA"]),
    "Russia": ("RUS", 1989, "RUS", ["RUS"]),
}
players = {name: baseline(*args) for name, args in regions.items()}


def remainder(key, year):
    return data[key]["OWID_WRL", year] - sum(total(key, r[0], year) for r in regions.values())


def world_ratio(key1, key2, year):
    def global_value(k):
        return data[k]["WLD" if k == "gdp" else "OWID_WRL", year]

    return global_value(key1) / global_value(key2)


def trend(a, b):
    return rate(world_ratio(a, b, 1987), world_ratio(a, b, 1997), 1987)


# Compare each derived field against the file that a run actually reads.
observed = {
    "players": players,
    "world": {
        "rest_co2": round(remainder("co2", 1997) / 1e9, 9),
        "rest_co2_rate": rate(remainder("co2", 1987), remainder("co2", 1997), 1987),
        "rest_population": round(remainder("pop", 1997) / 1e6, 6),
        "transition": {"targets": {"growth": trend("gdp", "pop"), "energy": trend("energy", "gdp")}},
    },
}


def differences(actual, expected, prefix=""):
    for key, value in actual.items():
        path = prefix + key
        if isinstance(value, dict):
            yield from differences(value, expected.get(key, {}), path + ".")
        elif value != expected.get(key):
            yield f"{path}: source {value}, run file {expected.get(key)}"


print(json.dumps(observed, indent=2))
saved = tomllib.loads(Path(__file__).with_name("four.toml").read_text())
if changes := list(differences(observed, saved)):
    raise SystemExit("\n".join(changes))
