"""
Generate the Power BI report (PBIR) for the CO2 Emissions PBIP project.
Design: a mist canvas with a deep evergreen sidebar on the left that names the data set and holds the KPIs,
white chart cards on the right, each with a tinted reading band underneath that opens with the key figure. Evergreen tones carry neutral and falling
emissions, ember red marks rising emissions and the biggest emitters. Text is Aptos.
Run after build_semantic_model.py; validate with: powerbi-report-author validate powerbi/project/CO2Emissions.Report
"""
import json
import shutil
from pathlib import Path

from make_background import draw_background

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "powerbi" / "project" / "CO2Emissions.Report"
DEFN = REP / "definition"
PAGES = DEFN / "pages"
RES = REP / "StaticResources" / "RegisteredResources"
VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
INK, SUB = "#16302F", "#34504D"
EVERGREEN, PINE, SAGE, SIDE_CARD = "#0F3D3E", "#2E6F67", "#9DC3BC", "#1B5253"
EMBER, EMBER_DEEP = "#C8553D", "#8E2F1F"
CARD, BORDER, PAGE_BG = "#FFFFFF", "#B9CBC6", "#E2E9E7"
SAGE_TINT, EMBER_TINT = "#D7E8E3", "#F5E1DA"
PETROL_DEEP, ORANGE, PETROL_SOFT = EVERGREEN, EMBER, PINE
FONT = "Aptos, 'Segoe UI', sans-serif"
W, H = 1600, 1000
THEME = "CarbonEvergreenClear.json"
DATASET = "CO2 Emissions"
SCOPE = "232 countries, 1750 to 2021"
MX, MW = 372, 1196  # main area left edge and width, right of the sidebar


def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(hexv):
    return {"solid": {"color": lit(hexv)}}


def props(**kw):
    return [{"properties": dict(kw)}]


def col(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def mea(entity, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def proj(field):
    kind = "Column" if "Column" in field else "Measure"
    e, p = field[kind]["Expression"]["SourceRef"]["Entity"], field[kind]["Property"]
    return {"field": field, "queryRef": f"{e}.{p}", "nativeQueryRef": p}


def bool_filter(entity, prop, value):
    return {"name": "f", "field": col(entity, prop), "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": "d", "Entity": entity, "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}],
                                                        "Values": [[lit(value)["expr"]]]}}}]}}


def resource(name):
    return {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": name}}}


def scope(entity, column, value):
    v = f"{value}L" if isinstance(value, int) else "'" + str(value).replace("'", "''") + "'"
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0,
                                                 "Left": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": column}},
                                                 "Right": {"Literal": {"Value": v}}}}}]}


NO_CHROME = {"title": props(show=lit(False)), "background": props(show=lit(False)), "border": props(show=lit(False)),
             "dropShadow": props(show=lit(False)), "padding": props(top=lit(0.0), bottom=lit(0.0), left=lit(0.0), right=lit(0.0))}


