from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.hooks.base import BaseHook
from datetime import datetime
import psycopg2


def test_db_connection():
    conn = BaseHook.get_connection("my_postgres_con")  # use your Conn Id here

    # Connect using psycopg2
    try:
        connection = psycopg2.connect(
            host='my_postgres',
            port=5432,
            dbname='mydb',
            user='myuser',
            password='password'
        )
        cursor = connection.cursor()
        cursor.execute("SELECT 1;")
        result = cursor.fetchone()
        print("Database connection successful, result:", result)
        connection.close()
    except Exception as e:
        print("Failed to connect to database:", e)
        raise


with DAG(
    dag_id="airflow_check_connection",
    start_date=datetime(2025, 1, 1),
    schedule=None,  # Only run manually
    catchup=False,
    tags=["test", "db"],
) as dag:

    test_connection = PythonOperator(
        task_id="check_postgres_connection",
        python_callable=test_db_connection,
    )
