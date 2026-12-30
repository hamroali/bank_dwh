import os

import psycopg2
import requests
from dotenv import load_dotenv
from psycopg2.extras import execute_batch

BASE_URL = "https://ffiec.cfpb.gov/v2/data-browser-api/view/filers"

INSERT_SQL = """
INSERT INTO gold.dim_lender (lei, lender_name)
VALUES (%(lei)s, %(name)s)
ON CONFLICT (lei) DO UPDATE SET lender_name = EXCLUDED.lender_name
"""


def fetch_lenders(state, year):
    url = f"{BASE_URL}?states={state}&years={year}"
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    return response.json()["institutions"]


if __name__ == "__main__":
    load_dotenv()
    lenders = fetch_lenders("DC", 2024)
    print("Banklar soni:", len(lenders))
    print("Arizalar yig'indisi:", sum(item["count"] for item in lenders))

    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    with conn, conn.cursor() as cur:
        execute_batch(cur, INSERT_SQL, lenders)
    conn.close()