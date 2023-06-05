from airflow import DAG
from airflow.operators.dummy_operator import DummyOperator
from datetime import datetime

dag = DAG('test_dag', description='A simple test DAG',
          schedule_interval='0 12 * * *',
          start_date=datetime(2021, 3, 1), catchup=False)

dummy_operator
