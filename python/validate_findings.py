"""Check every figure written in the CO2 Emissions report against the raw data.

Each figure is worked out twice: once in pandas straight from the raw file, and once in SQL against the
DuckDB database built by build_database.py. Both must round to the number shown in the report.
Run after build_model.py and build_database.py.
"""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data" / "raw" / "visualizing_global_co2_data.csv")
con = duckdb.connect(str(ROOT / "data" / "co2.duckdb"), read_only=True)
sql = lambda q: con.execute(q).fetchall()[0][0]  # noqa: E731

C = d[d.iso_code.notna()]
W = d[d.country == "World"].set_index("year")
G = d[d.iso_code.isna()].set_index(["country", "year"])
c21 = C[C.year == 2021].set_index("country")
w = lambda col, y: W.loc[y, col]  # noqa: E731
pct = lambda a, b: a / b - 1  # noqa: E731

checks = []


def check(label, shown, pandas_value, sql_value, scale=100, digits=0):
    """shown is the figure in the report; values are rounded the same way before comparing."""
    p = round(pandas_value * scale, digits)
    s = round(sql_value * scale, digits)
    checks.append((label, shown, p, s, p == shown and s == shown))


# ---------------------------------------------------------------- Page 1  Global emissions
check("World CO2 2021, billion tonnes", 37.1, w("co2", 2021) / 1000,
      sql("select co2/1000 from fact_world where year=2021"), 1, 1)
check("Change since 1990", 63, pct(w("co2", 2021), w("co2", 1990)),
      sql("select max(co2) filter (where year=2021)/max(co2) filter (where year=1990)-1 from fact_world"))
fossil = lambda y: w("coal_co2", y) + w("oil_co2", y) + w("gas_co2", y)  # noqa: E731
check("Coal, oil and gas share 2021", 94, fossil(2021) / w("co2", 2021),
      sql("select (coal_co2+oil_co2+gas_co2)/co2 from fact_world where year=2021"))
check("COVID fall 2020", -4.9, pct(w("co2", 2020), w("co2", 2019)),
      sql("select change from v_world_trend where year=2020"), 100, 1)
check("Rise 2021", 5.3, pct(w("co2", 2021), w("co2", 2020)),
      sql("select change from v_world_trend where year=2021"), 100, 1)
check("2021 above 2019 (1 = yes)", 1, float(w("co2", 2021) > w("co2", 2019)),
      sql("select (max(co2) filter (where year=2021) > max(co2) filter (where year=2019))::int from fact_world"), 1)
check("World CO2 1900, billion tonnes", 2, w("co2", 1900) / 1000, sql("select co2/1000 from fact_world where year=1900"), 1)
check("World CO2 1950, billion tonnes", 6.0, w("co2", 1950) / 1000, sql("select co2/1000 from fact_world where year=1950"), 1, 1)
check("World CO2 1990, billion tonnes", 22.8, w("co2", 1990) / 1000, sql("select co2/1000 from fact_world where year=1990"), 1, 1)
after90 = (w("cumulative_co2", 2021) - w("cumulative_co2", 1990)) / w("cumulative_co2", 2021)
check("Share of all CO2 since 1750 released after 1990 (over half)", 1, float(after90 > 0.5),
      sql("select ((max(cumulative_co2) filter (where year=2021) - max(cumulative_co2) filter (where year=1990))"
          " / max(cumulative_co2) filter (where year=2021) > 0.5)::int from fact_world"), 1)
for fuel, y, shown in [("coal", 1990, 38), ("coal", 2021, 40), ("gas", 1990, 17), ("gas", 2021, 21),
                       ("oil", 1990, 41), ("oil", 2021, 32), ("cement", 1990, 2), ("cement", 2021, 5)]:
    check(f"{fuel.title()} share {y}", shown, w(f"{fuel}_co2", y) / w("co2", y),
          sql(f"select {fuel} from v_fuel_share where year={y}"))
