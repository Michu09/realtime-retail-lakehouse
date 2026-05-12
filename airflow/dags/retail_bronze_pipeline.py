from airflow.sdk import dag, task

from pendulum import datetime

@dag(
    start_date=datetime(2026, 5, 11),
    catchup=False,
    schedule='@daily'
)
def retail_bronze_pipeline():

    @task.bash
    def clean_local_raw():
        return "rm -rf /opt/project/data/local_raw/*"

    clean_local_raw()

retail_bronze_pipeline()

