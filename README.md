# CO2 Emissions Analysis

## Project Overview

The objective of this project is to analyse global carbon dioxide (CO2) emissions from fossil fuels and industry and find out where emissions come from, how they have changed over time and whether economies can grow while cutting emissions. I wanted to answer five things: how emissions have moved since 1750, which countries emit the most each year and over time, how emissions per person differ between rich and poor countries, which economies grew while cutting CO2, and what should be tracked next.

The data covers 232 countries and 46 regional and income group totals from 1750 to 2021, in 50,598 yearly records with 79 columns.

![Dashboard](images/report_page1.png)

## Scope of the Project

### Data Collection

The dataset is one CSV file with one row for each country or region and year: CO2 emissions in million tonnes, emissions by fuel (coal, oil, gas, cement, flaring and other industry), cumulative emissions, emissions per person, population and GDP. A data dictionary describes all 79 columns.

### Tools and Technologies

Data Source: CSV file of yearly emissions with its data dictionary

ETL Tools: Power Query, SQL (DuckDB) and Python for data preparation

Data Modelling: a country table (Countries) linked to a growth and emissions table (Decoupling), with separate tables for the world total by year (World), the fuel mix (Fuel Mix), the largest emitters over time (Emitters Over Time), income groups and continents (Groups), each country's share of growth since 2000 (Growth) and each economy's fall from its peak year (Peaks)

Visualization Tool: Power BI project (PBIP)

### Data Cleaning and Transformation

1. Separated the 232 countries, which have an ISO country code, from the 46 regional and income group totals, which do not. This stops any emissions being counted twice.
2. Took the World row as the global total for every year. It includes international shipping and aviation, which no single country reports.
3. Converted emissions from million tonnes to billion tonnes for the global figures.
4. Calculated the share of each fuel in world emissions for 1990 and 2021.
5. Calculated each country's share of world emissions in 2021 and its share of all emissions from 1750 to 2021, then ranked countries on both.
6. Calculated each country's share of the 11.7 billion tonne rise in world emissions from 2000 to 2021. The European Union is shown as one group so its members are not listed one by one.
7. Ranked emissions per person only for countries with at least 10 million people, so very small countries do not top the list.
8. Built the income group and continent table from the group totals for 2021, with each group's share of world emissions and of world population.
9. Compared GDP and emissions from 2005 to 2018 for the 95 countries that emitted at least 10 million tonnes in 2005. GDP figures end in 2018, so the comparison stops there. Each country was placed in one of four groups: economy grew and CO2 fell, economy grew and CO2 rose, economy shrank and CO2 fell, or economy shrank and CO2 rose.
10. Found the peak year for six long industrialised economies and measured how far 2021 emissions sat below that peak.
11. Ran five data quality checks that must pass before the report is built: no duplicate country and year rows, no negative CO2 values, a World total for every year from 1850 to 2021, countries plus international transport within 0.1% of the World total in 2021, and the fuel split adding up to the World total in 2021.
12. Three things are flagged for the reader: the 46 regional and income group rows kept out of the country tables, 14 countries with no CO2 figure for 2021, and GDP figures ending in 2018.

### Analysis Areas

How have global emissions changed since 1750, and what happened in 2020 and 2021?

Which fuels produce the most CO2, and how has the mix changed since 1990?

Which countries emit the most each year, and which have emitted the most over time?

Which countries drove the rise in emissions from 2000 to 2021?

How do emissions per person differ by income group, continent and country?

Which economies grew while cutting emissions, and how far have the older industrial economies fallen from their peaks?

Is the world producing less CO2 for each dollar of GDP?

### Key Metrics

World CO2 emissions, in billion tonnes

Change in emissions since 1990 and from one year to the next

Share of world emissions by fuel

Share of world emissions in 2021 and share of all emissions since 1750, by country

Share of the rise in emissions from 2000 to 2021

CO2 per person, by country, income group and continent

Change in CO2 from 2005 to 2018 for economies that grew

Change from each economy's peak year to 2021

CO2 per dollar of GDP

### Power BI Features I Used

Power Query: one DataFolder parameter loads the eight model tables, so the report refreshes from any computer.

Data Modelling: Decoupling links to Countries on the country name, so the growth and emissions comparison can use each country's details. The other tables stand alone because each one answers its own question at its own level, such as the world by year or the income groups in 2021. Sort columns keep fuels, income groups, continents and outcome groups in their natural order.

DAX: 34 measures, including world CO2, the change since 1990, the change in 2020, the coal share, China's share of 2021 emissions and of growth since 2000, the top 10 share, emissions per person for each income group and for Nigeria, the number of economies that grew while cutting CO2, the change from peak and CO2 per dollar of GDP.

Report Design: five pages on a soft mist canvas with a deep evergreen sidebar that names the data set and carries five KPI cards. Evergreen and pine tones are used for most bars and lines, with an ember red for the bar or line that tells the story, such as China, 2020 and Saudi Arabia. Each visual sits in its own see through card, with the insight written in a tinted band underneath it.

![Data model](images/model_powerbi_view.png)

