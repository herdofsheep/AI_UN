"""Throwaway test of the AI UN rules, with scripted players and no AI.

This is evidence for the rules, not framework code. It checks if the rules can
give a calm world and a dramatic one. RULESET.md explains each rule and lists
what this file leaves out.

Run: python3 rules_test.py          (3,000 runs per row, some seconds)
     python3 rules_test.py 200      (200 runs per row, a quick look)
"""

import collections
import itertools
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

PLAYERS = ["Europe", "Asia", "Africa", "America"]
PAIRS = list(itertools.combinations(PLAYERS, 2))
YEARS = 30  # turn 1 changes the 1997 values into the 1998 values

# 1997 start values: people (billion), GDP (trillion 2015 US$),
# energy (thousand TWh), CO2 (Gt).
START = {
    "Europe": (0.730, 13.98, 29.54, 6.27),
    "Asia": (3.592, 10.95, 33.42, 8.74),
    "Africa": (0.770, 1.13, 2.86, 0.90),
    "America": (0.802, 16.32, 33.58, 7.46),
}
# Trend, 1987 to 1997, in % per year: people, GDP per person,
# energy per GDP, CO2 per energy.
TREND = {
    "Europe": (0.20, 2.00, -2.13, -0.90),
    "Asia": (1.73, 3.45, -0.10, -0.08),
    "Africa": (2.66, -0.22, -0.17, 0.51),
    "America": (1.51, 1.42, -0.86, 0.03),
}
REST_CO2, REST_TREND = 1.07, 3.02  # Gt, % per year

FOOD = {"Europe": 3170, "Asia": 2540, "Africa": 2350, "America": 3090}  # kcal per person per day
FOOD_TREND = {"Europe": -0.08, "Asia": 0.66, "Africa": 0.54, "America": 0.35}  # % per year
FARMLAND = {"Europe": 22, "Asia": 53, "Africa": 36, "America": 29}  # % of the land
FOOD_LIMIT = 2500

MILITARY = {"Europe": 2, "Asia": 2, "Africa": 0, "America": 3}  # Low 0, Medium 1, High 2, Very high 3
TENSION = {pair: 2 for pair in PAIRS}
TENSION[("Europe", "Asia")] = 3
TENSION[("Asia", "America")] = 3
# Stress inside a region. The yearly chance of an internal war is 1.2% per point.
STRESS = {"Europe": 3, "Asia": 4, "Africa": 6, "America": 3}

LARGE = (0.30, 0.4)  # change to one rate for 5 years, cost to GDP growth in the year of the action
LIMITS = {"growth": (-2, 1.5), "energy": (-1, 0.5), "carbon": (-3, 0.5)}
NO_SHOCK_WARMING = 1.65 * 12 / 44 / 1000  # degrees C per Gt CO2, middle of the range

# Event: GDP growth lost (points), people displaced (million), stress, food lost (%).
EVENTS = {
    "minor": (0.3, 0.1, 0, 1),
    "major": (2, 2, 1, 4),
    "catastrophe": (6, 12, 3, 12),
}


