-- =====================================================================
-- 01  Schema for the CO2 Emissions model (DuckDB)
--     stg_emissions   the raw file as delivered: countries and regional totals mixed
--     dim_country     one row per country (rows with an ISO code)
--     fact_country    CO2 by country and year, million tonnes
--     fact_world      the World total by year, with the fuel split
-- =====================================================================
CREATE OR REPLACE TABLE dim_country (country VARCHAR PRIMARY KEY, iso_code VARCHAR);

CREATE OR REPLACE TABLE fact_country (
    country VARCHAR, year INTEGER, population DOUBLE, gdp DOUBLE,
    co2 DOUBLE, co2_per_capita DOUBLE, cumulative_co2 DOUBLE
);

CREATE OR REPLACE TABLE fact_world (
    year INTEGER PRIMARY KEY, population DOUBLE, co2 DOUBLE, cumulative_co2 DOUBLE,
    coal_co2 DOUBLE, oil_co2 DOUBLE, gas_co2 DOUBLE, cement_co2 DOUBLE, flaring_co2 DOUBLE, other_industry_co2 DOUBLE
);