To open the report: open `powerbi/project/CO2Emissions.pbip` in Power BI Desktop, set the DataFolder parameter to this repository's `data/model/` folder, then click Refresh.

## Insights

1. Global emissions from fossil fuels and industry reached 37.1 billion tonnes in 2021, up 63% from 1990.
2. Emissions rose from about 2 billion tonnes in 1900 to 37.1 billion in 2021. More than half of all the emissions recorded from 1750 to 2021 came after 1990.
3. Emissions fell 4.9% in 2020, then rose 5.3% in 2021, taking them slightly above the 2019 level.
4. Coal remained the largest source at 40% of 2021 emissions, up from 38% in 1990. Gas rose from 17% to 21% and oil fell from 41% to 32%. Together the three fuels produced 94% of 2021 emissions.
5. The world averaged 4.7 tonnes of CO2 per person in 2021.

![Who emits](images/report_page2.png)

6. China produced 31% of world emissions in 2021, followed by the United States at 13%, India at 7%, Russia at 5% and Japan at 3%. The ten largest emitters together produced 68%.
7. Over the full period from 1750 to 2021, the United States produced 24% of all emissions, the largest share. China followed at 14% and Russia at 7%, with Germany and the United Kingdom at about 5% each.
8. World emissions rose 11.7 billion tonnes from 2000 to 2021. China accounted for 67% of that rise and India for 15%. Cuts in the United States and the European Union offset 16%.
9. China's annual emissions more than tripled, from 3.6 billion tonnes in 2000 to 11.5 billion in 2021. US emissions peaked at 6.1 billion tonnes in 2005 and fell to 5.0 billion by 2021.

![Emissions per person](images/report_page3.png)

10. High income countries emitted 10.1 tonnes per person in 2021, more than twice the global average. Upper middle income countries emitted 6.7 tonnes, lower middle income countries 1.8 and low income countries 0.3.
11. High income countries held 15% of the world's population and produced 34% of emissions. Lower middle income countries held 43% of the population and produced 17%.
12. Africa held 18% of the world's population and produced 4% of emissions. North America held 8% of the population and produced 17%. Asia's shares were nearly equal, at 59% of population and 58% of emissions.
13. Among countries with at least 10 million people, Saudi Arabia emitted the most per person at 18.7 tonnes, followed by Australia at 15.1 and the United States at 14.9. Nigeria emitted 0.6 tonnes per person.

![Growth and emissions](images/report_page4.png)

14. Of the 95 countries that emitted at least 10 million tonnes in 2005, 35 grew their economies while cutting emissions through 2018. In 55, GDP and emissions rose together. Both fell in the remaining five.
15. North Macedonia made the largest cut among growing economies at 37%, followed by the United Kingdom and Denmark at 33% each. The United Kingdom cut emissions by 33% while its GDP grew 18%.
16. By 2021 the United Kingdom was 47% below its own peak year, France 43%, Germany 40%, the European Union 32%, Japan 19% and the United States 18%.
17. CO2 per dollar of GDP fell 39%, from 0.53 kg in 1990 to 0.32 kg in 2018. Over the same years GDP grew 164% and total emissions still rose 62%.

## Recommendations

These are proposals for what to track next.

1. Track annual emissions against a fixed baseline to see whether cuts hold over several years, since 2021 emissions were already above the 2019 level.
2. Track coal emissions by country in tonnes and as a share of total emissions, since coal is still 40% of the total.
3. Show annual, cumulative and per person emissions together in country comparisons, because each one ranks the countries differently.
4. Include per person emissions alongside regional totals, so large populations and high emitters per person are both visible.
5. Compare the fuel shifts behind the cuts in the United Kingdom and Denmark, and extend the GDP analysis beyond 2018 when comparable figures are available.

![Findings and actions](images/report_page5.png)

## How I Checked the Numbers

I loaded the raw file into DuckDB and wrote SQL views for each analysis question, keeping countries apart from the regional and income group totals. I then wrote a Python script that recalculates 111 figures from the raw CSV with pandas and compares each one with the SQL results and with the number shown in the report. All 111 matched.

To run it:

```bash
pip install duckdb pandas openpyxl
cd python
python build_model.py           # prepares data/model/*.csv for Power BI
python build_database.py        # builds the database and runs the quality checks
python validate_findings.py     # checks 111 figures and stops on any mismatch
python build_semantic_model.py  # Power BI semantic model
python build_report.py          # Power BI report pages
```

## Notes

CO2 covers fossil fuels and industry and excludes land use change.

The world total includes international shipping and aviation, so the country figures add up to slightly less than the world total.

The 232 countries are the rows with an ISO country code. 14 of them have no CO2 figure for 2021.

GDP is measured in 2011 international dollars, and the GDP figures end in 2018, so the growth and emissions comparisons stop there.

Emissions per person rankings only include countries with at least 10 million people.

The change from peak uses each economy's own highest year, so the peak years differ between countries.

[Connect with me on LinkedIn](https://www.linkedin.com/in/umoh-charity-7065a5105/)
