# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Prepare Unity Catalog Tables for Fabric Mirroring
# MAGIC 
# MAGIC This notebook creates and configures Unity Catalog tables for mirroring in Microsoft Fabric.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Prerequisites
# MAGIC 
# MAGIC - Unity Catalog enabled workspace
# MAGIC - Catalog admin permissions
# MAGIC - Tables must be Delta format

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.functions import col, concat, lit
from pyspark.sql.types import *
from datetime import datetime, timedelta
import random
import builtins  # Use builtins.round() to avoid PySpark shadow

# Configuration - Use Unity Catalog if available
USE_UNITY_CATALOG = False
CATALOG = "hive_metastore"

try:
    # Get current catalog
    current_catalog = spark.sql("SELECT current_catalog()").collect()[0][0]
    print(f"Current default catalog: {current_catalog}")
    
    # List all catalogs
    catalogs = [row[0] for row in spark.sql("SHOW CATALOGS").collect()]
    print(f"Available catalogs: {catalogs}")
    
    # Check if we're in Unity Catalog mode (current catalog is not hive_metastore)
    if current_catalog and current_catalog not in ['hive_metastore', 'spark_catalog']:
        CATALOG = current_catalog
        USE_UNITY_CATALOG = True
        print(f"✅ Using Unity Catalog: {CATALOG}")
    else:
        # Check for any managed catalogs
        managed_catalogs = [c for c in catalogs if c not in ['hive_metastore', '__databricks_internal', 'system', 'samples', 'spark_catalog']]
        if managed_catalogs:
            CATALOG = managed_catalogs[0]
            USE_UNITY_CATALOG = True
            print(f"✅ Found managed catalog: {CATALOG}")
        else:
            print("⚠️ No Unity Catalog available. Using hive_metastore.")
            print("   Note: Fabric mirroring requires Unity Catalog in production.")
except Exception as e:
    print(f"⚠️ Error checking catalogs: {e}")

SCHEMA = "fabric_mirror_demo"

# Set up the schema
print(f"\nSetting up schema: {CATALOG}.{SCHEMA}")

if USE_UNITY_CATALOG:
    spark.sql(f"USE CATALOG {CATALOG}")
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")
    spark.sql(f"USE SCHEMA {SCHEMA}")
else:
    spark.sql(f"CREATE DATABASE IF NOT EXISTS {SCHEMA}")
    spark.sql(f"USE DATABASE {SCHEMA}")

print(f"✅ Schema {CATALOG}.{SCHEMA} ready (Unity Catalog: {USE_UNITY_CATALOG})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Sample Tables

# COMMAND ----------

# MAGIC %md
# MAGIC ### Customers Table

# COMMAND ----------

# Generate customer data
def generate_customers(n=1000):
    regions = ["North America", "Europe", "Asia Pacific", "Latin America"]
    countries = {
        "North America": ["USA", "Canada", "Mexico"],
        "Europe": ["UK", "Germany", "France", "Spain"],
        "Asia Pacific": ["Australia", "Japan", "Singapore", "India"],
        "Latin America": ["Brazil", "Argentina", "Chile"]
    }
    
    customers = []
    for i in range(n):
        region = random.choice(regions)
        country = random.choice(countries[region])
        customers.append((
            f"CUST{i+1:06d}",
            f"Customer {i+1}",
            f"customer{i+1}@example.com",
            region,
            country,
            random.choice(["Enterprise", "SMB", "Consumer"]),
            random.choice(["Active", "Inactive", "Churned"]),
            datetime.now() - timedelta(days=random.randint(30, 1000))
        ))
    return customers

customer_schema = StructType([
    StructField("customer_id", StringType(), False),
    StructField("customer_name", StringType(), False),
    StructField("email", StringType(), False),
    StructField("region", StringType(), False),
    StructField("country", StringType(), False),
    StructField("segment", StringType(), False),
    StructField("status", StringType(), False),
    StructField("created_date", TimestampType(), False),
])

df_customers = spark.createDataFrame(generate_customers(), customer_schema)

# Helper function for table names
def get_table_name(table):
    if USE_UNITY_CATALOG:
        return f"{CATALOG}.{SCHEMA}.{table}"
    else:
        return f"{SCHEMA}.{table}"

# Save with Delta format (required for mirroring)
df_customers.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("customers"))