class Page:
    def __init__(self, name, display):
        self.id, self.display, self.visuals, self.z, self.nf, self.accents = name, display, [], 0, 0, []

    def add(self, vtype, x, y, w, h, visual):
        self.z += 1000
        vid = f"{self.id[:12]}v{self.z // 1000:03d}"
        visual["visualType"] = vtype
        self.visuals.append({"$schema": VC_SCHEMA, "name": vid,
                             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
                             "visual": visual})
        return self.visuals[-1]

    def shape(self, x, y, w, h, fill, radius=0.0):
        return self.add("shape", x, y, w, h, {
            "objects": {"shape": props(tileShape=lit("rectangle")),
                        "fill": [{"properties": {"fillColor": color(fill), "transparency": lit(0.0)}, "selector": {"id": "default"}}],
                        "outline": props(show=lit(False))},
            "visualContainerObjects": {"title": props(show=lit(False)), "background": props(show=lit(False)),
                                       "border": props(show=lit(False)), "dropShadow": props(show=lit(False))}})

    def text(self, x, y, w, h, paragraphs, card=None, flat=False):
        """paragraphs: list of lists of (text, size, bold, colour). card: background colour for a boxed text."""
        paras = [{"textRuns": [{"value": t, "textStyle": {"fontSize": f"{s}pt", "fontWeight": "bold" if b else "normal",
                                                          "color": c, "fontFamily": FONT}} for t, s, b, c in runs]}
                 for runs in paragraphs]
        vco = {"background": props(show=lit(False)), "border": props(show=lit(False)), "dropShadow": props(show=lit(False)),
               "padding": props(top=lit(2.0), bottom=lit(2.0), left=lit(4.0), right=lit(4.0))}
        if card:
            # White boxes are see through: they sit on the page background with only an outline.
            vco["background"] = (props(show=lit(False)) if card == CARD
                                 else props(show=lit(True), color=color(card), transparency=lit(0.0)))
            vco["border"] = props(show=lit(True), color=color(BORDER), radius=lit(12.0), width=lit(1.0))
            vco["dropShadow"] = props(show=lit(False))
            vco["padding"] = props(top=lit(10.0), bottom=lit(8.0), left=lit(22.0), right=lit(16.0))
            if flat:
                vco["border"] = props(show=lit(False))
                vco["dropShadow"] = props(show=lit(False))
                vco["padding"] = props(top=lit(12.0), bottom=lit(10.0), left=lit(20.0), right=lit(18.0))
        return self.add("textbox", x, y, w, h, {"objects": {"general": props(paragraphs=paras)}, "visualContainerObjects": vco})

    def note(self, x, y, w, h, lead, rest, alert=False):
        """The reading under a chart: a tinted band joined to the chart card, opening with the key figure in colour."""
        return self.text(x, y, w, h, [[(lead, 17, True, EMBER_DEEP if alert else EVERGREEN), (rest, 15, True, INK)]],
                         card=EMBER_TINT if alert else SAGE_TINT, flat=True)

    def chart(self, vtype, x, y, w, h, title, subtitle, query, objects=None, filters=None, sort=None):
        vis = {"query": {"queryState": query},
               "objects": objects or {},
               "visualContainerObjects": {
                   "title": props(show=lit(True), text=lit(title), fontSize=lit(17.0), bold=lit(True), fontColor=color(INK),
                                  fontFamily=lit(FONT)),
                   "subTitle": props(show=lit(True), text=lit(subtitle), fontSize=lit(12.0), fontColor=color(SUB),
                                     fontFamily=lit(FONT))}}
        if sort:
            vis["query"]["sortDefinition"] = sort
        v = self.add(vtype, x, y, w, h, vis)
        if filters:
            for f in filters:
                self.nf += 1
                f["name"] = f"{self.id[:12]}f{self.nf:03d}"
            v["filterConfig"] = {"filters": filters}
        return v

    def image(self, x, y, w, h, name, title=None):
        vco = dict(NO_CHROME)
        if title:
            vco = {"title": props(show=lit(True), text=lit(title), fontSize=lit(16.0), bold=lit(True), fontColor=color(INK), fontFamily=lit(FONT)),
                   "background": props(show=lit(False))}
        return self.add("image", x, y, w, h, {
            "objects": {"general": props(imageUrl=resource(name)), "imageScaling": props(imageScalingType=lit("Fit"))},
            "visualContainerObjects": vco})

    def write(self):
        d = PAGES / self.id
        if d.exists():
            shutil.rmtree(d)
        (d / "visuals").mkdir(parents=True)
        bg = f"bg_{self.id}.png"
        page = {"$schema": PAGE_SCHEMA, "name": self.id, "displayName": self.display, "displayOption": "FitToPage",
                "height": H, "width": W,
                "objects": {"background": props(image={"image": {"name": lit(bg), "url": resource(bg), "scaling": lit("Fit")}},
                                                transparency=lit(0.0)),
                            "outspace": props(color=color(PAGE_BG))}}
        (d / "page.json").write_text(json.dumps(page, indent=2))
        for v in self.visuals:
            (d / "visuals" / v["name"]).mkdir()
            (d / "visuals" / v["name"] / "visual.json").write_text(json.dumps(v, indent=2))


def labels(size=12.0, colour=INK):
    return {"labels": props(show=lit(True), fontSize=lit(size), color=color(colour), bold=lit(True), fontFamily=lit(FONT))}


SIDE_TEXT, SIDE_SOFT = "#FFFFFF", "#CFE3DF"


