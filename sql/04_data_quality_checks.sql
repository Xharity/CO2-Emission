-- =====================================================================
-- 04  Data quality checks
--     Blocking: the build stops if any fails.  Flag: reported to the reader.
-- =====================================================================
SELECT * FROM (
    SELECT 'Blocking' AS level, 'No duplicate country and year rows' AS check_name,
           (SELECT COUNT(*) - COUNT(DISTINCT (country, year)) FROM stg_emissions) AS issues
    UNION ALL SELECT 'Blocking', 'No negative CO2 values',
           (SELECT COUNT(*) FROM stg_emissions WHERE co2 < 0)
    UNION ALL SELECT 'Blocking', 'World total present for every year from 1850 to 2021',
           (SELECT 172 - COUNT(*) FROM fact_world WHERE year BETWEEN 1850 AND 2021 AND co2 IS NOT NULL)
    UNION ALL SELECT 'Blocking', 'Countries plus international transport within 0.1% of the World total in 2021',
           (SELECT CASE WHEN ABS((SELECT SUM(co2) FROM fact_country WHERE year = 2021)
                                + (SELECT co2 FROM stg_emissions WHERE country = 'International transport' AND year = 2021)
                                - (SELECT co2 FROM fact_world WHERE year = 2021)) / (SELECT co2 FROM fact_world WHERE year = 2021) <= 0.001
                        THEN 0 ELSE 1 END)
    UNION ALL SELECT 'Blocking', 'Fuel split adds up to the World total in 2021 (within 1%)',
           (SELECT CASE WHEN ABS(coal_co2 + oil_co2 + gas_co2 + cement_co2 + flaring_co2 + other_industry_co2 - co2) / co2 <= 0.01 THEN 0 ELSE 1 END
            FROM fact_world WHERE year = 2021)
    UNION ALL SELECT 'Flag', 'Regional and income group rows kept out of country tables',
           (SELECT COUNT(DISTINCT country) FROM stg_emissions WHERE iso_code IS NULL)
    UNION ALL SELECT 'Flag', 'Countries with no CO2 figure for 2021',
           (SELECT COUNT(*) FROM fact_country WHERE year = 2021 AND co2 IS NULL)
    UNION ALL SELECT 'Flag', 'Last year with GDP figures (economy comparison ends here)',
           (SELECT MAX(year) FROM fact_country WHERE gdp IS NOT NULL)
) ORDER BY level, check_name;
