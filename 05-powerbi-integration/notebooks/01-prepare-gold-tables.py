# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Prepare Gold Tables for Power BI
# MAGIC 
# MAGIC This notebook creates optimized Gold layer tables for Power BI consumption.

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

# Configuration - Check if Unity Catalog is available
try:
    # Try Unity Catalog first
    spark.sql("SELECT current_catalog()")
    catalogs = [row[0] for row in spark.sql("SHOW CATALOGS").collect()]
    if "main" in catalogs:
        CATALOG = "main"
        USE_UNITY_CATALOG = True
    else:
        CATALOG = "hive_metastore"
        USE_UNITY_CATALOG = False
except:
    CATALOG = "hive_metastore"
    USE_UNITY_CATALOG = False

SCHEMA = "powerbi_demo"

# Create schema
if USE_UNITY_CATALOG:
    spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")
if USE_UNITY_CATALOG:
    spark.sql(f"USE SCHEMA {SCHEMA}")
print(f"✅ Schema {CATALOG}.{SCHEMA} ready (Unity Catalog: {USE_UNITY_CATALOG})")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Generate Sample Data

# COMMAND ----------

# Generate date dimension
def generate_date_dim(start_date, num_days=365):
    dates = []
    for i in range(num_days):
        d = start_date + timedelta(days=i)
        dates.append((
            int(d.strftime("%Y%m%d")),  # date_key
            d,  # full_date
            d.year,
            d.month,
            d.day,
            d.strftime("%B"),  # month_name
            d.strftime("%A"),  # day_name
            (d.month - 1) // 3 + 1,  # quarter
            d.isocalendar()[1],  # week_of_year
            1 if d.weekday() >= 5 else 0  # is_weekend
        ))
    return dates

date_schema = StructType([
    StructField("date_key", IntegerType(), False),
    StructField("full_date", DateType(), False),
    StructField("year", IntegerType(), False),
    StructField("month", IntegerType(), False),
    StructField("day", IntegerType(), False),
    StructField("month_name", StringType(), False),
    StructField("day_name", StringType(), False),
    StructField("quarter", IntegerType(), False),
    StructField("week_of_year", IntegerType(), False),
    StructField("is_weekend", IntegerType(), False),
])

df_date_dim = spark.createDataFrame(
    generate_date_dim(datetime(2024, 1, 1), 365),
    date_schema
)

display(df_date_dim.limit(10))

# COMMAND ----------

# Generate product dimension
products = [
    (1, "Surface Pro 9", "Laptops", "Microsoft", 1599.99),
    (2, "Surface Laptop 5", "Laptops", "Microsoft", 1299.99),
    (3, "MacBook Pro 14", "Laptops", "Apple", 1999.99),
    (4, "ThinkPad X1", "Laptops", "Lenovo", 1499.99),
    (5, "iPhone 15 Pro", "Phones", "Apple", 1199.99),
    (6, "Galaxy S24 Ultra", "Phones", "Samsung", 1099.99),
    (7, "Pixel 8 Pro", "Phones", "Google", 999.99),
    (8, "iPad Pro 12.9", "Tablets", "Apple", 1099.99),
    (9, "Galaxy Tab S9", "Tablets", "Samsung", 849.99),
    (10, "Surface Pro 9", "Tablets", "Microsoft", 1099.99),
    (11, "AirPods Pro", "Audio", "Apple", 249.99),
    (12, "Sony WH-1000XM5", "Audio", "Sony", 399.99),
    (13, "Xbox Series X", "Gaming", "Microsoft", 499.99),
    (14, "PlayStation 5", "Gaming", "Sony", 499.99),
    (15, "Nintendo Switch OLED", "Gaming", "Nintendo", 349.99),
]

product_schema = StructType([
    StructField("product_id", IntegerType(), False),
    StructField("product_name", StringType(), False),
    StructField("category", StringType(), False),
    StructField("brand", StringType(), False),
    StructField("unit_price", DoubleType(), False),
])

