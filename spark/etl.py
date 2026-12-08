"""ETL PySpark : bronze (CSV) -> silver (parquet nettoyé) -> gold (star schema) -> Postgres"""
import os
from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder.appName("retail-etl")
    .config("spark.hadoop.fs.s3a.endpoint", os.getenv("MINIO_ENDPOINT"))
    .config("spark.hadoop.fs.s3a.access.key", os.getenv("MINIO_USER"))
    .config("spark.hadoop.fs.s3a.secret.key", os.getenv("MINIO_PASSWORD"))
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")


def bronze(name):
    return spark.read.csv(f"s3a://bronze/{name}/", header=True)


def save(df, bucket, name):
    df.write.mode("overwrite").parquet(f"s3a://{bucket}/{name}")


def silver(name):
    return spark.read.parquet(f"s3a://silver/{name}")


# ================= BRONZE -> SILVER (nettoyage) =================
customers = (
    bronze("customers")
    .withColumn("customer_id", F.col("customer_id").cast("int"))
    .dropna(subset=["customer_id"])
    .dropDuplicates(["customer_id"])
    .withColumn("email", F.lower(F.trim("email")))
    .withColumn("city", F.coalesce(F.trim("city"), F.lit("Inconnue")))
    .withColumn("signup_date", F.to_date("signup_date"))
)
save(customers, "silver", "customers")

sales = (
    bronze("sales")
    .withColumn("sale_id", F.col("sale_id").cast("int"))
    .withColumn("sale_date", F.to_date("sale_date"))
    .withColumn("customer_id", F.col("customer_id").cast("int"))
    .withColumn("product_id", F.col("product_id").cast("int"))
    .withColumn("quantity", F.col("quantity").cast("int"))
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .dropna(subset=["sale_id", "sale_date", "customer_id", "product_id"])
    .dropDuplicates(["sale_id"])
    .filter(F.col("quantity") > 0)
)
save(sales, "silver", "sales")

stock = (
    bronze("stock")
    .withColumn("product_id", F.col("product_id").cast("int"))
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .withColumn("quantity", F.col("quantity").cast("int"))
    .withColumn("snapshot_date", F.to_date("snapshot_date"))
    .dropna(subset=["product_id", "warehouse"])
    .dropDuplicates(["product_id", "warehouse", "snapshot_date"])
)
save(stock, "silver", "stock")

# ================= SILVER -> GOLD (star schema) =================
customers, sales, stock = silver("customers"), silver("sales"), silver("stock")

dim_customer = customers.select(
    "customer_id", "first_name", "last_name", "email", "city", "country", "signup_date"
)

dim_product = stock.select(
    "product_id", "product_name", "category", "unit_price"
).dropDuplicates(["product_id"])

dim_date = (
    sales.select(F.col("sale_date").alias("full_date"))
    .union(stock.select(F.col("snapshot_date").alias("full_date")))
    .distinct()
    .withColumn("date_key", F.date_format("full_date", "yyyyMMdd").cast("int"))
    .withColumn("year", F.year("full_date"))
    .withColumn("quarter", F.quarter("full_date"))
    .withColumn("month", F.month("full_date"))
    .withColumn("day", F.dayofmonth("full_date"))
    .withColumn("day_name", F.date_format("full_date", "EEEE"))
    .select("date_key", "full_date", "year", "quarter", "month", "day", "day_name")
)

fact_sales = (
    sales.withColumn("date_key", F.date_format("sale_date", "yyyyMMdd").cast("int"))
    .withColumn("total_amount", F.round(F.col("quantity") * F.col("unit_price"), 2))
    .select("sale_id", "date_key", "customer_id", "product_id", "quantity", "unit_price", "total_amount")
)

fact_stock = stock.select(
    F.date_format("snapshot_date", "yyyyMMdd").cast("int").alias("date_key"),
    "product_id",
    "warehouse",
    F.col("quantity").alias("quantity_in_stock"),
)

gold_tables = {
    "dim_customer": dim_customer,
    "dim_product": dim_product,
    "dim_date": dim_date,
    "fact_sales": fact_sales,
    "fact_stock": fact_stock,
}

# ================= GOLD -> MinIO + Postgres =================
for name, df in gold_tables.items():
    save(df, "gold", name)
    (
        df.write.format("jdbc")
        .option("url", os.getenv("PG_URL"))
        .option("dbtable", name)
        .option("user", os.getenv("PG_USER"))
        .option("password", os.getenv("PG_PASSWORD"))
        .option("driver", "org.postgresql.Driver")
        .option("truncate", "true")  # garde le schéma créé par init.sql
        .mode("overwrite")
        .save()
    )
    print(f"{name} : {df.count()} lignes chargées dans Postgres")

spark.stop()
