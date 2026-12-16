"""Prepare the CO2 Emissions model tables for Power BI from the raw country and year file.

The raw file mixes 232 countries with 46 regional and income group totals (rows with no ISO code).
Countries and the World total are kept apart so nothing is counted twice.
CO2 in the raw file is in million tonnes.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "visualizing_global_co2_data.csv"
OUT = ROOT / "data" / "model"
OUT.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(RAW)
countries = d[d.iso_code.notna()].copy()
world = d[d.country == "World"].set_index("year")
LAST, BASE = 2021, 1990
FUELS = [("coal", "Coal"), ("oil", "Oil"), ("gas", "Gas"), ("cement", "Cement"), ("flaring", "Flaring"), ("other_industry", "Other industry")]

# ---------------------------------------------------------------- World by year (billion tonnes)
w = world.loc[1850:LAST, ["co2", "co2_per_capita", "population", "co2_per_gdp"]].copy()
w["co2_bn"] = w.co2 / 1000
w["change"] = w.co2.pct_change()
w = w.reset_index()[["year", "co2_bn", "co2_per_capita", "change", "co2_per_gdp"]]
w.to_csv(OUT / "world.csv", index=False)

# ---------------------------------------------------------------- Fuel mix, 1990 and 2021
rows = []
for y in (BASE, LAST):
    total = world.loc[y, "co2"]
    for order, (f, name) in enumerate(FUELS, 1):
        v = world.loc[y, f"{f}_co2"]
        rows.append({"year": y, "fuel": name, "fuel_order": order, "co2_bn": v / 1000, "share": v / total})
pd.DataFrame(rows).to_csv(OUT / "fuel_mix.csv", index=False)

# ---------------------------------------------------------------- Countries, one row each, with 2021 values
c = countries[countries.year == LAST].set_index("country")
c00 = countries[countries.year == 2000].set_index("country").co2
growth = world.loc[LAST, "co2"] - world.loc[2000, "co2"]
s = pd.DataFrame({
    "iso_code": c.iso_code,
    "co2_mt": c.co2,
    "share_2021": c.co2 / world.loc[LAST, "co2"],
    "per_capita": c.co2_per_capita,
    "population_m": c.population / 1e6,
    "cumulative_mt": c.cumulative_co2,
    "share_cumulative": c.cumulative_co2 / world.loc[LAST, "cumulative_co2"],
    "co2_2000_mt": c00.reindex(c.index),
}).dropna(subset=["co2_mt"])
s["share_of_growth"] = (s.co2_mt - s.co2_2000_mt) / growth
peak = countries.dropna(subset=["co2"]).sort_values("co2").groupby("country").last()
s["peak_year"] = peak.year.reindex(s.index).astype("Int64")
s["peak_mt"] = peak.co2.reindex(s.index)
s["change_from_peak"] = s.co2_mt / s.peak_mt - 1
s["rank_2021"] = s.co2_mt.rank(ascending=False, method="first").astype(int)
s["rank_cumulative"] = s.cumulative_mt.rank(ascending=False, method="first").astype(int)
s["top10_2021"] = s.rank_2021 <= 10
s["top10_cumulative"] = s.rank_cumulative <= 10
s["large_country"] = s.population_m >= 10  # at least 10 million people, for the per person ranking
bigpc = s[s.large_country].per_capita.rank(ascending=False, method="first")
s["rank_per_capita_large"] = bigpc.astype("Int64")
s = s.reset_index().rename(columns={"index": "country"})
s.to_csv(OUT / "countries.csv", index=False)

# ---------------------------------------------------------------- Emissions over time for the largest emitters
big = ["China", "United States", "European Union (27)", "India", "Russia", "Japan"]
t = d[d.country.isin(big) & d.year.between(1950, LAST)][["country", "year", "co2"]].copy()
t["co2_bn"] = t.co2 / 1000
t[["country", "year", "co2_bn"]].to_csv(OUT / "emitters_over_time.csv", index=False)

# ---------------------------------------------------------------- Income groups and continents in 2021
groups = [("High income", "High-income countries", "Income group", 1), ("Upper middle income", "Upper-middle-income countries", "Income group", 2),
          ("Lower middle income", "Lower-middle-income countries", "Income group", 3), ("Low income", "Low-income countries", "Income group", 4),
          ("North America", "North America", "Continent", 1), ("Oceania", "Oceania", "Continent", 2), ("Europe", "Europe", "Continent", 3),
          ("Asia", "Asia", "Continent", 4), ("South America", "South America", "Continent", 5), ("Africa", "Africa", "Continent", 6)]
g = d[d.year == LAST].set_index("country")
grp = pd.DataFrame([{"group_name": name, "group_type": kind, "group_order": order, "co2_mt": g.loc[src, "co2"],
                     "population_m": g.loc[src, "population"] / 1e6, "per_capita": g.loc[src, "co2_per_capita"],
                     "share_co2": g.loc[src, "co2"] / world.loc[LAST, "co2"],
                     "share_population": g.loc[src, "population"] / world.loc[LAST, "population"]}
                    for name, src, kind, order in groups])
grp.to_csv(OUT / "groups.csv", index=False)

# ---------------------------------------------------------------- Growth since 2000: who added and who cut
rest = 1 - sum(s.set_index("country").share_of_growth.get(x, 0) for x in ["China", "India", "United States"])
eu = (g.loc["European Union (27)", "co2"] - d[(d.country == "European Union (27)") & (d.year == 2000)].co2.iloc[0]) / growth
contrib = pd.DataFrame([
    {"who": "China", "sort_order": 1, "share_of_growth": s.set_index("country").share_of_growth["China"]},
    {"who": "India", "sort_order": 2, "share_of_growth": s.set_index("country").share_of_growth["India"]},
    {"who": "Rest of world", "sort_order": 3, "share_of_growth": rest - eu},
    {"who": "European Union", "sort_order": 4, "share_of_growth": eu},
    {"who": "United States", "sort_order": 5, "share_of_growth": s.set_index("country").share_of_growth["United States"]}])
contrib.to_csv(OUT / "growth_2000_2021.csv", index=False)

# ---------------------------------------------------------------- Economy against emissions, 2005 to 2018 (GDP ends in 2018)
a = countries[countries.year == 2005].set_index("country")[["gdp", "co2"]]
b = countries[countries.year == 2018].set_index("country")[["gdp", "co2"]]
m = a.join(b, lsuffix="_2005", rsuffix="_2018").dropna()
m = m[m.co2_2005 >= 10]  # countries emitting at least 10 million tonnes in 2005
m["gdp_change"] = m.gdp_2018 / m.gdp_2005 - 1
m["co2_change"] = m.co2_2018 / m.co2_2005 - 1
m["outcome"] = "Economy grew, CO2 rose"
m.loc[(m.gdp_change > 0) & (m.co2_change < 0), "outcome"] = "Economy grew, CO2 fell"
m.loc[(m.gdp_change <= 0) & (m.co2_change < 0), "outcome"] = "Economy shrank, CO2 fell"
m.loc[(m.gdp_change <= 0) & (m.co2_change >= 0), "outcome"] = "Economy shrank, CO2 rose"
m["outcome_order"] = m.outcome.map({"Economy grew, CO2 fell": 1, "Economy grew, CO2 rose": 2, "Economy shrank, CO2 fell": 3, "Economy shrank, CO2 rose": 4})
cut = m[m.outcome == "Economy grew, CO2 fell"].co2_change.rank(method="first")
m["cut_rank"] = cut.reindex(m.index).astype("Int64")
m = m.reset_index().rename(columns={"index": "country"})[["country", "gdp_change", "co2_change", "outcome", "outcome_order", "cut_rank"]]
m.to_csv(OUT / "decoupling.csv", index=False)

# ---------------------------------------------------------------- Fall from peak for long industrialised emitters
peaks = []
for order, name in enumerate(["United Kingdom", "Germany", "European Union (27)", "France", "Japan", "United States"], 1):
    sr = d[(d.country == name) & d.co2.notna()].set_index("year").co2
    peaks.append({"who": name.replace(" (27)", ""), "sort_order": order, "peak_year": int(sr.idxmax()), "peak_mt": sr.max(),
                  "co2_2021_mt": sr[LAST], "change_from_peak": sr[LAST] / sr.max() - 1})
pd.DataFrame(peaks).to_csv(OUT / "peaks.csv", index=False)

print(pd.read_csv(OUT / "fuel_mix.csv").round(3))
print(contrib.round(3))
print(pd.read_csv(OUT / "peaks.csv").round(3))
print(m.outcome.value_counts())
print(grp.round(3))
print(s.sort_values("rank_2021").head(10)[["country", "co2_mt", "share_2021", "per_capita"]].round(2))
print(s.sort_values("rank_cumulative").head(10)[["country", "cumulative_mt", "share_cumulative"]].round(3))
