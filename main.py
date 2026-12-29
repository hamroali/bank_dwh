import os
from datetime import date, timedelta

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_batch

from extract_cbu import fetch_rates

INSERT_SQL = """
INSERT INTO bronze.exchange_rates
    (currency_num_code, currency_code, currency_name,
     nominal, rate, rate_diff, rate_date)
VALUES
    (%(Code)s, %(Ccy)s, %(CcyNm_UZ)s,
     %(Nominal)s, %(Rate)s, %(Diff)s, %(Date)s)
ON CONFLICT (currency_code, rate_date) DO NOTHING
"""

def last_days(count):
    today = date.today()
    return [today - timedelta(days=i) for i in range(count)]


load_dotenv()

conn = psycopg2.connect(os.environ["DATABASE_URL"])
with conn, conn.cursor() as cur:
    for day in last_days(30):
        rates = fetch_rates(day)
        execute_batch(cur, INSERT_SQL, rates)
        print(day, "-", len(rates), "ta valyuta")

    cur.execute("SELECT count(*) FROM bronze.exchange_rates")
    print("Bronze'dagi qatorlar:", cur.fetchone()[0])
conn.close()