def sidebar(pg, section, kpis, header=None):
    """Evergreen sidebar: data set name, scope, page name, stacked KPI cards and the author."""
    pg.text(26, 22, 300, 54, [[(DATASET, 24, True, SIDE_TEXT)]])
    pg.text(26, 74, 300, 30, [[(SCOPE, 12, False, SIDE_SOFT)]])
    pg.text(26, 104, 300, 30, [[(section, 13, True, SAGE)]])
    top = 146
    if header:
        pg.text(26, 146, 300, 34, [[(header, 13, True, SIDE_TEXT)]])
        top = 188
    for i, (entity, m, label) in enumerate(kpis):
        kpi_card(pg, 24, top + i * 146, 292, 132, entity, m, label)
    pg.text(26, 906, 300, 60, [[("Prepared by ", 12, False, SIDE_SOFT), ("Charity Umoh", 12, True, SIDE_TEXT)],
                               [("Business Analyst, Business Intelligence", 12, False, SIDE_SOFT)]])


def headline(pg, title, lede):
    pg.text(MX, 24, MW, 44, [[(title, 22, True, INK)]])
    if lede:
        pg.text(MX, 64, MW, 92, [[(lede, 14, False, SUB)]])


def kpi_card(pg, x, y, w, h, entity, measure, label):
    pg.add("cardVisual", x, y, w, h, {
        "query": {"queryState": {"Data": {"projections": [proj(mea(entity, measure))]}}},
        "objects": {
            "value": [{"properties": {"fontSize": lit(26.0), "bold": lit(True), "labelDisplayUnits": {"expr": {"Literal": {"Value": "1D"}}},
                                      "fontColor": color(SIDE_TEXT), "fontFamily": lit(FONT)}, "selector": {"id": "default"}}],
            "label": [{"properties": {"fontSize": lit(13.0), "bold": lit(True), "fontColor": color(SIDE_SOFT), "textWrap": lit(True),
                                      "fontFamily": lit(FONT)}, "selector": {"id": "default"}},
                      {"properties": {"text": lit(label)}, "selector": {"metadata": f"{entity}.{measure}"}}],
            "accentBar": [{"properties": {"show": lit(True), "color": color(EMBER), "position": lit("Left"), "width": lit(5)},
                           "selector": {"id": "default"}}],
            "fillCustom": [{"properties": {"show": lit(True), "fillColor": color(SIDE_CARD), "transparency": lit(0.0)},
                            "selector": {"id": "default"}}],
            "shapeCustomRectangle": [{"properties": {"tileShape": lit("rectangleRoundedByPixel"), "rectangleRoundedCurve": lit(10)}}]},
        "visualContainerObjects": NO_CHROME})


asc = lambda field: {"field": field, "direction": "Ascending"}  # noqa: E731
desc = lambda field: {"field": field, "direction": "Descending"}  # noqa: E731


def axis_objs(fill=PINE, value_axis=False, start=None, gridlines=False):
    o = labels(12.0)
    o["dataPoint"] = [{"properties": {"fill": color(fill)}}]
    va = {"show": lit(value_axis), "fontSize": lit(12.0), "labelColor": color(INK), "fontFamily": lit(FONT), "gridlineShow": lit(gridlines)}
    if start is not None:
        va["start"] = lit(start)
    o["valueAxis"] = [{"properties": va}]
    o["categoryAxis"] = props(fontSize=lit(12.0), labelColor=color(INK), fontFamily=lit(FONT), gridlineShow=lit(False),
                             preferredCategoryWidth=lit(14.0))
    return o


def paint(objs, entity, column, mapping):
    for value, c in mapping.items():
        objs["dataPoint"].append({"properties": {"fill": color(c)}, "selector": scope(entity, column, value)})
    return objs


def series_colours(objs, mapping):
    """mapping of 'Table.Measure' to colour, for charts with several measures."""
    for meta, c in mapping.items():
        objs["dataPoint"].append({"properties": {"fill": color(c)}, "selector": {"metadata": meta}})
    objs["legend"] = props(show=lit(True), position=lit("Top"), labelColor=color(INK), fontSize=lit(12.0), fontFamily=lit(FONT))
    return objs


def named(field, name):
    p = proj(field)
    p["displayName"] = name
    return p


def in_filter(entity, prop, values):
    f = bool_filter(entity, prop, values[0])
    f["filter"]["Where"][0]["Condition"]["In"]["Values"] = [[lit(v)["expr"]] for v in values]
    return f


def range_filter(entity, prop, lo, hi):
    return in_filter(entity, prop, list(range(lo, hi + 1)))


def cat(entity, column):
    return {"Category": {"projections": [dict(proj(col(entity, column)), active=True)]}}


LW, RW, RX = 590, 590, MX + 606  # two column grid in the main area
TOP_Y, CH, NH, BOT_Y = 162, 258, 128, 560  # chart height, note height; each note sits right under its chart
TB_Y, BB_Y = TOP_Y + CH, BOT_Y + CH
TOP_H = BOT_H = CH

