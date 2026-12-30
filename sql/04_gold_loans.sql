-- Silver -> Gold: arizalar. To'liq qayta yoziladi.
TRUNCATE gold.fact_loan_application;

INSERT INTO gold.fact_loan_application
    (activity_year, state_code, county_code, lei, action_code,
     loan_type_code, loan_purpose_code, loan_amount_usd,
     property_value_usd, income_usd, interest_rate)
SELECT
    activity_year, state_code, county_code, lei, action_taken,
    loan_type, loan_purpose, loan_amount_usd,
    property_value_usd, income_usd, interest_rate
FROM silver.loan_applications;
