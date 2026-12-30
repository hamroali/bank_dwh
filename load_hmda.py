import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

from extract_hmda import download_hmda

COLUMNS = [
    "activity_year", "state_code", "county_code", "lei",
    "action_taken", "loan_type", "loan_purpose",
    "loan_amount", "property_value", "income", "interest_rate",
    "debt_to_income_ratio",
]
NUMBERS = ["loan_amount", "property_value", "income", "interest_rate"]

INSERT_SQL = """
INSERT INTO silver.loan_applications
    (activity_year, state_code, county_code, lei,
     action_taken, loan_type, loan_purpose,
     loan_amount_usd, property_value_usd, income_usd, interest_rate,
     debt_to_income_ratio)
VALUES %s
"""


def clean(path):
    df = pd.read_csv(path, usecols=COLUMNS, dtype=str, keep_default_na=False)
    df = df[COLUMNS].replace({"NA": None, "Exempt": None})
    for column in NUMBERS:
        df[column] = pd.to_numeric(df[column])
    df["income"] = df["income"] * 1000
    df = df.astype(object)
    return df.where(df.notna(), None)


def load(df, state, year):
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    with conn, conn.cursor() as cur:
        cur.execute(
            "DELETE FROM silver.loan_applications"
            " WHERE state_code = %s AND activity_year = %s",
            (state, year),
        )
        execute_values(cur, INSERT_SQL, df.values.tolist(), page_size=1000)
        cur.execute("SELECT count(*) FROM silver.loan_applications")
        print("Silver'dagi arizalar:", cur.fetchone()[0])
    conn.close()


if __name__ == "__main__":
    load_dotenv()
    state, year = "DC", 2024
    path = download_hmda(state, year)
    load(clean(path), state, year)