# ================================================================ Page 1  Global emissions
p1 = Page("globalemiss001", "Global emissions")
sidebar(p1, "Global emissions", [
    ("World", "World CO2", "2021 emissions"),
    ("World", "Change Since 1990", "Change vs. 1990"),
    ("World", "World Per Person", "CO₂ per person"),
    ("Fuel Mix", "Coal Share 2021", "Coal share"),
    ("World", "Change In 2020", "2020 change")])
headline(p1, "Global CO₂ emissions rebounded above 2019 levels",
         "Global emissions from fossil fuels and industry reached 37.1 billion tonnes in 2021, up 63% from 1990. Emissions fell 4.9% in 2020, then rose 5.3% in 2021, taking them slightly above the 2019 level. Coal remained the largest source, accounting for 40% of emissions.")
trend = axis_objs(value_axis=True, gridlines=True)
trend.pop("labels")
trend["lineStyles"] = props(strokeWidth=lit(3))
trend["dataPoint"].append({"properties": {"fill": color(EMBER)}, "selector": {"metadata": "World.CO2 Billion Tonnes"}})
p1.chart("areaChart", MX, TOP_Y, MW, TOP_H, "Annual emissions rose from about 2 billion tonnes in 1900 to 37.1 billion in 2021",
         "World CO2 emissions each year, billion tonnes, 1850 to 2021",
         {**cat("World", "year"), "Y": {"projections": [proj(mea("World", "CO2 Billion Tonnes"))]}}, objects=trend,
         sort={"sort": [asc(col("World", "year"))], "isDefaultSort": False})
p1.note(MX, TB_Y, MW, NH, "More than half", " of the cumulative emissions recorded from 1750 to 2021 came after 1990.", alert=True)
fuel = series_colours(axis_objs(), {})
fuel["labels"] = labels(10.0)["labels"]
fuel["dataPoint"] += [{"properties": {"fill": color(SAGE)}, "selector": scope("Fuel Mix", "year", 1990)},
                      {"properties": {"fill": color(EVERGREEN)}, "selector": scope("Fuel Mix", "year", 2021)}]
p1.chart("clusteredColumnChart", MX, BOT_Y, LW, BOT_H, "Coal and gas gained share while oil's share declined",
         "Share of world CO2 by source, 1990 and 2021",
         {**cat("Fuel Mix", "fuel"), "Y": {"projections": [proj(mea("Fuel Mix", "Fuel Share"))]},
          "Series": {"projections": [proj(col("Fuel Mix", "year"))]}}, objects=fuel,
         sort={"sort": [asc(col("Fuel Mix", "fuel"))], "isDefaultSort": False})
p1.note(MX, BB_Y, LW, NH, "Coal rose from 38% to 40% and gas from 17% to 21%.", " Oil fell from 41% to 32%. Together, the three fuels accounted for 94% of 2021 emissions.")
chg = paint(axis_objs(fill=EMBER), "World", "year", {2015: PINE, 2016: PINE, 2020: EVERGREEN})
p1.chart("clusteredColumnChart", RX, BOT_Y, RW, BOT_H, "The 2021 rebound erased the previous year's decline",
         "Change in world CO2 from the year before, 2010 to 2021",
         {**cat("World", "year"), "Y": {"projections": [proj(mea("World", "Yearly Change"))]}}, objects=chg,
         filters=[range_filter("World", "year", 2010, 2021)], sort={"sort": [asc(col("World", "year"))], "isDefaultSort": False})
p1.note(RX, BB_Y, RW, NH, "The 4.9% fall in 2020 lasted one year.", " By 2021, emissions were already back above the 2019 level.", alert=True)

# ================================================================ Page 2  Who emits
p2 = Page("whoemits00002", "Who emits")
sidebar(p2, "Who emits", [
    ("Countries", "China Share 2021", "China, 2021 share"),
    ("Countries", "US Share Of History", "US, cumulative share"),
    ("Growth", "China Share Of Growth", "China's share of growth"),
    ("Countries", "Top 10 Share 2021", "Top 10 share, 2021"),
    ("Countries", "India Share 2021", "India, 2021 share")])
headline(p2, "China led annual emissions in 2021. The US led cumulative emissions.",
         "China accounted for 31% of global CO₂ emissions in 2021 and 67% of the net increase from 2000 to 2021. The United States accounted for 24% of cumulative emissions from 1750 to 2021, the largest share over that period. The annual figures show where emissions were concentrated in 2021. The cumulative figures show how much each country contributed over time.")