df_product_dim = spark.createDataFrame(products, product_schema)
display(df_product_dim)

# COMMAND ----------

# Generate customer dimension
def generate_customers(n=500):
    cities = ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide", "Canberra", "Hobart", "Darwin"]
    states = {"Sydney": "NSW", "Melbourne": "VIC", "Brisbane": "QLD", "Perth": "WA", 
              "Adelaide": "SA", "Canberra": "ACT", "Hobart": "TAS", "Darwin": "NT"}
    tiers = ["Bronze", "Silver", "Gold", "Platinum"]
    
    customers = []
    for i in range(n):
        city = random.choice(cities)
        customers.append((
            i + 1,
            f"Customer {i+1}",
            f"customer{i+1}@example.com",
            city,
            states[city],
            random.choice(tiers),
            random.randint(18, 70)
        ))
    return customers

customer_schema = StructType([
    StructField("customer_id", IntegerType(), False),
    StructField("customer_name", StringType(), False),
    StructField("email", StringType(), False),
    StructField("city", StringType(), False),
    StructField("state", StringType(), False),
    StructField("tier", StringType(), False),
    StructField("age", IntegerType(), False),
])

df_customer_dim = spark.createDataFrame(generate_customers(), customer_schema)
display(df_customer_dim.limit(10))

# COMMAND ----------

# Generate sales fact table
def generate_sales(n=10000):
    sales = []
    for i in range(n):
        sale_date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 364))
        product_id = random.randint(1, 15)
        quantity = random.randint(1, 5)
        
        sales.append((
            i + 1,
            int(sale_date.strftime("%Y%m%d")),
            random.randint(1, 500),  # customer_id
            product_id,
            quantity,
            builtins.round(random.uniform(0.9, 1.0), 2),  # discount_pct
            random.choice(["Online", "Store", "Partner"]),
            random.choice(["Credit Card", "PayPal", "Bank Transfer", "Cash"])
        ))
    return sales

sales_schema = StructType([
    StructField("sale_id", IntegerType(), False),
    StructField("date_key", IntegerType(), False),
    StructField("customer_id", IntegerType(), False),
    StructField("product_id", IntegerType(), False),
    StructField("quantity", IntegerType(), False),
    StructField("discount_pct", DoubleType(), False),
    StructField("channel", StringType(), False),
    StructField("payment_method", StringType(), False),
])

df_sales_fact = spark.createDataFrame(generate_sales(), sales_schema)
display(df_sales_fact.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Gold Tables

# COMMAND ----------

# Helper function for table names
def get_table_name(table):
    if USE_UNITY_CATALOG:
        return f"{CATALOG}.{SCHEMA}.{table}"
    else:
        return f"{SCHEMA}.{table}"

# Save dimension tables
df_date_dim.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("dim_date"))

df_product_dim.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("dim_product"))

df_customer_dim.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("dim_customer"))

print("✅ Dimension tables created")

# COMMAND ----------

# Create enriched fact table with denormalized fields for BI
df_sales_enriched = df_sales_fact \
    .join(df_product_dim, "product_id") \
    .join(df_date_dim, "date_key") \
    .join(df_customer_dim, "customer_id") \
    .withColumn("gross_amount", col("quantity") * col("unit_price")) \
    .withColumn("net_amount", col("gross_amount") * col("discount_pct")) \
    .withColumn("discount_amount", col("gross_amount") - col("net_amount")) \
    .select(
        "sale_id",
        "full_date",
        "year",
        "month",
        "month_name",
        "quarter",
        "customer_name",
        "city",
        "state",
        "tier",
        "product_name",
        "category",
        "brand",
        "quantity",
        "unit_price",
        "gross_amount",
        "discount_amount",
        "net_amount",
        "channel",
        "payment_method"
    )

df_sales_enriched.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("fact_sales"))

print(f"✅ Fact table created with {df_sales_enriched.count()} records")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Pre-Aggregated Tables

# COMMAND ----------