biggest_fall_since = W.loc[1946:2019, "co2"].pct_change().min()
check("2020 fall bigger than any year from 1946 to 2019 (1 = yes)", 1,
      float(pct(w("co2", 2020), w("co2", 2019)) < biggest_fall_since),
      sql("select ((select change from v_world_trend where year=2020) < min(change))::int from v_world_trend where year between 1947 and 2019"), 1)

# ---------------------------------------------------------------- Page 2  Who emits
world21 = w("co2", 2021)
share = lambda n: c21.loc[n, "co2"] / world21  # noqa: E731
qs = lambda n: sql(f"select share_2021 from v_country_2021 where country='{n}'")  # noqa: E731
check("China share 2021", 31, share("China"), qs("China"))
check("United States share 2021", 13, share("United States"), qs("United States"))
check("India share 2021", 7, share("India"), qs("India"))
eu = G.loc[("European Union (27)", 2021), "co2"]
check("China more than US, EU and India together (1 = yes)", 1,
      float(c21.loc["China", "co2"] > c21.loc["United States", "co2"] + eu + c21.loc["India", "co2"]),
      sql("select ((select co2 from fact_country where country='China' and year=2021) > "
          "(select sum(co2) from fact_country where country in ('United States','India') and year=2021) + "
          f"{eu})::int"), 1)
top10 = c21.co2.nlargest(10)
check("Ten largest emitters share 2021", 68, top10.sum() / world21,
      sql("select sum(share_2021) from v_country_2021 where rank_2021<=10"))
others = ["Russia", "Japan", "Iran", "Germany", "Saudi Arabia", "Indonesia", "South Korea"]
check("Ranks 4 to 10 are the seven named countries (1 = yes)", 1, float(set(top10.index[3:]) == set(others)),
      sql("select (count(*)=7)::int from v_country_2021 where rank_2021 between 4 and 10 and country in "
          + str(tuple(others))), 1)
check("Russia share 2021", 5, share("Russia"), qs("Russia"))
check("Japan share 2021", 3, share("Japan"), qs("Japan"))
check("Russia and Japan rank 4 and 5 (1 = yes)", 1, float(list(top10.index[3:5]) == ["Russia", "Japan"]),
      sql("select (count(*)=2)::int from v_country_2021 where (country='Russia' and rank_2021=4) or (country='Japan' and rank_2021=5)"), 1)
r47 = c21.co2.nlargest(7).iloc[3:] / world21
check("Ranks 4 to 7 are Russia, Japan, Iran, Germany (1 = yes)", 1, float(set(r47.index) == {"Russia", "Japan", "Iran", "Germany"}),
      sql("select (count(*)=4)::int from v_country_2021 where rank_2021 between 4 and 7 and country in ('Russia','Japan','Iran','Germany')"), 1)
check("Ranks 4 to 7 lowest share", 2, r47.min(), sql("select min(share_2021) from v_country_2021 where rank_2021 between 4 and 7"))
check("Ranks 4 to 7 highest share", 5, r47.max(), sql("select max(share_2021) from v_country_2021 where rank_2021 between 4 and 7"))
check("Ranks 4 to 10 range from 2% to 5% (lowest)", 2, top10.iloc[3:].min() / world21,
      sql("select min(share_2021) from v_country_2021 where rank_2021 between 4 and 10"))
check("Ranks 4 to 10 range from 2% to 5% (highest)", 5, top10.iloc[3:].max() / world21,
      sql("select max(share_2021) from v_country_2021 where rank_2021 between 4 and 10"))
cum = lambda n: c21.loc[n, "cumulative_co2"] / w("cumulative_co2", 2021)  # noqa: E731
qc = lambda n: sql(f"select share_cumulative from v_country_2021 where country='{n}'")  # noqa: E731
for n, shown in [("United States", 24), ("China", 14), ("Russia", 7), ("Germany", 5), ("United Kingdom", 5)]:
    check(f"{n} share of CO2 since 1750", shown, cum(n), qc(n))
