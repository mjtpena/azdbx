# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Medallion Architecture Implementation
# MAGIC 
# MAGIC This notebook implements the Bronze → Silver → Gold medallion architecture pattern.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Architecture Overview
# MAGIC 
# MAGIC ```
# MAGIC ┌─────────────┐      ┌─────────────┐      ┌─────────────┐
# MAGIC │   BRONZE    │ ──►  │   SILVER    │ ──►  │    GOLD     │
# MAGIC │   (Raw)     │      │ (Cleansed)  │      │ (Curated)   │
# MAGIC └─────────────┘      └─────────────┘      └─────────────┘
# MAGIC    - Raw data          - Validated         - Aggregated
# MAGIC    - Append-only       - Deduplicated      - Business-ready
# MAGIC    - Source format     - Standard schema   - Star schema
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

from pyspark.sql.functions import *
from pyspark.sql.types import *
from delta.tables import DeltaTable
from datetime import datetime, timedelta
import random

# Configure connection
storage_account_name = dbutils.secrets.get(scope="adls-secrets", key="storage-account-name")
client_id = dbutils.secrets.get(scope="adls-secrets", key="client-id")
client_secret = dbutils.secrets.get(scope="adls-secrets", key="client-secret")
tenant_id = dbutils.secrets.get(scope="adls-secrets", key="tenant-id")

