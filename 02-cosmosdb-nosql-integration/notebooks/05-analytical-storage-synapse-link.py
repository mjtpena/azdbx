# Databricks notebook source
# MAGIC %md
# MAGIC # 05 - Cosmos DB as Analytical Storage (Azure Synapse Link)
# MAGIC 
# MAGIC This notebook demonstrates how to use Azure Cosmos DB as an analytical storage layer using:
# MAGIC - **Azure Synapse Link** - Zero-ETL analytics on operational data
# MAGIC - **Analytical Store** - Column-oriented storage optimized for analytics
# MAGIC - **HTAP Pattern** - Hybrid Transactional/Analytical Processing

# COMMAND ----------

# MAGIC %md
# MAGIC ## Architecture Overview
# MAGIC 
# MAGIC ```
# MAGIC ┌─────────────────────────────────────────────────────────────────────────────┐
# MAGIC │                         Azure Cosmos DB Account                             │
# MAGIC │  ┌─────────────────────────┐    ┌─────────────────────────────────────┐    │
# MAGIC │  │   Transactional Store   │───▶│      Analytical Store (Synapse Link) │    │
# MAGIC │  │   (Row-oriented)        │    │      (Column-oriented, auto-sync)   │    │
# MAGIC │  │                         │    │                                     │    │
# MAGIC │  │   - OLTP Workloads      │    │   - OLAP Workloads                  │    │
# MAGIC │  │   - Low latency R/W     │    │   - Complex aggregations            │    │
# MAGIC │  │   - Point queries       │    │   - Full table scans                │    │
# MAGIC │  └─────────────────────────┘    └─────────────────────────────────────┘    │
# MAGIC │                                              │                              │
# MAGIC └──────────────────────────────────────────────┼──────────────────────────────┘
# MAGIC                                                │
# MAGIC                                                ▼
# MAGIC                                    ┌───────────────────────┐
# MAGIC                                    │   Azure Databricks    │
# MAGIC                                    │   (Spark Analytics)   │
# MAGIC                                    └───────────────────────┘
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup & Configuration

# COMMAND ----------

# Get credentials from Databricks secrets
cosmos_endpoint = dbutils.secrets.get(scope="cosmos-secrets", key="endpoint")
cosmos_key = dbutils.secrets.get(scope="cosmos-secrets", key="key")
cosmos_database = dbutils.secrets.get(scope="cosmos-secrets", key="database")

# Configuration for Analytical Store (OLAP) queries
cosmos_olap_config = {
    "spark.cosmos.accountEndpoint": cosmos_endpoint,
    "spark.cosmos.accountKey": cosmos_key,
    "spark.cosmos.database": cosmos_database,
    "spark.cosmos.read.inferSchema.enabled": "true",
    "spark.cosmos.read.inferSchema.includeSystemProperties": "false",
}

# Configuration for Transactional Store (OLTP) queries
cosmos_oltp_config = {
    "spark.cosmos.accountEndpoint": cosmos_endpoint,
    "spark.cosmos.accountKey": cosmos_key,
    "spark.cosmos.database": cosmos_database,
    "spark.cosmos.read.inferSchema.enabled": "true",
}

