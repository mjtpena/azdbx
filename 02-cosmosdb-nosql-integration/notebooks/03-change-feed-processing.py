# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Cosmos DB Change Feed Processing
# MAGIC 
# MAGIC This notebook demonstrates how to process the Cosmos DB change feed for real-time data processing.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Overview
# MAGIC 
# MAGIC The Cosmos DB change feed provides a sorted list of documents that were changed. It can be used for:
# MAGIC - Real-time analytics
# MAGIC - Event-driven architectures
# MAGIC - Data synchronization
# MAGIC - Incremental ETL

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

from pyspark.sql.functions import *
from pyspark.sql.types import *

# Get credentials
cosmos_endpoint = dbutils.secrets.get(scope="cosmos-secrets", key="endpoint")
cosmos_key = dbutils.secrets.get(scope="cosmos-secrets", key="key")
cosmos_database = dbutils.secrets.get(scope="cosmos-secrets", key="database")

cosmos_config = {
    "spark.cosmos.accountEndpoint": cosmos_endpoint,
    "spark.cosmos.accountKey": cosmos_key,
    "spark.cosmos.database": cosmos_database,
}

# Checkpoint location for streaming
checkpoint_location = "/tmp/cosmos-change-feed-checkpoint"

print("✅ Configuration loaded")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Batch Processing - Read All Changes

# COMMAND ----------

# Read all changes from orders container
df_changes = spark.read \
    .format("cosmos.oltp.changeFeed") \
    .options(**cosmos_config) \
    .option("spark.cosmos.container", "orders") \
    .option("spark.cosmos.changeFeed.startFrom", "Beginning") \
    .option("spark.cosmos.changeFeed.mode", "Incremental") \
    .load()

print(f"Total changes captured: {df_changes.count()}")
display(df_changes.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read Changes Since Specific Time

# COMMAND ----------

from datetime import datetime, timedelta

# Read changes from last hour
start_time = (datetime.utcnow() - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")

df_recent_changes = spark.read \
    .format("cosmos.oltp.changeFeed") \
    .options(**cosmos_config) \
    .option("spark.cosmos.container", "orders") \
    .option("spark.cosmos.changeFeed.startFrom", f"PointInTime {start_time}") \
    .option("spark.cosmos.changeFeed.mode", "Incremental") \
    .load()

print(f"Changes since {start_time}: {df_recent_changes.count()}")
display(df_recent_changes.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Structured Streaming - Continuous Processing

# COMMAND ----------

# MAGIC %md
# MAGIC ### Start Change Feed Stream

# COMMAND ----------

# Define the streaming query
df_stream = spark.readStream \
    .format("cosmos.oltp.changeFeed") \
    .options(**cosmos_config) \
    .option("spark.cosmos.container", "orders") \
    .option("spark.cosmos.changeFeed.startFrom", "Now") \
    .option("spark.cosmos.changeFeed.mode", "Incremental") \
    .option("spark.cosmos.read.inferSchema.enabled", "true") \
    .load()

# Process the stream - aggregate order status changes
df_processed = df_stream \
    .withColumn("processing_time", current_timestamp()) \
    .select(
        col("orderId"),
        col("customerId"),
        col("product"),
        col("status"),
        col("_ts").alias("cosmos_timestamp"),
        col("processing_time")
    )

# Display stream (for demo purposes)
# In production, you would write to a Delta table or another sink
display(df_processed)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Write Change Feed to Delta Lake

# COMMAND ----------

# Define Delta table path
delta_output_path = "/tmp/cosmos-orders-changes"

# Start streaming to Delta
streaming_query = df_stream \
    .select(
        col("orderId"),
        col("customerId"),
        col("product"),
        col("quantity"),
        col("status"),
        col("_ts").alias("cosmos_timestamp"),
        current_timestamp().alias("ingestion_time")
    ) \
    .writeStream \
    .format("delta") \
    .outputMode("append") \
    .option("checkpointLocation", f"{checkpoint_location}/delta") \
    .start(delta_output_path)

print(f"✅ Streaming query started: {streaming_query.id}")
print(f"   Status: {streaming_query.status}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Monitor Streaming Query

# COMMAND ----------

import time

# Monitor for 30 seconds
for i in range(6):
    print(f"Time: {i*5}s - Active: {streaming_query.isActive}")
    if streaming_query.lastProgress:
        progress = streaming_query.lastProgress
        print(f"  Input rows: {progress.get('numInputRows', 0)}")
        print(f"  Processing time: {progress.get('batchDuration', 0)}ms")
    time.sleep(5)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Stop Streaming Query

# COMMAND ----------

# Stop the streaming query
streaming_query.stop()
print("✅ Streaming query stopped")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Verify Delta Table

# COMMAND ----------

# Read the Delta table
df_delta = spark.read.format("delta").load(delta_output_path)
print(f"Total records in Delta table: {df_delta.count()}")
display(df_delta.orderBy(desc("ingestion_time")).limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Change Feed with Aggregations

# COMMAND ----------

# Read change feed and perform aggregations
df_changes_agg = spark.read \
    .format("cosmos.oltp.changeFeed") \
    .options(**cosmos_config) \
    .option("spark.cosmos.container", "orders") \
    .option("spark.cosmos.changeFeed.startFrom", "Beginning") \
    .option("spark.cosmos.changeFeed.mode", "Incremental") \
    .option("spark.cosmos.read.inferSchema.enabled", "true") \
    .load()

# Aggregate by status
df_status_summary = df_changes_agg \
    .groupBy("status") \
    .agg(
        count("*").alias("total_changes"),
        countDistinct("orderId").alias("unique_orders")
    )

display(df_status_summary)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Use Cases for Change Feed
# MAGIC 
# MAGIC 1. **Real-time Dashboards** - Stream changes to Power BI via Delta tables
# MAGIC 2. **Event Sourcing** - Capture all state changes for audit
# MAGIC 3. **Data Replication** - Sync Cosmos DB to other systems
# MAGIC 4. **Incremental ETL** - Process only changed records
# MAGIC 5. **Notifications** - Trigger alerts on specific changes
# MAGIC 
# MAGIC ## Best Practices
# MAGIC 
# MAGIC - Always use checkpoint locations for exactly-once processing
# MAGIC - Monitor RU consumption during change feed reads
# MAGIC - Consider using Synapse Link for heavy analytical workloads
# MAGIC - Partition change feed processing by container partition key