top = paint(axis_objs(fill=PINE), "Countries", "country", {"China": EMBER})
p2.chart("clusteredBarChart", MX, TOP_Y, LW, TOP_H, "China accounted for 31% of global emissions in 2021", "Top 5 annual emitters, 2021, share of world CO₂",
         {**cat("Countries", "country"), "Y": {"projections": [proj(mea("Countries", "Share Of World CO2"))]}}, objects=top,
         filters=[range_filter("Countries", "rank_2021", 1, 5)], sort={"sort": [desc(mea("Countries", "Share Of World CO2"))], "isDefaultSort": False})
p2.note(MX, TB_Y, LW, NH, "The United States followed at 13% and India at 7%.", " Russia followed at 5% and Japan at 3%.", alert=True)
hist = paint(axis_objs(fill=PINE), "Countries", "country", {"United States": EMBER})
p2.chart("clusteredBarChart", RX, TOP_Y, RW, TOP_H, "The United States accounted for nearly a quarter of cumulative emissions",
         "Top 5 cumulative emitters, 1750 to 2021, share of all CO₂",
         {**cat("Countries", "country"), "Y": {"projections": [proj(mea("Countries", "Share Of Historical CO2"))]}}, objects=hist,
         filters=[range_filter("Countries", "rank_cumulative", 1, 5)],
         sort={"sort": [desc(mea("Countries", "Share Of Historical CO2"))], "isDefaultSort": False})
p2.note(RX, TB_Y, RW, NH, "China followed at 14% and Russia at 7%.", " Germany and the United Kingdom each accounted for about 5%.")
lines = axis_objs(value_axis=True, gridlines=True)
lines.pop("labels")
lines["lineStyles"] = props(strokeWidth=lit(3))
lines["dataPoint"] += [{"properties": {"fill": color(c)}, "selector": scope("Emitters Over Time", "country", n)}
                       for n, c in [("China", EMBER), ("United States", EVERGREEN), ("European Union (27)", PINE), ("India", SAGE)]]
lines["legend"] = props(show=lit(True), position=lit("Top"), labelColor=color(INK), fontSize=lit(12.0), fontFamily=lit(FONT))
p2.chart("lineChart", MX, BOT_Y, LW, BOT_H, "China's annual emissions more than tripled from 2000 to 2021",
         "CO2 each year, billion tonnes, 1950 to 2021",
         {**cat("Emitters Over Time", "year"), "Y": {"projections": [proj(mea("Emitters Over Time", "Emitter CO2"))]},
          "Series": {"projections": [proj(col("Emitters Over Time", "country"))]}}, objects=lines,
         filters=[in_filter("Emitters Over Time", "country", ["China", "United States", "European Union (27)", "India"])],
         sort={"sort": [asc(col("Emitters Over Time", "year"))], "isDefaultSort": False})
p2.note(MX, BB_Y, LW, NH, "From 3.6 to 11.5 billion tonnes.", " US emissions peaked at 6.1 billion tonnes in 2005 and fell to 5.0 billion by 2021.")
grow = paint(axis_objs(fill=EMBER), "Growth", "who", {"European Union": PINE, "United States": PINE, "China": EMBER_DEEP})
p2.chart("clusteredBarChart", RX, BOT_Y, RW, BOT_H, "China accounted for two thirds of the net global increase",
         "Share of the 11.7 billion tonne rise in world CO2, 2000 to 2021",
         {**cat("Growth", "who"), "Y": {"projections": [proj(mea("Growth", "Share Of Growth"))]}}, objects=grow,
         sort={"sort": [asc(col("Growth", "who"))], "isDefaultSort": False})
p2.note(RX, BB_Y, RW, NH, "World emissions rose 11.7 billion tonnes from 2000 to 2021.", " India added 15% of that rise. Cuts in the US and EU offset 16%.", alert=True)

# ================================================================ Page 3  Emissions per person
p3 = Page("perperson0003", "Emissions per person")
sidebar(p3, "Emissions per person", [
    ("World", "World Per Person", "Global"),
    ("Groups", "High Income Per Person", "High income"),
    ("Groups", "Low Income Per Person", "Low income"),
    ("Countries", "Nigeria Per Person", "Nigeria")], header="Tonnes of CO₂ per person, 2021")