spark.conf.set(f"fs.azure.account.auth.type.{storage_account_name}.dfs.core.windows.net", "OAuth")
spark.conf.set(f"fs.azure.account.oauth.provider.type.{storage_account_name}.dfs.core.windows.net", 
               "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
spark.conf.set(f"fs.azure.account.oauth2.client.id.{storage_account_name}.dfs.core.windows.net", client_id)
spark.conf.set(f"fs.azure.account.oauth2.client.secret.{storage_account_name}.dfs.core.windows.net", client_secret)
spark.conf.set(f"fs.azure.account.oauth2.client.endpoint.{storage_account_name}.dfs.core.windows.net", 
               f"https://login.microsoftonline.com/{tenant_id}/oauth2/token")

# Define paths
BRONZE_PATH = f"abfss://raw@{storage_account_name}.dfs.core.windows.net/medallion/bronze/"
SILVER_PATH = f"abfss://processed@{storage_account_name}.dfs.core.windows.net/medallion/silver/"
GOLD_PATH = f"abfss://curated@{storage_account_name}.dfs.core.windows.net/medallion/gold/"

print("✅ Configuration complete")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Generate Sample Raw Data (Simulating Source Systems)

# COMMAND ----------

# Generate e-commerce transaction data
def generate_transactions(n=10000):
    products = ["Laptop", "Phone", "Tablet", "Headphones", "Watch", "Camera"]
    cities = ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"]
    
    data = []
    for i in range(n):
        # Introduce some data quality issues for demo
        product = random.choice(products) if random.random() > 0.05 else None  # 5% null
        quantity = random.randint(1, 10) if random.random() > 0.03 else -1  # 3% invalid
        price = round(random.uniform(50, 2000), 2)
        
        data.append((
            f"TXN{i:08d}",
            random.randint(1, 500),  # customer_id
            product,
            quantity,
            price,
            random.choice(cities),
            (datetime.now() - timedelta(days=random.randint(0, 90))).isoformat(),
            datetime.now().isoformat()  # ingestion time
        ))
    return data

schema = StructType([
    StructField("transaction_id", StringType(), False),
    StructField("customer_id", IntegerType(), False),
    StructField("product", StringType(), True),
    StructField("quantity", IntegerType(), True),
    StructField("unit_price", DoubleType(), False),
    StructField("city", StringType(), False),
    StructField("transaction_date", StringType(), False),
    StructField("ingestion_timestamp", StringType(), False),
])

df_raw = spark.createDataFrame(generate_transactions(), schema)
print(f"Generated {df_raw.count()} raw transactions")
display(df_raw.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bronze Layer - Raw Data Ingestion

# COMMAND ----------

# Write raw data to Bronze layer (append-only, preserve original format)
df_bronze = df_raw \
    .withColumn("bronze_ingestion_time", current_timestamp()) \
    .withColumn("source_file", lit("simulated_source"))

df_bronze.write \
    .format("delta") \
    .mode("append") \
    .partitionBy("city") \
    .save(f"{BRONZE_PATH}transactions/")

print(f"✅ Bronze layer: {df_bronze.count()} records written")

# COMMAND ----------

# Read Bronze table
df_bronze_read = spark.read.format("delta").load(f"{BRONZE_PATH}transactions/")
display(df_bronze_read.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Silver Layer - Data Cleansing & Standardization

# COMMAND ----------

# Read from Bronze
df_from_bronze = spark.read.format("delta").load(f"{BRONZE_PATH}transactions/")

# Apply transformations
df_silver = df_from_bronze \
    .filter(col("product").isNotNull()) \
    .filter(col("quantity") > 0) \
    .withColumn("transaction_date", to_timestamp(col("transaction_date"))) \
    .withColumn("total_amount", col("quantity") * col("unit_price")) \
    .withColumn("silver_processed_time", current_timestamp()) \
    .dropDuplicates(["transaction_id"])

# Data quality metrics
bronze_count = df_from_bronze.count()
silver_count = df_silver.count()
filtered_count = bronze_count - silver_count

print(f"Bronze records: {bronze_count}")
print(f"Silver records: {silver_count}")
print(f"Filtered out: {filtered_count} ({(filtered_count/bronze_count)*100:.2f}%)")

# COMMAND ----------

# Write to Silver layer
df_silver.write \
    .format("delta") \
    .mode("overwrite") \
    .partitionBy("city") \
    .save(f"{SILVER_PATH}transactions/")

print(f"✅ Silver layer: {silver_count} cleansed records written")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gold Layer - Business Aggregations

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gold Table 1: Daily Sales Summary

# COMMAND ----------

df_from_silver = spark.read.format("delta").load(f"{SILVER_PATH}transactions/")

# Daily sales aggregation
df_gold_daily_sales = df_from_silver \
    .withColumn("sale_date", to_date(col("transaction_date"))) \
    .groupBy("sale_date", "city", "product") \
    .agg(
        count("transaction_id").alias("transaction_count"),
        sum("quantity").alias("total_quantity"),
        sum("total_amount").alias("total_revenue"),
        avg("unit_price").alias("avg_unit_price")
    ) \
    .withColumn("gold_processed_time", current_timestamp())

df_gold_daily_sales.write \
    .format("delta") \
    .mode("overwrite") \
    .partitionBy("sale_date") \
    .save(f"{GOLD_PATH}daily_sales_summary/")

print("✅ Gold layer: Daily sales summary created")
display(df_gold_daily_sales.orderBy(desc("total_revenue")).limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gold Table 2: Customer Analytics

# COMMAND ----------

# Customer-level aggregations
df_gold_customer = df_from_silver \
    .groupBy("customer_id", "city") \
    .agg(
        count("transaction_id").alias("total_transactions"),
        sum("total_amount").alias("lifetime_value"),
        avg("total_amount").alias("avg_order_value"),
        min("transaction_date").alias("first_purchase"),
        max("transaction_date").alias("last_purchase")
    ) \
    .withColumn("customer_segment", 
                when(col("lifetime_value") >= 5000, "Premium")
                .when(col("lifetime_value") >= 1000, "Standard")
                .otherwise("Basic")) \
    .withColumn("gold_processed_time", current_timestamp())

df_gold_customer.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{GOLD_PATH}customer_analytics/")

print("✅ Gold layer: Customer analytics created")
display(df_gold_customer.orderBy(desc("lifetime_value")).limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gold Table 3: Product Performance

# COMMAND ----------

# Product performance metrics
df_gold_product = df_from_silver \
    .groupBy("product") \
    .agg(
        count("transaction_id").alias("total_orders"),
        sum("quantity").alias("units_sold"),
        sum("total_amount").alias("total_revenue"),
        avg("unit_price").alias("avg_selling_price"),
        countDistinct("customer_id").alias("unique_customers")
    ) \
    .withColumn("revenue_rank", dense_rank().over(Window.orderBy(desc("total_revenue")))) \
    .withColumn("gold_processed_time", current_timestamp())

from pyspark.sql.window import Window

df_gold_product = df_from_silver \
    .groupBy("product") \
    .agg(
        count("transaction_id").alias("total_orders"),
        sum("quantity").alias("units_sold"),
        sum("total_amount").alias("total_revenue"),
        avg("unit_price").alias("avg_selling_price"),
        countDistinct("customer_id").alias("unique_customers")
    ) \
    .withColumn("gold_processed_time", current_timestamp())

df_gold_product.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{GOLD_PATH}product_performance/")

print("✅ Gold layer: Product performance created")
display(df_gold_product.orderBy(desc("total_revenue")))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC | Layer | Path | Purpose | Records |
# MAGIC |-------|------|---------|---------|
# MAGIC | Bronze | `/raw/medallion/bronze/` | Raw, append-only | Original count |
# MAGIC | Silver | `/processed/medallion/silver/` | Cleansed, validated | Filtered count |
# MAGIC | Gold | `/curated/medallion/gold/` | Business aggregations | Aggregated |
# MAGIC 
# MAGIC ### Benefits of Medallion Architecture:
# MAGIC 1. **Data Quality** - Progressive refinement at each layer
# MAGIC 2. **Auditability** - Full lineage from source to consumption
# MAGIC 3. **Flexibility** - Multiple Gold tables from single Silver source
# MAGIC 4. **Performance** - Optimized aggregations in Gold layer
