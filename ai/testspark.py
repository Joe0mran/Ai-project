
from pyspark.sql import SparkSession

# Start Spark
spark = SparkSession.builder \
    .appName("SparkTest") \
    .master("local[*]") \
    .getOrCreate()

# Create sample data
data = [
    (1, "Ahmed"),
    (2, "Mohamed"),
    (3, "Ali")
]

# Create DataFrame
df = spark.createDataFrame(data, ["ID", "Name"])

# Display results
df.show()

print("PySpark is working!")

# Stop Spark
spark.stop()
