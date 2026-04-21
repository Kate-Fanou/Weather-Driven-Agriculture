from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Add the 'scripts' folder to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../scripts'))

# Import your main functions
from src.main import main
from src.main_weather_data import run_elt_pipeline
from src.main_views import main_view


def send_failure_email(context):
    sender_email = "margipsi96@gmail.com"
    receiver_email = "margipsi96@gmail.com"
    password = "wydd msev nqkj ozcf"  

    subject = f"Airflow Task Failed: {context['task_instance'].task_id}"
    body = f"""
    Task {context['task_instance'].task_id} failed.
    DAG: {context['task_instance'].dag_id}
    Execution Date: {context.get('execution_date', 'N/A')}
    Log URL: {context['task_instance'].log_url}
    """

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, password)
            server.sendmail(sender_email, receiver_email, message.as_string())
        print("Failure notification email sent!")
    except Exception as e:
        print(f"Error sending email: {e}")


default_args = {
    'owner': 'airflow',
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
    'on_failure_callback': send_failure_email,  
}

with DAG(
    dag_id='airflow_create_insert_tables',
    default_args=default_args,
    description='Run the main.py script from scripts folder',
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
) as dag:

    run_crop = PythonOperator(
        task_id='run_crop',
        python_callable=main,
    )

    run_weather = PythonOperator(
        task_id='run_weather',
        python_callable=run_elt_pipeline,
    )

    run_views = PythonOperator(
        task_id='run_views',
        python_callable=main_view,
    )

    run_crop >> run_weather >> run_views
