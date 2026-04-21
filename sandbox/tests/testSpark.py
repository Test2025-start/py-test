from pyspark.sql import SparkSession

# spark = SparkSession.builder.appName("example").getOrCreate()
# print(spark)

spark = SparkSession.builder \
    .appName("example") \
    .master("local[*]") \
    .config("spark.python.worker.timeout", "120") \
    .getOrCreate()


data = [("Alice", 25), ("Bob", 30), ("Charlie", 35)]
columns = ["Name", "Age"]
df = spark.createDataFrame(data, columns)
df.show()