SELECT
    (SELECT count(*) FROM silver.exchange_rates
     WHERE rate_date = (SELECT max(rate_date) FROM silver.exchange_rates)) >= 70
        AS valyutalar_toliq,
    (SELECT max(rate_date) FROM silver.exchange_rates) >= CURRENT_DATE - 7
        AS kurs_yangi,
    (SELECT count(*) FROM bronze.exchange_rates)
        = (SELECT count(*) FROM silver.exchange_rates)
        AS qator_yoqolmagan;
