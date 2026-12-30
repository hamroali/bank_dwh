from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator

FOLDER = "/opt/airflow/dags/bank_dwh"
DB_ENV = {"DATABASE_URL": "{{ conn.neon_bank_dwh.get_uri() }}"}

with DAG(
    dag_id="hmda_yearly",
    start_date=pendulum.datetime(2026, 12, 29, tz="Asia/Tashkent"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=5)},
    tags=["bank_dwh"],
) as dag:

    load_lenders = BashOperator(
        task_id="load_lenders",
        bash_command=f"cd {FOLDER} && python load_lenders.py",
        env=DB_ENV,
        append_env=True,
    )

    load_applications = BashOperator(
        task_id="load_applications",
        bash_command=f"cd {FOLDER} && python load_hmda.py",
        env=DB_ENV,
        append_env=True,
    )

    build_gold = SQLExecuteQueryOperator(
        task_id="build_gold",
        conn_id="neon_bank_dwh",
        sql="sql/04_gold_loans.sql",
    )

    load_lenders >> load_applications >> build_gold