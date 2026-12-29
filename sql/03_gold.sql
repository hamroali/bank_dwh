-- 1. Valyutalar
INSERT INTO gold.dim_currency (currency_code, currency_name)
SELECT DISTINCT ON (currency_code)
    currency_code,
    currency_name
FROM silver.exchange_rates
ORDER BY currency_code, rate_date DESC
ON CONFLICT (currency_code) DO UPDATE SET
    currency_name = EXCLUDED.currency_name;

-- 2. Taqvim
INSERT INTO gold.dim_date
    (date_key, full_date, day, month, quarter, year, is_weekend)
SELECT
    to_char(d, 'YYYYMMDD')::INT,
    d::DATE,
    extract(day FROM d),
    extract(month FROM d),
    extract(quarter FROM d),
    extract(year FROM d),
    extract(isodow FROM d) IN (6, 7)
FROM generate_series(
    (SELECT date_trunc('year', MIN(rate_date)) FROM silver.exchange_rates),
    date_trunc('year', CURRENT_DATE) + INTERVAL '2 years' - INTERVAL '1 day',
    INTERVAL '1 day'
) AS d
ON CONFLICT (date_key) DO NOTHING;

-- 3. Kurslar: har kunga bittadan, bo'sh kunga oxirgi kurs
INSERT INTO gold.fact_exchange_rate
    (date_key, currency_key, rate_per_unit, is_changed)
SELECT
    d.date_key,
    c.currency_key,
    s.rate_per_unit,
    s.rate_date = d.full_date
FROM gold.dim_date d
CROSS JOIN gold.dim_currency c
CROSS JOIN LATERAL (
    SELECT rate_per_unit, rate_date
    FROM silver.exchange_rates
    WHERE currency_code = c.currency_code
      AND rate_date <= d.full_date
    ORDER BY rate_date DESC
    LIMIT 1
) s
WHERE d.full_date <= CURRENT_DATE
ON CONFLICT (date_key, currency_key) DO UPDATE SET
    rate_per_unit = EXCLUDED.rate_per_unit,
    is_changed    = EXCLUDED.is_changed;