# Daily sales summary (for faster dashboard loading)
fact_sales_table = get_table_name("fact_sales")
df_daily_sales = spark.sql(f"""
    SELECT 
        full_date,
        year,
        month,
        month_name,
        quarter,
        category,
        brand,
        city,
        state,
        channel,
        COUNT(*) as transaction_count,
        SUM(quantity) as total_quantity,
        SUM(gross_amount) as total_gross_amount,
        SUM(net_amount) as total_net_amount,
        AVG(net_amount) as avg_order_value
    FROM {fact_sales_table}
    GROUP BY 
        full_date, year, month, month_name, quarter,
        category, brand, city, state, channel
""")

df_daily_sales.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("agg_daily_sales"))

print("✅ Daily sales aggregation created")

# COMMAND ----------

# Monthly sales summary
df_monthly_sales = spark.sql(f"""
    SELECT 
        year,
        month,
        month_name,
        quarter,
        category,
        brand,
        state,
        channel,
        COUNT(DISTINCT sale_id) as transaction_count,
        COUNT(DISTINCT customer_name) as unique_customers,
        SUM(quantity) as total_quantity,
        SUM(gross_amount) as total_gross_amount,
        SUM(net_amount) as total_net_amount,
        AVG(net_amount) as avg_order_value
    FROM {fact_sales_table}
    GROUP BY 
        year, month, month_name, quarter,
        category, brand, state, channel
""")

df_monthly_sales.write \
    .format("delta") \
    .mode("overwrite") \
    .saveAsTable(get_table_name("agg_monthly_sales"))

print("✅ Monthly sales aggregation created")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Verify Tables

# COMMAND ----------

# List all tables
schema_path = f"{CATALOG}.{SCHEMA}" if USE_UNITY_CATALOG else SCHEMA
tables = spark.sql(f"SHOW TABLES IN {schema_path}").collect()
print("Available tables for Power BI:")
for t in tables:
    table_name = get_table_name(t.tableName)
    count = spark.table(table_name).count()
    print(f"  • {t.tableName}: {count:,} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Sample Queries for Power BI

# COMMAND ----------

# Query 1: Monthly Revenue Trend
agg_monthly = get_table_name("agg_monthly_sales")
df_revenue_trend = spark.sql(f"""
    SELECT 
        year,
        month,
        month_name,
        SUM(total_net_amount) as revenue
    FROM {agg_monthly}
    GROUP BY year, month, month_name
    ORDER BY year, month
""")
print("Monthly Revenue Trend:")
display(df_revenue_trend)

# COMMAND ----------

# Query 2: Revenue by Category and Channel
df_category_channel = spark.sql(f"""
    SELECT 
        category,
        channel,
        SUM(total_net_amount) as revenue,
        SUM(total_quantity) as units_sold
    FROM {agg_monthly}
    GROUP BY category, channel
    ORDER BY revenue DESC
""")
print("Revenue by Category and Channel:")
display(df_category_channel)

# COMMAND ----------

# Query 3: Top 10 Customers
fact_sales = get_table_name("fact_sales")
df_top_customers = spark.sql(f"""
    SELECT 
        customer_name,
        city,
        tier,
        COUNT(*) as orders,
        SUM(net_amount) as total_spent
    FROM {fact_sales}
    GROUP BY customer_name, city, tier
    ORDER BY total_spent DESC
    LIMIT 10
""")
print("Top 10 Customers:")
display(df_top_customers)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC Created the following tables optimized for Power BI:
# MAGIC 
# MAGIC | Table | Type | Purpose |
# MAGIC |-------|------|---------|
# MAGIC | dim_date | Dimension | Date hierarchy |
# MAGIC | dim_product | Dimension | Product details |
# MAGIC | dim_customer | Dimension | Customer details |
# MAGIC | fact_sales | Fact | Detailed transactions |
# MAGIC | agg_daily_sales | Aggregate | Daily summaries |
# MAGIC | agg_monthly_sales | Aggregate | Monthly summaries |
# MAGIC 
# MAGIC Next: Connect Power BI using the SQL Warehouse connection.