headline(p3, "High income countries emitted more than twice the global average per person",
         "In 2021, high income countries accounted for 15% of the world's population and 34% of its CO₂ emissions. They emitted 10.1 tonnes per person, compared with 4.7 tonnes globally and 0.3 tonnes in low income countries. Nigeria averaged 0.6 tonnes per person.")
share_cols = series_colours(axis_objs(), {"Groups.Group Share Of CO2": EMBER, "Groups.Group Share Of People": SAGE})
grp_q = lambda: {**cat("Groups", "group_name"), "Y": {"projections": [  # noqa: E731
    named(mea("Groups", "Group Share Of CO2"), "Share of CO2"), named(mea("Groups", "Group Share Of People"), "Share of people")]}}
p3.chart("clusteredColumnChart", MX, TOP_Y, LW, TOP_H, "High income countries produced about a third of global emissions",
         "Share of world CO2 and of world population by income group, 2021", grp_q(), objects=share_cols,
         filters=[in_filter("Groups", "group_type", ["Income group"])], sort={"sort": [asc(col("Groups", "group_name"))], "isDefaultSort": False})
p3.note(MX, TB_Y, LW, NH, "Lower middle income countries", " accounted for 43% of the world's population and 17% of emissions.", alert=True)
pp = paint(axis_objs(fill=PINE), "Groups", "group_name", {"High income": EMBER, "Low income": SAGE})
p3.chart("clusteredColumnChart", RX, TOP_Y, RW, TOP_H, "Emissions per person rose across each income group",
         "Tonnes of CO2 per person by income group, 2021",
         {**cat("Groups", "group_name"), "Y": {"projections": [proj(mea("Groups", "Group Per Person"))]}}, objects=pp,
         filters=[in_filter("Groups", "group_type", ["Income group"])], sort={"sort": [asc(col("Groups", "group_name"))], "isDefaultSort": False})
p3.note(RX, TB_Y, RW, NH, "0.3 tonnes in low income countries,", " 1.8 in lower middle income, 6.7 in upper middle income and 10.1 in high income countries.")
cont = series_colours(axis_objs(), {"Groups.Group Share Of CO2": EMBER, "Groups.Group Share Of People": SAGE})
p3.chart("clusteredColumnChart", MX, BOT_Y, LW, BOT_H, "Africa accounted for 18% of the world's population and 4% of emissions",
         "Share of world CO2 and of world population by continent, 2021", grp_q(), objects=cont,
         filters=[in_filter("Groups", "group_type", ["Continent"])], sort={"sort": [asc(col("Groups", "group_name"))], "isDefaultSort": False})
p3.note(MX, BB_Y, LW, NH, "North America: 8% of the population and 17% of emissions.", " Asia's shares were nearly equal at 59% of population and 58% of emissions.")
pc = paint(axis_objs(fill=PINE), "Countries", "country", {"Saudi Arabia": EMBER})
p3.chart("clusteredBarChart", RX, BOT_Y, RW, BOT_H, "Saudi Arabia led per person emissions among countries of 10 million people or more",
         "Top five countries with at least 10 million people, 2021, tonnes per person",
         {**cat("Countries", "country"), "Y": {"projections": [proj(mea("Countries", "Per Person"))]}}, objects=pc,
         filters=[range_filter("Countries", "rank_per_capita_large", 1, 5)],
         sort={"sort": [desc(mea("Countries", "Per Person"))], "isDefaultSort": False})
p3.note(RX, BB_Y, RW, NH, "18.7 tonnes per person,", " followed by Australia at 15.1 and the United States at 14.9. Nigeria's 0.6 tonnes was well below the global average of 4.7.", alert=True)

# ================================================================ Page 4  Growing without more emissions
p4 = Page("decoupling004", "Growth and emissions")
sidebar(p4, "Growth and emissions", [
    ("Decoupling", "Countries Compared", "Countries compared"),
    ("Decoupling", "Grew And Cut", "GDP up, CO₂ down"),
    ("Decoupling", "Grew Both", "GDP up, CO₂ up"),
    ("Peaks", "UK Change From Peak", "UK vs. peak"),
    ("World", "CO2 Per GDP Change", "CO₂ per dollar of GDP, 1990 to 2018")])
headline(p4, "35 of 95 large emitters grew their economies while cutting CO₂",
         "Of the 95 countries that emitted at least 10 million tonnes in 2005, 35 grew their economies while reducing emissions through 2018. The United Kingdom cut emissions by 33% while GDP grew 18%. Globally, emissions per dollar of GDP fell 39% from 1990 to 2018, while total emissions still rose 62%.")
