-- =====================================================================
-- 03  Analysis views behind the figures on the report
-- =====================================================================
CREATE OR REPLACE VIEW v_world_trend AS
SELECT year, co2 / 1000 AS co2_bn, co2 / LAG(co2) OVER (ORDER BY year) - 1 AS change
FROM fact_world ORDER BY year;

CREATE OR REPLACE VIEW v_fuel_share AS
SELECT year, coal_co2 / co2 AS coal, oil_co2 / co2 AS oil, gas_co2 / co2 AS gas, cement_co2 / co2 AS cement
FROM fact_world WHERE year IN (1990, 2021);

CREATE OR REPLACE VIEW v_country_2021 AS
SELECT f.country, f.co2, f.co2 / w.co2 AS share_2021, f.co2_per_capita, f.cumulative_co2,
       f.cumulative_co2 / w.cumulative_co2 AS share_cumulative,
       RANK() OVER (ORDER BY f.co2 DESC NULLS LAST) AS rank_2021,
       RANK() OVER (ORDER BY f.cumulative_co2 DESC NULLS LAST) AS rank_cumulative
FROM fact_country f JOIN fact_world w USING (year)
WHERE f.year = 2021 AND f.co2 IS NOT NULL;

CREATE OR REPLACE VIEW v_growth_2000_2021 AS
SELECT c.country,
       (c.co2 - p.co2) / ((SELECT co2 FROM fact_world WHERE year = 2021) - (SELECT co2 FROM fact_world WHERE year = 2000)) AS share_of_growth
FROM fact_country c JOIN fact_country p ON p.country = c.country AND p.year = 2000
WHERE c.year = 2021;

CREATE OR REPLACE VIEW v_decoupling AS
SELECT a.country, b.gdp / a.gdp - 1 AS gdp_change, b.co2 / a.co2 - 1 AS co2_change
FROM fact_country a JOIN fact_country b ON b.country = a.country AND b.year = 2018
WHERE a.year = 2005 AND a.co2 >= 10 AND a.gdp IS NOT NULL AND b.gdp IS NOT NULL AND b.co2 IS NOT NULL;

CREATE OR REPLACE VIEW v_peak AS
SELECT country, ARG_MAX(year, co2) AS peak_year, MAX(co2) AS peak_co2
FROM fact_country WHERE co2 IS NOT NULL GROUP BY country;