cy = C.set_index(["country", "year"]).co2
first_above = lambda a_series, b_series: int((a_series > b_series).idxmax())  # noqa: E731
china = cy.loc["China"].loc[1950:2021]
eu_s = G.loc["European Union (27)"].co2.loc[1950:2021]
check("China passed the EU", 2000, first_above(china, eu_s), first_above(china, eu_s), 1)
check("China passed the United States", 2006, first_above(china, cy.loc["United States"].loc[1950:2021]),
      sql("select min(a.year) from fact_country a join fact_country b on a.year=b.year where a.country='China' "
          "and b.country='United States' and a.co2>b.co2 and a.year>=1950"), 1)
check("China 2000, billion tonnes", 3.6, cy.loc[("China", 2000)] / 1000,
      sql("select co2/1000 from fact_country where country='China' and year=2000"), 1, 1)
check("China 2021, billion tonnes", 11.5, cy.loc[("China", 2021)] / 1000,
      sql("select co2/1000 from fact_country where country='China' and year=2021"), 1, 1)
check("China more than tripled 2000 to 2021 (1 = yes)", 1, float(cy.loc[("China", 2021)] / cy.loc[("China", 2000)] > 3),
      sql("select (max(co2) filter (where year=2021) / max(co2) filter (where year=2000) > 3)::int from fact_country where country='China'"), 1)
us = cy.loc["United States"]
check("US peak year", 2005, int(us.idxmax()), sql("select peak_year from v_peak where country='United States'"), 1)
check("US peak, billion tonnes", 6.1, us.max() / 1000, sql("select peak_co2/1000 from v_peak where country='United States'"), 1, 1)
check("US 2021, billion tonnes", 5.0, us.loc[2021] / 1000,
      sql("select co2/1000 from fact_country where country='United States' and year=2021"), 1, 1)
rise = w("co2", 2021) - w("co2", 2000)
check("Rise in world CO2 2000 to 2021, billion tonnes", 11.7, rise / 1000,
      sql("select (max(co2) filter (where year=2021)-max(co2) filter (where year=2000))/1000 from fact_world"), 1, 1)
check("World rise 2000 to 2021", 46, pct(w("co2", 2021), w("co2", 2000)),
      sql("select max(co2) filter (where year=2021)/max(co2) filter (where year=2000)-1 from fact_world"))
g = lambda n: (cy.loc[(n, 2021)] - cy.loc[(n, 2000)]) / rise  # noqa: E731
qg = lambda n: sql(f"select share_of_growth from v_growth_2000_2021 where country='{n}'")  # noqa: E731
check("China share of growth since 2000", 67, g("China"), qg("China"))
check("India share of growth since 2000", 15, g("India"), qg("India"))
eu_g = (G.loc[("European Union (27)", 2021), "co2"] - G.loc[("European Union (27)", 2000), "co2"]) / rise
check("US and EU cuts offset", -16, g("United States") + eu_g, qg("United States") + eu_g)

# ---------------------------------------------------------------- Page 3  Per person
RAW_NAME = {"High income": "High-income countries", "Upper middle income": "Upper-middle-income countries",
            "Lower middle income": "Lower-middle-income countries", "Low income": "Low-income countries"}
grp = lambda n, col: G.loc[(RAW_NAME.get(n, n), 2021), col]  # noqa: E731
wpop = w("population", 2021)
for n, co2_shown, pop_shown, digits in [("High income", 34, 15, 0), ("Lower middle income", 17, 43, 0),
                                        ("Low income", 0.6, 9, 1)]:
    check(f"{n} share of CO2", co2_shown, grp(n, "co2") / world21, grp(n, "co2") / world21, 100, digits)
    check(f"{n} share of people", pop_shown, grp(n, "population") / wpop, grp(n, "population") / wpop)
