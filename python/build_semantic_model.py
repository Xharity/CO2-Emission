"""Write the Power BI semantic model (TMDL) for the CO2 Emissions PBIP project.
Power Query loads the model tables prepared by build_model.py; DAX measures carry every figure on the report."""
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SM = ROOT / "powerbi" / "project" / "CO2Emissions.SemanticModel"
DEF = SM / "definition"
(DEF / "tables").mkdir(parents=True, exist_ok=True)
DATA_FOLDER = r"C:\Users\BUSINESS-ANALSYT\Downloads\CY DATA\CO2 Emission\Project\data\model" + "\\"
_rng = __import__("random").Random(2021)
u = lambda: str(uuid.UUID(int=_rng.getrandbits(128), version=4))  # noqa: E731
exec(open(Path(__file__).with_name("tmdl_helpers.py")).read())


def csv_m(file, types):
    t = ", ".join(f'{{"{c}", {ty}}}' for c, ty in types)
    return f"""
let
    Source = Csv.Document(File.Contents(DataFolder & "{file}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{{t}}}, "en-US")
in
    Typed
"""


N, I, T, L = "type number", "Int64.Type", "type text", "type logical"
TABLES = {
    "World": ("world.csv", [("year", I, "int64", "0"), ("co2_bn", N, "double", "0.0"), ("co2_per_capita", N, "double", "0.0"),
                            ("change", N, "double", "0.0%"), ("co2_per_gdp", N, "double", "0.000")]),
    "Fuel Mix": ("fuel_mix.csv", [("year", I, "int64", "0"), ("fuel", T, "string", None), ("fuel_order", I, "int64", "0"),
                                  ("co2_bn", N, "double", "0.0"), ("share", N, "double", "0%")]),
    "Countries": ("countries.csv", [("country", T, "string", None), ("iso_code", T, "string", None), ("co2_mt", N, "double", "#,0"),
                                    ("share_2021", N, "double", "0%"), ("per_capita", N, "double", "0.0"), ("population_m", N, "double", "#,0"),
                                    ("cumulative_mt", N, "double", "#,0"), ("share_cumulative", N, "double", "0%"), ("co2_2000_mt", N, "double", "#,0"),
                                    ("share_of_growth", N, "double", "0%"), ("peak_year", I, "int64", "0"), ("peak_mt", N, "double", "#,0"),
                                    ("change_from_peak", N, "double", "0%"), ("rank_2021", I, "int64", "0"), ("rank_cumulative", I, "int64", "0"),
                                    ("top10_2021", L, "boolean", None), ("top10_cumulative", L, "boolean", None),
                                    ("large_country", L, "boolean", None), ("rank_per_capita_large", I, "int64", "0")]),
    "Emitters Over Time": ("emitters_over_time.csv", [("country", T, "string", None), ("year", I, "int64", "0"), ("co2_bn", N, "double", "0.0")]),
    "Groups": ("groups.csv", [("group_name", T, "string", None), ("group_type", T, "string", None), ("group_order", I, "int64", "0"),
                              ("co2_mt", N, "double", "#,0"), ("population_m", N, "double", "#,0"), ("per_capita", N, "double", "0.0"),
                              ("share_co2", N, "double", "0%"), ("share_population", N, "double", "0%")]),
    "Growth": ("growth_2000_2021.csv", [("who", T, "string", None), ("sort_order", I, "int64", "0"), ("share_of_growth", N, "double", "0%")]),
    "Decoupling": ("decoupling.csv", [("country", T, "string", None), ("gdp_change", N, "double", "0%"), ("co2_change", N, "double", "0%"),
                                      ("outcome", T, "string", None), ("outcome_order", I, "int64", "0"), ("cut_rank", I, "int64", "0")]),
    "Peaks": ("peaks.csv", [("who", T, "string", None), ("sort_order", I, "int64", "0"), ("peak_year", I, "int64", "0"), ("peak_mt", N, "double", "#,0"),
                            ("co2_2021_mt", N, "double", "#,0"), ("change_from_peak", N, "double", "0%")]),
}
SORT = {("Fuel Mix", "fuel"): "fuel_order", ("Groups", "group_name"): "group_order", ("Growth", "who"): "sort_order",
        ("Decoupling", "outcome"): "outcome_order", ("Peaks", "who"): "sort_order"}
HIDDEN = {"fuel_order", "group_order", "sort_order", "outcome_order"}