out = paint(axis_objs(fill=PINE), "Decoupling", "outcome", {"Economy grew, CO2 rose": EMBER, "Economy shrank, CO2 fell": SAGE,
                                                             "Economy grew, CO2 fell": EVERGREEN})
p4.chart("clusteredColumnChart", MX, TOP_Y, LW, TOP_H, "Most countries in the comparison still increased emissions as they grew",
         "Countries that emitted 10 million tonnes or more in 2005, by change to 2018",
         {**cat("Decoupling", "outcome"), "Y": {"projections": [proj(mea("Decoupling", "Countries Compared"))]}}, objects=out,
         sort={"sort": [asc(col("Decoupling", "outcome"))], "isDefaultSort": False})
p4.note(MX, TB_Y, LW, NH, "GDP and emissions rose together in 55 countries.", " In 35, GDP grew and emissions fell. Both declined in the remaining five.", alert=True)
cuts = paint(axis_objs(fill=PINE), "Decoupling", "country", {"United Kingdom": EVERGREEN})
p4.chart("clusteredBarChart", RX, TOP_Y, RW, TOP_H, "North Macedonia, the UK and Denmark made the largest cuts among growing economies",
         "Five largest CO₂ cuts, 2005 to 2018, economies that grew",
         {**cat("Decoupling", "country"), "Y": {"projections": [proj(mea("Decoupling", "CO2 Change 2005 To 2018"))]}}, objects=cuts,
         filters=[range_filter("Decoupling", "cut_rank", 1, 5)],
         sort={"sort": [asc(mea("Decoupling", "CO2 Change 2005 To 2018"))], "isDefaultSort": False})
p4.note(RX, TB_Y, RW, NH, "North Macedonia cut emissions by 37%,", " while the UK and Denmark each cut theirs by 33%.")
pk = paint(axis_objs(fill=PINE), "Peaks", "who", {"United Kingdom": EVERGREEN})
p4.chart("clusteredBarChart", MX, BOT_Y, LW, BOT_H, "The UK was 47% below its historical peak by 2021",
         "Change in CO2 from each economy's peak year to 2021",
         {**cat("Peaks", "who"), "Y": {"projections": [proj(mea("Peaks", "Change From Peak"))]}}, objects=pk,
         sort={"sort": [asc(mea("Peaks", "Change From Peak"))], "isDefaultSort": False})
p4.note(MX, BB_Y, LW, NH, "France was 43% below its peak,", " Germany 40% below and the United States 18% below. Each comparison uses that economy's own peak year.")
gdp = axis_objs(value_axis=True, gridlines=True)
gdp.pop("labels")
gdp["lineStyles"] = props(strokeWidth=lit(3))
gdp["dataPoint"].append({"properties": {"fill": color(EVERGREEN)}, "selector": {"metadata": "World.CO2 Per GDP"}})
p4.chart("lineChart", RX, BOT_Y, RW, BOT_H, "Less CO₂ per dollar of GDP, but more CO₂ overall",
         "World CO2 per dollar of GDP, kg, 1990 to 2018",
         {**cat("World", "year"), "Y": {"projections": [proj(mea("World", "CO2 Per GDP"))]}}, objects=gdp,
         filters=[range_filter("World", "year", 1990, 2018)], sort={"sort": [asc(col("World", "year"))], "isDefaultSort": False})
p4.note(RX, BB_Y, RW, NH, "Emissions intensity fell from 0.53 to 0.32 kg per dollar of GDP from 1990 to 2018.", " Over the same period, GDP grew 164% and total CO₂ rose 62%.", alert=True)

# ================================================================ Page 5  Findings
p5 = Page("findingsact05", "Findings and actions")
sidebar(p5, "Findings and proposed actions", [
    ("World", "World CO2", "2021 emissions"),
    ("Countries", "China Share 2021", "China, 2021 share"),
    ("Groups", "High Income Per Person", "High income, per person"),
    ("Decoupling", "Grew And Cut", "GDP up, CO₂ down"),
    ("Fuel Mix", "Coal Share 2021", "Coal share")])