print(f"✅ Cosmos DB endpoint: {cosmos_endpoint}")
print(f"✅ Database: {cosmos_database}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read from Analytical Store (cosmos.olap)
# MAGIC 
# MAGIC The analytical store provides:
# MAGIC - **No RU cost** for analytical queries
# MAGIC - **Full table scans** optimized with columnar storage
# MAGIC - **Near real-time sync** (typically 2-5 minutes)
# MAGIC - **No impact** on transactional workloads

# COMMAND ----------

# Read from analytical store - optimized for analytics
df_products_analytics = spark.read \
    .format("cosmos.olap") \
    .options(**cosmos_olap_config) \
    .option("spark.cosmos.container", "products") \
    .load()

print(f"✅ Loaded from Analytical Store: {df_products_analytics.count()} products")
df_products_analytics.printSchema()

# COMMAND ----------

display(df_products_analytics)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Analytical Queries on Cosmos DB Data

# COMMAND ----------

# MAGIC %md
# MAGIC ### Query 1: Product Inventory Analysis

# COMMAND ----------

from pyspark.sql.functions import *

# Aggregate product inventory by category
df_inventory = df_products_analytics \
    .groupBy("category") \
    .agg(
        count("*").alias("product_count"),
        sum("stock").alias("total_stock"),
        avg("price").alias("avg_price"),
        min("price").alias("min_price"),
        max("price").alias("max_price")
    ) \
    .orderBy(desc("total_stock"))

display(df_inventory)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Query 2: Orders Analysis

# COMMAND ----------

# Read orders from analytical store
df_orders_analytics = spark.read \
    .format("cosmos.olap") \
    .options(**cosmos_olap_config) \
    .option("spark.cosmos.container", "orders") \
    .load()

print(f"✅ Loaded {df_orders_analytics.count()} orders from Analytical Store")

# COMMAND ----------

# Order status distribution
df_order_status = df_orders_analytics \
    .groupBy("status") \
    .agg(
        count("*").alias("order_count"),
        sum("total_amount").alias("total_revenue"),
        avg("total_amount").alias("avg_order_value")
    ) \
    .orderBy(desc("order_count"))

display(df_order_status)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Query 3: Customer Segmentation

# COMMAND ----------

# Read customers from analytical store
df_customers_analytics = spark.read \
    .format("cosmos.olap") \
    .options(**cosmos_olap_config) \
    .option("spark.cosmos.container", "customers") \
    .load()

print(f"✅ Loaded {df_customers_analytics.count()} customers from Analytical Store")

# Customer distribution by region
df_customer_regions = df_customers_analytics \
    .groupBy("region", "country") \
    .agg(count("*").alias("customer_count")) \
    .orderBy(desc("customer_count"))

display(df_customer_regions)

# COMMAND ----------

# MAGIC %md
# MAGIC ## OLTP vs OLAP Comparison
# MAGIC 
# MAGIC Demonstrating the difference between transactional and analytical store queries.

# COMMAND ----------

import time

# OLTP Query (Transactional Store) - Uses RUs
start_oltp = time.time()
df_oltp = spark.read \
    .format("cosmos.oltp") \
    .options(**cosmos_oltp_config) \
    .option("spark.cosmos.container", "orders") \
    .load() \
    .groupBy("status").count()
df_oltp.collect()
oltp_time = time.time() - start_oltp

# OLAP Query (Analytical Store) - No RU cost
start_olap = time.time()
df_olap = spark.read \
    .format("cosmos.olap") \
    .options(**cosmos_olap_config) \
    .option("spark.cosmos.container", "orders") \
    .load() \
    .groupBy("status").count()
df_olap.collect()
olap_time = time.time() - start_olap

print(f"""
Performance Comparison:
━━━━━━━━━━━━━━━━━━━━━━━
OLTP (cosmos.oltp): {oltp_time:.2f}s - Uses RU/s from your provisioned capacity
OLAP (cosmos.olap): {olap_time:.2f}s - No RU cost, uses analytical store

💡 For analytics workloads, OLAP queries:
   - Don't consume Request Units (RU/s)
   - Don't affect transactional performance
   - Are optimized for aggregations and scans
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Advanced Analytics: Cross-Container Joins

# COMMAND ----------

# Join orders with customers for comprehensive analysis
df_order_customer = df_orders_analytics.alias("o") \
    .join(
        df_customers_analytics.alias("c"),
        col("o.customerId") == col("c.id"),
        "left"
    ) \
    .select(
        col("o.id").alias("order_id"),
        col("o.product_name"),
        col("o.total_amount"),
        col("o.status"),
        col("c.full_name").alias("customer_name"),
        col("c.region"),
        col("c.country")
    )

display(df_order_customer)

# COMMAND ----------

# Revenue by region
df_revenue_region = df_order_customer \
    .groupBy("region", "country") \
    .agg(
        count("*").alias("order_count"),
        sum("total_amount").alias("total_revenue"),
        avg("total_amount").alias("avg_order_value")
    ) \
    .orderBy(desc("total_revenue"))

display(df_revenue_region)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Delta Tables from Cosmos DB Analytical Store

# COMMAND ----------

# MAGIC %md
# MAGIC ### Pattern: Cosmos DB → Delta Lake (Medallion Architecture)

# COMMAND ----------

# Bronze Layer: Raw data from Cosmos DB
bronze_path = "/mnt/delta/cosmos_bronze"

# Read from analytical store and save as Delta
df_orders_analytics.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{bronze_path}/orders")

df_products_analytics.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{bronze_path}/products")

df_customers_analytics.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{bronze_path}/customers")

print("✅ Bronze layer created from Cosmos DB analytical store")

# COMMAND ----------

# Silver Layer: Cleaned and joined data
silver_path = "/mnt/delta/cosmos_silver"

# Create enriched orders table
df_enriched_orders = df_orders_analytics \
    .join(df_customers_analytics, df_orders_analytics.customerId == df_customers_analytics.id, "left") \
    .join(df_products_analytics, df_orders_analytics.product_name == df_products_analytics.name, "left") \
    .select(
        df_orders_analytics["id"].alias("order_id"),
        df_orders_analytics["customerId"],
        df_customers_analytics["full_name"].alias("customer_name"),
        df_customers_analytics["region"],
        df_orders_analytics["product_name"],
        df_products_analytics["category"].alias("product_category"),
        df_orders_analytics["quantity"],
        df_orders_analytics["price"].alias("unit_price"),
        df_orders_analytics["total_amount"],
        df_orders_analytics["status"],
        df_orders_analytics["order_date"]
    )

df_enriched_orders.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{silver_path}/enriched_orders")

print("✅ Silver layer created with enriched orders")

# COMMAND ----------

# Gold Layer: Business aggregations
gold_path = "/mnt/delta/cosmos_gold"

# Daily sales summary
df_daily_sales = df_enriched_orders \
    .groupBy("order_date", "region", "product_category") \
    .agg(
        count("*").alias("order_count"),
        sum("quantity").alias("units_sold"),
        sum("total_amount").alias("revenue")
    )

df_daily_sales.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{gold_path}/daily_sales")

print("✅ Gold layer created with business metrics")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Register as SQL Tables for BI Tools

# COMMAND ----------

# Register Delta tables in the metastore
spark.sql("CREATE DATABASE IF NOT EXISTS cosmos_analytics")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS cosmos_analytics.orders
USING DELTA
LOCATION '{bronze_path}/orders'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS cosmos_analytics.enriched_orders
USING DELTA
LOCATION '{silver_path}/enriched_orders'
""")

spark.sql(f"""
CREATE TABLE IF NOT EXISTS cosmos_analytics.daily_sales
USING DELTA
LOCATION '{gold_path}/daily_sales'
""")

print("✅ Tables registered in cosmos_analytics database")

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Query the registered tables
# MAGIC SELECT * FROM cosmos_analytics.daily_sales
# MAGIC ORDER BY revenue DESC
# MAGIC LIMIT 10

# COMMAND ----------

# MAGIC %md
# MAGIC ## Real-Time Analytics Dashboard Query

# COMMAND ----------

# Create a real-time dashboard view
df_dashboard = spark.read \
    .format("cosmos.olap") \
    .options(**cosmos_olap_config) \
    .option("spark.cosmos.container", "orders") \
    .load()

# Key metrics
total_orders = df_dashboard.count()
total_revenue = df_dashboard.agg(sum("total_amount")).collect()[0][0] or 0
avg_order_value = df_dashboard.agg(avg("total_amount")).collect()[0][0] or 0

print(f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        REAL-TIME DASHBOARD METRICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📦 Total Orders:      {total_orders:,}
💰 Total Revenue:     ${total_revenue:,.2f}
📊 Avg Order Value:   ${avg_order_value:,.2f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Data from Cosmos DB Analytical Store (Synapse Link)
Near real-time sync from operational data
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC ### Key Benefits of Cosmos DB as Analytical Storage:
# MAGIC 
# MAGIC | Feature | Benefit |
# MAGIC |---------|---------|
# MAGIC | **Azure Synapse Link** | Zero-ETL pipeline to analytical store |
# MAGIC | **No RU Cost** | Analytical queries don't consume provisioned RU/s |
# MAGIC | **Auto-sync** | Near real-time sync (2-5 min) without manual ETL |
# MAGIC | **Column Store** | Optimized for aggregations and OLAP workloads |
# MAGIC | **HTAP** | Run analytics without impacting transactions |
# MAGIC 
# MAGIC ### Access Patterns:
# MAGIC 
# MAGIC | Store | Format | Use Case | RU Cost |
# MAGIC |-------|--------|----------|---------|
# MAGIC | Transactional | `cosmos.oltp` | Point queries, CRUD operations | Yes |
# MAGIC | Analytical | `cosmos.olap` | Aggregations, full scans, BI | No |
# MAGIC 
# MAGIC ### Integration with Lakehouse:
# MAGIC - **Bronze**: Direct sync from Cosmos DB analytical store
# MAGIC - **Silver**: Enriched/cleaned data with joins
# MAGIC - **Gold**: Business-ready aggregations for dashboards
