-- =====================================================================
-- 02  Load the model from staging
--     Rows without an ISO code are regional or income group totals (World, Africa, High-income countries ...).
--     They are kept out of the country tables so no emissions are counted twice.
-- =====================================================================
INSERT INTO dim_country
SELECT DISTINCT country, iso_code FROM stg_emissions WHERE iso_code IS NOT NULL;

INSERT INTO fact_country
SELECT country, year, population, gdp, co2, co2_per_capita, cumulative_co2
FROM stg_emissions WHERE iso_code IS NOT NULL;

INSERT INTO fact_world
SELECT year, population, co2, cumulative_co2, coal_co2, oil_co2, gas_co2, cement_co2, flaring_co2, other_industry_co2
FROM stg_emissions WHERE country = 'World';
