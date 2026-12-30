from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.providers.common.sql.operators.sql import (
    SQLCheckOperator,
    SQLExecuteQueryOperator,
)

with DAG(
    dag_id="bank_dwh_daily",
    start_date=pendulum.datetime(2026, 12, 29, tz="Asia/Tashkent"),
    schedule="17 9 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=5)},
    tags=["bank_dwh"],
) as dag:

    load_bronze = BashOperator(
        task_id="load_bronze",
        bash_command="cd /opt/airflow/dags/bank_dwh && python main.py",
        env={"DATABASE_URL": "{{ conn.neon_bank_dwh.get_uri() }}"},
        append_env=True,
    )

    build_silver = SQLExecuteQueryOperator(
        task_id="build_silver",
        conn_id="neon_bank_dwh",
        sql="sql/02_silver.sql",
    )

    check_silver = SQLCheckOperator(
        task_id="check_silver",
        conn_id="neon_bank_dwh",
        sql="sql/check_silver.sql",
        retries=0,
    )

    build_gold = SQLExecuteQueryOperator(
        task_id="build_gold",
        conn_id="neon_bank_dwh",
        sql="sql/03_gold.sql",
    )

    load_bronze >> build_silver >> check_silver >> build_gold