headline(p5, "Track whether emissions cuts hold over time", "")
rows = [
    ("2021 emissions exceeded the 2019 level.",
     "Track annual emissions against a fixed baseline to see whether cuts hold over several years."),
    ("Coal accounted for 40% of 2021 emissions.",
     "Track coal emissions by country in tonnes and as a share of total emissions."),
    ("China led annual emissions in 2021. The US led cumulative emissions.",
     "Show annual, cumulative and per person emissions together in country comparisons."),
    ("High income countries averaged 10.1 tonnes per person, versus 4.7 globally.",
     "Include per person emissions alongside regional totals."),
    ("35 of 95 large emitters cut CO₂ while GDP grew.",
     "Compare fuel shifts in the UK and Denmark. Extend the GDP analysis beyond 2018 when comparable figures are available.")]
DX, DW = MX, 540
PX, PW = DX + DW + 16, MX + MW - (DX + DW + 16)
p5.text(DX, 70, DW, 36, [[("Finding", 15, True, SUB)]])
p5.text(PX, 70, PW, 36, [[("Proposed action", 15, True, EMBER_DEEP)]])
y = 108
for shows, act in rows:
    p5.text(DX, y, DW, 112, [[(shows, 15, True, INK)]], card=CARD)
    p5.text(PX, y, PW, 112, [[(act, 15, True, INK)]], card=SAGE_TINT, flat=True)
    y += 124
half = (MW - 16) // 2
p5.text(MX, y + 4, half, 220, [[("How I built it", 19, True, EVERGREEN)],
                               [("I used Python to separate country records from regional and income group totals, then prepared tables for global trends, "
                                 "country comparisons, fuel sources and GDP. I loaded them into Power BI with Power Query, built the measures in DAX "
                                 "and checked the reported figures against Python and SQL.",
                                 14, False, INK)]], card=CARD)
p5.text(MX + half + 16, y + 4, half, 220, [[("Reporting note", 19, True, EVERGREEN)],
                                           [("CO₂ covers fossil fuels and industry and excludes land use change. The world total includes international shipping "
                                             "and aviation. GDP is measured in 2011 international dollars, and the GDP comparisons end in 2018.", 14, False, INK)]], card=CARD)

# ================================================================ Theme, report.json, pages.json
PAGES.mkdir(parents=True, exist_ok=True)
for old in PAGES.iterdir():
    if old.is_dir():
        shutil.rmtree(old)
ALL = (p1, p2, p3, p4, p5)
for pg in ALL:
    pg.write()
(PAGES / "pages.json").write_text(json.dumps({
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
    "pageOrder": [p.id for p in ALL], "activePageName": p1.id}, indent=2))
RES.mkdir(parents=True, exist_ok=True)
for f in RES.iterdir():
    f.unlink()
theme = {
    "name": THEME,
    "dataColors": [PINE, EMBER, SAGE, EVERGREEN, EMBER_DEEP, "#6E9E97"],
    "background": CARD, "foreground": INK, "tableAccent": EMBER,
    "textClasses": {"label": {"fontFace": FONT, "color": INK, "fontSize": 12},
                    "title": {"fontFace": FONT, "color": INK, "fontSize": 16},
                    "callout": {"fontFace": FONT, "color": INK, "fontSize": 24}},
    "visualStyles": {"*": {"*": {
        "background": [{"show": False}],
        "border": [{"show": True, "color": {"solid": {"color": BORDER}}, "radius": 12, "width": 1}],
        "dropShadow": [{"show": False}],
        "visualHeader": [{"show": False}],
        "padding": [{"top": 12, "bottom": 8, "left": 14, "right": 14}],
        "valueAxis": [{"gridlineColor": {"solid": {"color": "#C9D7D3"}}, "labelColor": {"solid": {"color": INK}}}],
        "categoryAxis": [{"labelColor": {"solid": {"color": INK}}}]}}},
}
(RES / THEME).write_text(json.dumps(theme, indent=2))
for pg in ALL:
    draw_background(RES / f"bg_{pg.id}.png", pg.accents)
rep = json.loads((DEFN / "report.json").read_text())
rep["themeCollection"]["customTheme"] = {"name": THEME, "reportVersionAtImport": rep["themeCollection"]["baseTheme"]["reportVersionAtImport"],
                                         "type": "RegisteredResources"}
rep["resourcePackages"] = [p for p in rep["resourcePackages"] if p["name"] != "RegisteredResources"] + [{
    "name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": THEME, "path": THEME, "type": "CustomTheme"}]
             + [{"name": f"bg_{pg.id}.png", "path": f"bg_{pg.id}.png", "type": "Image"} for pg in ALL]}]
(DEFN / "report.json").write_text(json.dumps(rep, indent=2))
print("report written")