MEASURES = {
    "World": [
        measure("World CO2", "CALCULATE ( SUM ( World[co2_bn] ), World[year] = 2021 )", '0.0"bn tonnes"', "Global"),
        measure("CO2 Billion Tonnes", "SUM ( World[co2_bn] )", '0.0', "Global"),
        measure("Change Since 1990", "DIVIDE ( [World CO2], CALCULATE ( SUM ( World[co2_bn] ), World[year] = 1990 ) ) - 1", "+0%;-0%", "Global"),
        measure("World Per Person", "CALCULATE ( SUM ( World[co2_per_capita] ), World[year] = 2021 )", '0.0 "tonnes"', "Global"),
        measure("Yearly Change", "SUM ( World[change] )", "+0.0%;-0.0%", "Global"),
        measure("Change In 2020", "CALCULATE ( [Yearly Change], World[year] = 2020 )", "+0.0%;-0.0%", "Global"),
        measure("CO2 Per GDP", "SUM ( World[co2_per_gdp] )", "0.000", "Economy"),
        measure("CO2 Per GDP Change", "DIVIDE ( CALCULATE ( SUM ( World[co2_per_gdp] ), World[year] = 2018 ), CALCULATE ( SUM ( World[co2_per_gdp] ), World[year] = 1990 ) ) - 1", "+0%;-0%", "Economy")],
    "Fuel Mix": [
        measure("Fuel Share", "SUM ( 'Fuel Mix'[share] )", "0%", "Global"),
        measure("Coal Share 2021", "CALCULATE ( [Fuel Share], 'Fuel Mix'[fuel] = \"Coal\", 'Fuel Mix'[year] = 2021 )", "0%", "Global")],
    "Countries": [
        measure("Countries Reporting", "COUNTROWS ( Countries )", "#,0", "Countries"),
        measure("CO2 Million Tonnes", "SUM ( Countries[co2_mt] )", "#,0", "Countries"),
        measure("Share Of World CO2", "SUM ( Countries[share_2021] )", "0%", "Countries"),
        measure("Share Of Historical CO2", "SUM ( Countries[share_cumulative] )", "0%", "Countries"),
        measure("Per Person", "SUM ( Countries[per_capita] )", "0.0", "Countries"),
        measure("China Share 2021", "CALCULATE ( [Share Of World CO2], Countries[country] = \"China\" )", "0%", "Countries"),
        measure("US Share Of History", "CALCULATE ( [Share Of Historical CO2], Countries[country] = \"United States\" )", "0%", "Countries"),
        measure("Top 10 Share 2021", "CALCULATE ( [Share Of World CO2], Countries[top10_2021] = TRUE () )", "0%", "Countries"),
        measure("India Share 2021", "CALCULATE ( [Share Of World CO2], Countries[country] = \"India\" )", "0%", "Countries"),
        measure("Nigeria Per Person", "CALCULATE ( [Per Person], Countries[country] = \"Nigeria\" )", '0.0 "tonnes"', "Countries")],
    "Emitters Over Time": [measure("Emitter CO2", "SUM ( 'Emitters Over Time'[co2_bn] )", "0.0", "Countries")],
    "Groups": [
        measure("Group Share Of CO2", "SUM ( Groups[share_co2] )", "0%", "Fairness"),
        measure("Group Share Of People", "SUM ( Groups[share_population] )", "0%", "Fairness"),
        measure("Group Per Person", "SUM ( Groups[per_capita] )", "0.0", "Fairness"),
        measure("High Income Per Person", "CALCULATE ( [Group Per Person], Groups[group_name] = \"High income\" )", '0.0 "tonnes"', "Fairness"),
        measure("Low Income Per Person", "CALCULATE ( [Group Per Person], Groups[group_name] = \"Low income\" )", '0.0 "tonnes"', "Fairness")],
    "Growth": [
        measure("Share Of Growth", "SUM ( Growth[share_of_growth] )", "+0%;-0%", "Countries"),
        measure("China Share Of Growth", "CALCULATE ( [Share Of Growth], Growth[who] = \"China\" )", "0%", "Countries")],
    "Decoupling": [
        measure("Countries Compared", "COUNTROWS ( Decoupling )", "#,0", "Economy"),
        measure("Grew And Cut", "CALCULATE ( COUNTROWS ( Decoupling ), Decoupling[outcome] = \"Economy grew, CO2 fell\" )", "#,0", "Economy"),
        measure("Grew Both", "CALCULATE ( COUNTROWS ( Decoupling ), Decoupling[outcome] = \"Economy grew, CO2 rose\" )", "#,0", "Economy"),
        measure("CO2 Change 2005 To 2018", "SUM ( Decoupling[co2_change] )", "+0%;-0%", "Economy")],
    "Peaks": [
        measure("Change From Peak", "SUM ( Peaks[change_from_peak] )", "+0%;-0%", "Economy"),
        measure("UK Change From Peak", "CALCULATE ( [Change From Peak], Peaks[who] = \"United Kingdom\" )", "+0%;-0%", "Economy")],
}

for name, (file, cols_) in TABLES.items():
    cdefs = [col(c, dt, fmt, sort_by=SORT.get((name, c)), hidden=c in HIDDEN) for c, _, dt, fmt in cols_]
    table(name, cdefs, csv_m(file, [(c, ty) for c, ty, _, _ in cols_]), MEASURES.get(name, []))

(DEF / "relationships.tmdl").write_text(f"relationship {u()}\n\tfromColumn: Decoupling.country\n\ttoColumn: Countries.country\n")
(DEF / "expressions.tmdl").write_text(
    f'expression DataFolder = "{DATA_FOLDER}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n'
    f"\tlineageTag: {u()}\n\n\tannotation PBI_ResultType = Text\n")
order = ",".join(f'"{t}"' for t in ["DataFolder", *TABLES])
refs = "".join(f"ref table {chr(39) + t + chr(39) if ' ' in t else t}\n" for t in TABLES)
(DEF / "model.tmdl").write_text(
    "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n"
    "\tdiscourageImplicitMeasures\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
    f"\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n\tannotation PBI_QueryOrder = [{order}]\n\n" + refs)
(DEF / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n")
(SM / "definition.pbism").write_text('{\n  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",\n  "version": "4.2",\n  "settings": {}\n}\n')
(SM / ".platform").write_text('{\n  "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",\n'
                              '  "metadata": {\n    "type": "SemanticModel",\n    "displayName": "CO2Emissions"\n  },\n'
                              f'  "config": {{\n    "version": "2.0",\n    "logicalId": "{u()}"\n  }}\n}}\n')
print("semantic model written:", len(TABLES), "tables,", sum(len(v) for v in MEASURES.values()), "measures")
