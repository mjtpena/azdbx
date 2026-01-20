# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Read/Write Operations with ADLS Gen2
# MAGIC 
# MAGIC This notebook demonstrates various read/write patterns with ADLS Gen2.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup Connection

# COMMAND ----------

# Get credentials from secrets
storage_account_name = dbutils.secrets.get(scope="adls-secrets", key="storage-account-name")
client_id = dbutils.secrets.get(scope="adls-secrets", key="client-id")
client_secret = dbutils.secrets.get(scope="adls-secrets", key="client-secret")
tenant_id = dbutils.secrets.get(scope="adls-secrets", key="tenant-id")

# Configure authentication
spark.conf.set(f"fs.azure.account.auth.type.{storage_account_name}.dfs.core.windows.net", "OAuth")
spark.conf.set(f"fs.azure.account.oauth.provider.type.{storage_account_name}.dfs.core.windows.net", 
               "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
spark.conf.set(f"fs.azure.account.oauth2.client.id.{storage_account_name}.dfs.core.windows.net", client_id)
spark.conf.set(f"fs.azure.account.oauth2.client.secret.{storage_account_name}.dfs.core.windows.net", client_secret)
spark.conf.set(f"fs.azure.account.oauth2.client.endpoint.{storage_account_name}.dfs.core.windows.net", 
               f"https://login.microsoftonline.com/{tenant_id}/oauth2/token")

# Container URLs
raw_url = f"abfss://raw@{storage_account_name}.dfs.core.windows.net/"
processed_url = f"abfss://processed@{storage_account_name}.dfs.core.windows.net/"
curated_url = f"abfss://curated@{storage_account_name}.dfs.core.windows.net/"

print("✅ Connection configured")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write Operations

# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Write CSV Files

# COMMAND ----------

from pyspark.sql.types import *
from pyspark.sql.functions import *
from datetime import datetime, timedelta
import random

# Generate sample customer data
def generate_customers(n=1000):
    data = []
    for i in range(n):
        data.append((
            i + 1,
            f"Customer_{i+1}",
            f"customer_{i+1}@example.com",
            random.choice(["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"]),
            random.choice(["Gold", "Silver", "Bronze"]),
            datetime.now() - timedelta(days=random.randint(1, 365))
        ))
    return data

schema = StructType([
    StructField("customer_id", IntegerType(), False),
    StructField("name", StringType(), False),
    StructField("email", StringType(), False),
    StructField("city", StringType(), False),
    StructField("tier", StringType(), False),
    StructField("created_at", TimestampType(), False),
])

df_customers = spark.createDataFrame(generate_customers(), schema)

# Write as CSV
df_customers.write \
    .format("csv") \
    .option("header", "true") \
    .mode("overwrite") \
    .save(f"{raw_url}customers_csv/")

print(f"✅ Wrote {df_customers.count()} customers to CSV")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. Write Parquet Files

# COMMAND ----------

# Write as Parquet (columnar format, better for analytics)
df_customers.write \
    .format("parquet") \
    .mode("overwrite") \
    .save(f"{raw_url}customers_parquet/")

print("✅ Wrote customers to Parquet format")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 3. Write Delta Tables (Recommended)

# COMMAND ----------

# Write as Delta with partitioning
df_customers.write \
    .format("delta") \
    .partitionBy("city") \
    .mode("overwrite") \
    .save(f"{processed_url}customers_delta/")

print("✅ Wrote customers to Delta format with city partitioning")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read Operations

# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Read CSV Files

# COMMAND ----------

df_from_csv = spark.read \
    .format("csv") \
    .option("header", "true") \
    .option("inferSchema", "true") \
    .load(f"{raw_url}customers_csv/")

display(df_from_csv.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. Read Parquet Files

# COMMAND ----------

df_from_parquet = spark.read \
    .format("parquet") \
    .load(f"{raw_url}customers_parquet/")

display(df_from_parquet.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ### 3. Read Delta Tables

# COMMAND ----------

df_from_delta = spark.read \
    .format("delta") \
    .load(f"{processed_url}customers_delta/")

# Delta supports time travel
print(f"Current version: {spark.sql(f'DESCRIBE HISTORY delta.`{processed_url}customers_delta/`').count()} versions")
display(df_from_delta.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Advanced Operations

# COMMAND ----------

# MAGIC %md
# MAGIC ### Schema Evolution with Delta

# COMMAND ----------

# Add new column and merge schema
df_with_new_col = df_customers.withColumn("loyalty_points", (rand() * 1000).cast("int"))

df_with_new_col.write \
    .format("delta") \
    .option("mergeSchema", "true") \
    .mode("append") \
    .save(f"{processed_url}customers_delta/")

print("✅ Appended data with schema evolution")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Delta MERGE (Upsert) Operation

# COMMAND ----------

from delta.tables import DeltaTable

# Create updates
updates_data = [
    (1, "Customer_1_Updated", "updated@example.com", "Sydney", "Platinum", datetime.now()),
    (9999, "New_Customer", "new@example.com", "Perth", "Bronze", datetime.now()),
]

df_updates = spark.createDataFrame(updates_data, schema)

# Perform MERGE
delta_table = DeltaTable.forPath(spark, f"{processed_url}customers_delta/")

delta_table.alias("target") \
    .merge(df_updates.alias("source"), "target.customer_id = source.customer_id") \
    .whenMatchedUpdateAll() \
    .whenNotMatchedInsertAll() \
    .execute()

print("✅ MERGE operation completed")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Time Travel Query

# COMMAND ----------

# Read previous version
df_version_0 = spark.read \
    .format("delta") \
    .option("versionAsOf", 0) \
    .load(f"{processed_url}customers_delta/")

print(f"Version 0 count: {df_version_0.count()}")

# Read current version
df_current = spark.read \
    .format("delta") \
    .load(f"{processed_url}customers_delta/")

print(f"Current version count: {df_current.count()}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Performance Tips
# MAGIC 
# MAGIC 1. **Use Delta format** - Best performance, ACID transactions, time travel
# MAGIC 2. **Partition wisely** - Partition by columns used in filters (e.g., date, region)
# MAGIC 3. **Z-ORDER** - Optimize data layout for common query patterns
# MAGIC 4. **OPTIMIZE** - Compact small files for better read performance

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Optimize Delta table
# MAGIC -- OPTIMIZE delta.`abfss://processed@<storage_account>.dfs.core.windows.net/customers_delta/`
# MAGIC -- ZORDER BY (city, tier)