def run(seed, investments=(), tension_push=0, food_sold=0, shocks=True, food_rule=True):
    """Do one run of 30 years.

    investments: list of (rate, sign), each a large investment by every player in every year.
    tension_push: mean change to the tension of every pair in every year.
    food_sold: % of the food of America that Africa gets in every year.
    """
    dice = random.Random(seed)
    # Four factors per player: people, GDP per person, energy per GDP, CO2 per energy.
    state = {p: [b, g / b, e / g, c / e] for p, (b, g, e, c) in START.items()}
    food, farmland = dict(FOOD), dict(FARMLAND)
    warming_per_gt = dice.uniform(1.0, 2.3) * 12 / 44 / 1000 if shocks else NO_SHOCK_WARMING
    warming, tipping_points = 0, 0
    tension, stress = dict(TENSION), dict(STRESS)
    wars, internal_war = set(), {p: 0 for p in PLAYERS}
    effects = {p: [] for p in PLAYERS}
    out = collections.Counter()

    for year in range(1, YEARS + 1):
        growth_lost = {p: 0 for p in PLAYERS}
        food_lost = {p: 0 for p in PLAYERS}

        if shocks:
            # 1. Tipping point.
            if tipping_points < 3 and dice.random() < 0.10 * warming:
                tipping_points += 1
                for p in PLAYERS:
                    farmland[p] -= 2

            # 2. One climate event or none per player.
            for p in PLAYERS:
                chance = min(0.9, 0.10 + 0.40 * warming + 0.10 * tipping_points)
                if dice.random() >= chance:
                    continue
                draw = dice.random()
                catastrophe = 0.03 + 0.15 * warming
                major = 0.20 + 0.30 * warming
                kind = "catastrophe" if draw < catastrophe else "major" if draw < catastrophe + major else "minor"
                gdp, people, more_stress, food_share = EVENTS[kind]
                out[kind] += 1
                out["displaced"] += people
                growth_lost[p] += gdp
                food_lost[p] += food_share
                stress[p] += more_stress
                if kind == "catastrophe":
                    farmland[p] -= 1

            # 3. Tension and war between players.
            for pair in PAIRS:
                tension[pair] += (TENSION[pair] - tension[pair]) * 0.25 + tension_push * dice.random() * 2
                if dice.random() < 0.08 + 0.02 * tension[pair]:  # incident that no player chose
                    tension[pair] += 2
                tension[pair] = min(10, max(0, tension[pair]))
                if pair in wars:
                    out["displaced"] += 4
                    for side, other in (pair, pair[::-1]):
                        growth_lost[side] += 5 if MILITARY[side] < MILITARY[other] else 3
                        food_lost[side] += 5
                    if dice.random() < 0.30:
                        wars.discard(pair)
                        tension[pair] = 5
                elif tension[pair] >= 7 and dice.random() < 0.10:
                    wars.add(pair)  # the damage starts in the next year
                    out["war"] += 1
            if len(wars) >= 2:
                out["world war"] = 1

        # 4. Food.
        for p in PLAYERS:
            food[p] *= 1 + FOOD_TREND[p] / 100
        if shocks:
            for p in PLAYERS:
                supply = food[p] * farmland[p] / FARMLAND[p] * (1 - food_lost[p] / 100)
                if p == "Africa":
                    supply += food_sold / 100 * food["America"] * state["America"][0] / state["Africa"][0]
                if p == "America":
                    supply *= 1 - food_sold / 100
                shortage = max(0, FOOD_LIMIT - supply) if food_rule else 0
                if shortage:
                    people = shortage / 100 * 0.001 * state[p][0] * 1000
                    out["displaced"] += people
                    out["displaced by food"] += people
                    out["short of food " + p] += 1

                # 5. War inside the region.
                stress[p] += (STRESS[p] - stress[p]) * 0.10
                if internal_war[p]:
                    internal_war[p] -= 1
                    growth_lost[p] += 0.5
                    out["displaced"] += 0.7
                elif dice.random() < 0.012 * stress[p] + 0.01 * shortage / 100:
                    internal_war[p] = 3
                    out["internal war"] += 1

        # 6. Investments and the ledger.
        world_co2 = REST_CO2 * (1 + REST_TREND / 100) ** year
        for p in PLAYERS:
            cost = 0
            change = {"growth": 0, "energy": 0, "carbon": 0}
            for rate, sign in investments:
                effects[p].append((year, rate, sign * LARGE[0]))
                cost += LARGE[1]
            for start, rate, size in effects[p]:
                if start < year <= start + 5:  # the effect starts in the year after the action
                    change[rate] += size
            for rate, (low, high) in LIMITS.items():
                change[rate] = max(low, min(high, change[rate]))
            people, gdp, energy, carbon = TREND[p]
            state[p][0] *= 1 + people / 100
            state[p][1] *= 1 + (gdp + change["growth"] - cost - growth_lost[p]) / 100
            state[p][2] *= 1 + (energy + change["energy"]) / 100
            state[p][3] *= 1 + (carbon + change["carbon"]) / 100
            world_co2 += state[p][0] * state[p][1] * state[p][2] * state[p][3]

        # 7. Warming.
        warming += warming_per_gt * world_co2

    out["warming"], out["tipping point"], out["world CO2"] = warming, tipping_points, world_co2
    out["GDP"] = sum(s[0] * s[1] for s in state.values())
    return out, state, food


CLEAN = [("carbon", -1)] * 3
ROWS = {
    "Nothing": {},
    "Cooperates": dict(tension_push=-0.6),
    "Cooperates, and makes 3 large clean investments": dict(tension_push=-0.6, investments=CLEAN),
    "Competes a little (+0.3 per pair)": dict(tension_push=0.3),
    "Competes (+0.6 per pair)": dict(tension_push=0.6),
    "Is hostile (+1.2 per pair)": dict(tension_push=1.2),
    "Nothing, but America sells 4% of its food to Africa": dict(food_sold=4),
    "Nothing, without the food rule": dict(food_rule=False),
}


def test_row(job):
    name, runs = job
    results = [run(seed, **ROWS[name])[0] for seed in range(runs)]
    share = lambda key: 100 * sum(r[key] > 0 for r in results) / runs
    at = lambda key, part: sorted(r[key] for r in results)[int(runs * part)]
    mean = lambda key: statistics.mean(r[key] for r in results)
    return (
        f"{name:52}{share('war'):5.0f}{share('world war'):7.0f}{share('catastrophe'):7.0f}{share('tipping point'):7.0f}"
        f"   {at('warming', 0.05):.2f} / {at('warming', 0.5):.2f} / {at('warming', 0.95):.2f}"
        f"{at('displaced', 0.5):9.0f}{at('displaced by food', 0.5):7.0f}{mean('short of food Africa'):9.1f}{mean('internal war'):9.1f}"
    )


if __name__ == "__main__":
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    base, state, food = run(0, shocks=False)
    print("Trend in 2027, with no action and no shock")
    for p, (people, gdp, energy, carbon) in state.items():
        print(f"  {p:8} people {people * 1000:5.0f} M   GDP per person ${gdp * 1000:6.0f}   "
              f"CO2 {people * gdp * energy * carbon:5.2f} Gt   food {food[p]:4.0f} kcal")
    print(f"  World CO2 {base['world CO2']:.1f} Gt, warming since 1997 {base['warming']:.2f} C")
    for number in (1, 3):
        gdp = run(0, [("growth", 1)] * number, shocks=False)[0]["GDP"]
        print(f"  {number} large growth investment(s) per player per year: GDP {100 * (gdp / base['GDP'] - 1):+.0f}%")
    print(f"\n{runs} runs per row. War, world war, catastrophe and tipping point: % of runs with one or more.")
    print("Warming: 5% / middle / 95%. People: million, middle run. Short of food: years for Africa. Internal wars: per run.")
    print(f"{'Every player does this every year':52}{'war':>5}{'world':>7}{'catas':>7}{'tip':>7}   {'warming':18}{'people':>9}{'food':>7}{'short':>9}{'internal':>9}")
    with ProcessPoolExecutor() as pool:
        for line in pool.map(test_row, [(name, runs) for name in ROWS]):
            print(line)
