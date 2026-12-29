INSERT INTO silver.exchange_rates
    (currency_code, currency_name, nominal, rate, rate_per_unit, rate_date)
SELECT
    currency_code,
    currency_name,
    nominal::INT,
    rate::NUMERIC,
    rate::NUMERIC / nominal::INT,
    to_date(rate_date, 'DD.MM.YYYY')
FROM bronze.exchange_rates
ON CONFLICT (currency_code, rate_date) DO UPDATE SET
    currency_name = EXCLUDED.currency_name,
    nominal       = EXCLUDED.nominal,
    rate          = EXCLUDED.rate,
    rate_per_unit = EXCLUDED.rate_per_unit,
    loaded_at     = now();