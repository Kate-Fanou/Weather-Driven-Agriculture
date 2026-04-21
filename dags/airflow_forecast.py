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

# Import the main function from main.py inside scripts/
from src.main_forecast import main

def send_failure_email(context):
    sender_email = "margipsi96@gmail.com"
    receiver_email = "margipsi96@gmail.com"
    password = "wydd msev nqkj ozcf"  # Use Gmail App Password or actual password if less secure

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
    dag_id='airflow_forecast',
    default_args=default_args,
    description='Run the main.py script from scripts folder',
    start_date=datetime(2024, 1, 1),
    schedule='*/2 * * * *',  # Every 2 minutes,,
    catchup=False,
) as dag:

    run_forecast = PythonOperator(
        task_id='run_forecast_alerts',
        python_callable=main,
    )

    run_forecast
   