print(f"✅ Created customers table with {df_customers.count()} records")
display(df_customers.limit(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Products Table

# COMMAND ----------

products = [
    ("PROD001", "Cloud Compute", "Infrastructure", 1000.00, "Active"),
    ("PROD002", "Data Analytics", "Analytics", 2500.00, "Active"),
    ("PROD003", "Machine Learning", "AI/ML", 5000.00, "Active"),
    ("PROD004", "Data Storage", "Infrastructure", 500.00, "Active"),
    ("PROD005", "BI Dashboard", "Analytics", 1500.00, "Active"),
    ("PROD006", "IoT Platform", "IoT", 3000.00, "Active"),
    ("PROD007", "Security Suite", "Security", 2000.00, "Active"),
    ("PROD008", "API Gateway", "Integration", 800.00, "Active"),
    ("PROD009", "Dev Tools", "Development", 1200.00, "Active"),
    ("PROD010", "Support Premium", "Services", 10000.00, "Active"),
]

product_schema = StructType([
    StructField("product_id", StringType(), False),
    StructField("product_name", StringType(), False),
    StructField("category", StringType(), False),
    StructField("monthly_price", DoubleType(), False),
    StructField("status", StringType(), False),
])

df_products = spark.createDataFrame(products, product_schema)

df_products.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("products"))

print(f"✅ Created products table with {df_products.count()} records")
display(df_products)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Subscriptions Table

# COMMAND ----------

def generate_subscriptions(n=5000):
    subscriptions = []
    for i in range(n):
        start_date = datetime.now() - timedelta(days=random.randint(30, 365))
        subscriptions.append((
            f"SUB{i+1:08d}",
            f"CUST{random.randint(1, 1000):06d}",
            f"PROD{random.randint(1, 10):03d}",
            random.choice(["Monthly", "Annual"]),
            random.randint(1, 100),  # quantity
            start_date,
            start_date + timedelta(days=random.choice([30, 365])),
            random.choice(["Active", "Cancelled", "Expired", "Trial"]),
        ))
    return subscriptions

subscription_schema = StructType([
    StructField("subscription_id", StringType(), False),
    StructField("customer_id", StringType(), False),
    StructField("product_id", StringType(), False),
    StructField("billing_cycle", StringType(), False),
    StructField("quantity", IntegerType(), False),
    StructField("start_date", TimestampType(), False),
    StructField("end_date", TimestampType(), False),
    StructField("status", StringType(), False),
])

df_subscriptions = spark.createDataFrame(generate_subscriptions(), subscription_schema)

df_subscriptions.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("subscriptions"))

print(f"✅ Created subscriptions table with {df_subscriptions.count()} records")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Revenue Table

# COMMAND ----------

def generate_revenue(n=20000):
    revenue = []
    for i in range(n):
        invoice_date = datetime.now() - timedelta(days=random.randint(0, 365))
        revenue.append((
            f"INV{i+1:010d}",
            f"SUB{random.randint(1, 5000):08d}",
            f"CUST{random.randint(1, 1000):06d}",
            invoice_date,
            invoice_date + timedelta(days=30),
            builtins.round(random.uniform(100, 50000), 2),
            random.choice(["Paid", "Pending", "Overdue"]),
            random.choice(["USD", "EUR", "GBP", "AUD"]),
        ))
    return revenue

revenue_schema = StructType([
    StructField("invoice_id", StringType(), False),
    StructField("subscription_id", StringType(), False),
    StructField("customer_id", StringType(), False),
    StructField("invoice_date", TimestampType(), False),
    StructField("due_date", TimestampType(), False),
    StructField("amount", DoubleType(), False),
    StructField("payment_status", StringType(), False),
    StructField("currency", StringType(), False),
])

df_revenue = spark.createDataFrame(generate_revenue(), revenue_schema)

df_revenue.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("revenue"))

print(f"✅ Created revenue table with {df_revenue.count()} records")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Enable Change Data Feed
# MAGIC 
# MAGIC Required for real-time mirroring in Fabric.

# COMMAND ----------

# Enable Change Data Feed on all tables
tables = ["customers", "products", "subscriptions", "revenue"]

for table in tables:
    table_full = get_table_name(table)
    spark.sql(f"""
        ALTER TABLE {table_full}
        SET TBLPROPERTIES (delta.enableChangeDataFeed = true)
    """)
    print(f"✅ Enabled CDF on {table}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verify Table Properties

# COMMAND ----------

for table in tables:
    table_full = get_table_name(table)
    print(f"\n📋 Table: {table_full}")
    props = spark.sql(f"DESCRIBE DETAIL {table_full}").collect()[0]
    print(f"   Format: {props['format']}")
    print(f"   Location: {props['location']}")
    print(f"   Partitions: {props['partitionColumns']}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Grant Access for Mirroring
# MAGIC 
# MAGIC Configure external access for Microsoft Fabric.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Grant SELECT on schema to allow mirroring
# MAGIC -- In production, use specific service principal
# MAGIC -- GRANT SELECT ON SCHEMA main.fabric_mirror_demo TO `fabric-service-principal`;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC Created the following tables ready for Fabric mirroring:
# MAGIC 
# MAGIC | Table | Records | CDF Enabled |
# MAGIC |-------|---------|-------------|
# MAGIC | customers | 1,000 | ✅ |
# MAGIC | products | 10 | ✅ |
# MAGIC | subscriptions | 5,000 | ✅ |
# MAGIC | revenue | 20,000 | ✅ |
# MAGIC 
# MAGIC Next steps:
# MAGIC 1. Configure Fabric mirroring connection
# MAGIC 2. Create mirrored database in Fabric
# MAGIC 3. Verify data sync