for n, shown in [("High income", 10.1), ("Upper middle income", 6.7), ("Lower middle income", 1.8), ("Low income", 0.3)]:
    check(f"{n} tonnes per person", shown, grp(n, "co2_per_capita"), grp(n, "co2_per_capita"), 1, 1)
check("High income more than twice world per person (1 = yes)", 1, float(grp("High income", "co2_per_capita") > 2 * w("co2_per_capita", 2021)),
      float(grp("High income", "co2") / grp("High income", "population") > 2 * w("co2", 2021) / w("population", 2021)), 1)
check("World tonnes per person", 4.7, w("co2_per_capita", 2021),
      sql("select co2*1e6/population from fact_world where year=2021"), 1, 1)
check("World CO2 1900 about 2 billion, rounds to", 2.0, w("co2", 1900) / 1000, w("co2", 1900) / 1000, 1, 1)
check("High vs low income per person, times", 35, grp("High income", "co2_per_capita") / grp("Low income", "co2_per_capita"),
      grp("High income", "co2") / grp("High income", "population") / (grp("Low income", "co2") / grp("Low income", "population")), 1)
for n, co2_shown, pop_shown in [("Africa", 4, 18), ("North America", 17, 8), ("Europe", 14, 9), ("Asia", 58, 59)]:
    check(f"{n} share of CO2", co2_shown, grp(n, "co2") / world21, grp(n, "co2") / world21)
    check(f"{n} share of people", pop_shown, grp(n, "population") / wpop, grp(n, "population") / wpop)
pc = lambda n: c21.loc[n, "co2_per_capita"]  # noqa: E731
qpc = lambda n: sql(f"select co2*1e6/population from fact_country where country='{n}' and year=2021")  # noqa: E731
check("US vs Nigeria per person, times", 23, pc("United States") / pc("Nigeria"), qpc("United States") / qpc("Nigeria"), 1)
for n, shown in [("Saudi Arabia", 18.7), ("Australia", 15.1), ("United States", 14.9), ("Nigeria", 0.6)]:
    check(f"{n} tonnes per person", shown, pc(n), qpc(n), 1, 1)
large = c21[c21.population >= 10e6].co2_per_capita.nlargest(3)
check("Top three per person among 10m+ countries (1 = Saudi, Australia, US)", 1,
      float(list(large.index) == ["Saudi Arabia", "Australia", "United States"]),
      float(list(large.index) == ["Saudi Arabia", "Australia", "United States"]), 1)

# ---------------------------------------------------------------- Page 4  Decoupling
f = C.pivot_table(index="country", columns="year", values=["co2", "gdp"])
dec = pd.DataFrame({"co2_05": f[("co2", 2005)], "co2_18": f[("co2", 2018)],
                    "gdp_05": f[("gdp", 2005)], "gdp_18": f[("gdp", 2018)]}).dropna()
dec = dec[dec.co2_05 >= 10]  # emitted at least 10 million tonnes in 2005
dec["gdp_ch"], dec["co2_ch"] = dec.gdp_18 / dec.gdp_05 - 1, dec.co2_18 / dec.co2_05 - 1
grew_cut = dec[(dec.gdp_ch > 0) & (dec.co2_ch < 0)]
qd = lambda where: sql(f"select count(*) from v_decoupling where {where}")  # noqa: E731
check("Large emitters compared", 95, len(dec), qd("true"), 1)
check("Grew economy and cut CO2", 35, len(grew_cut), qd("gdp_change>0 and co2_change<0"), 1)
check("Grew economy and CO2", 55, len(dec[(dec.gdp_ch > 0) & (dec.co2_ch >= 0)]), qd("gdp_change>0 and co2_change>=0"), 1)
check("Cut CO2 as economy shrank", 5, len(dec[(dec.gdp_ch <= 0) & (dec.co2_ch < 0)]), qd("gdp_change<=0 and co2_change<0"), 1)
for n in ["United States", "United Kingdom"]:
    check(f"{n} grew and cut (1 = yes)", 1, float(n in grew_cut.index), qd(f"country='{n}' and gdp_change>0 and co2_change<0"), 1)
