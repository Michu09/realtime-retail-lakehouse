from __future__ import annotations

from pyspark.sql import SparkSession

def app():

    spark = SparkSession.builder.appName("Test").getOrCreate()

    df = spark.read.csv("./data/local_raw/customers/customers_20260505T201214.jsonl", header=True, inferSchema=True)

    df.printSchema()
    df.show()

    spark.stop()

if __name__ == "__main__":
    app()
    