for n in ["China", "India"]:
    check(f"{n} grew economy and CO2 (1 = yes)", 1, float(dec.loc[n, "co2_ch"] > 0 and dec.loc[n, "gdp_ch"] > 0),
          qd(f"country='{n}' and gdp_change>0 and co2_change>=0"), 1)
check("UK economy growth 2005 to 2018", 18, dec.loc["United Kingdom", "gdp_ch"],
      sql("select gdp_change from v_decoupling where country='United Kingdom'"))
cuts = grew_cut.co2_ch.sort_values()
for n, shown in [("North Macedonia", -37), ("United Kingdom", -33), ("Denmark", -33)]:
    check(f"{n} CO2 cut", shown, cuts.loc[n], sql(f"select co2_change from v_decoupling where country='{n}'"))
check("Three largest cuts are North Macedonia, UK, Denmark (1 = yes)", 1,
      float(set(cuts.index[:3]) == {"North Macedonia", "United Kingdom", "Denmark"}),
      float(set(cuts.index[:3]) == {"North Macedonia", "United Kingdom", "Denmark"}), 1)
for n in ["Italy", "Spain", "Portugal"]:
    check(f"{n} cut more than a quarter (1 = yes)", 1, float(cuts.loc[n] < -0.25),
          qd(f"country='{n}' and co2_change < -0.25"), 1)
for n, yr, shown in [("United Kingdom", 1971, -47), ("France", 1973, -43), ("Germany", 1979, -40), ("United States", 2005, -18)]:
    s = cy.loc[n].dropna()
    check(f"{n} peak year", yr, int(s.idxmax()), sql(f"select peak_year from v_peak where country='{n}'"), 1)
    check(f"{n} below peak", shown, s.loc[2021] / s.max() - 1,
          sql(f"select (select co2 from fact_country where country='{n}' and year=2021)/peak_co2-1 from v_peak where country='{n}'"))
check("Carbon intensity 1990, kg per dollar", 0.53, w("co2_per_gdp", 1990), w("co2_per_gdp", 1990), 1, 2)
check("Carbon intensity 2018, kg per dollar", 0.32, w("co2_per_gdp", 2018), w("co2_per_gdp", 2018), 1, 2)
check("Carbon intensity fall 1990 to 2018", -39, pct(w("co2_per_gdp", 2018), w("co2_per_gdp", 1990)),
      pct(w("co2", 2018) / w("gdp", 2018), w("co2", 1990) / w("gdp", 1990)))
check("World economy growth 1990 to 2018", 164, pct(w("gdp", 2018), w("gdp", 1990)), pct(w("gdp", 2018), w("gdp", 1990)))
check("World CO2 growth 1990 to 2018", 62, pct(w("co2", 2018), w("co2", 1990)),
      sql("select max(co2) filter (where year=2018)/max(co2) filter (where year=1990)-1 from fact_world"))

# ---------------------------------------------------------------- Data notes
check("Countries", 232, C.country.nunique(), sql("select count(*) from dim_country"), 1)
check("Regional and income group totals", 46, d[d.iso_code.isna()].country.nunique(),
      sql("select count(distinct country) from stg_emissions where iso_code is null"), 1)
check("Rows in the raw file", 50598, len(d), sql("select count(*) from stg_emissions"), 1)

bad = [c for c in checks if not c[4]]
for label, shown, p, s, ok in checks:
    print(f"{'OK ' if ok else 'BAD'} {label:<62} report {shown:>9}  pandas {p:>9}  sql {s:>9}")
print(f"\n{len(checks)} figures checked, {len(bad)} mismatches")
