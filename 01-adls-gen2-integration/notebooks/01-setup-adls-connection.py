# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Setup ADLS Gen2 Connection
# MAGIC 
# MAGIC This notebook demonstrates different methods to connect Azure Databricks to Azure Data Lake Storage Gen2.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Method 1: Service Principal with OAuth 2.0 (Recommended for Production)

# COMMAND ----------

# Get credentials from Databricks secrets
storage_account_name = dbutils.secrets.get(scope="adls-secrets", key="storage-account-name")
client_id = dbutils.secrets.get(scope="adls-secrets", key="client-id")
client_secret = dbutils.secrets.get(scope="adls-secrets", key="client-secret")
tenant_id = dbutils.secrets.get(scope="adls-secrets", key="tenant-id")

# Configure Spark to use Service Principal authentication
spark.conf.set(f"fs.azure.account.auth.type.{storage_account_name}.dfs.core.windows.net", "OAuth")
spark.conf.set(f"fs.azure.account.oauth.provider.type.{storage_account_name}.dfs.core.windows.net", 
               "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
spark.conf.set(f"fs.azure.account.oauth2.client.id.{storage_account_name}.dfs.core.windows.net", client_id)
spark.conf.set(f"fs.azure.account.oauth2.client.secret.{storage_account_name}.dfs.core.windows.net", client_secret)
spark.conf.set(f"fs.azure.account.oauth2.client.endpoint.{storage_account_name}.dfs.core.windows.net", 
               f"https://login.microsoftonline.com/{tenant_id}/oauth2/token")

print(f"✅ Configured Service Principal authentication for storage account: {storage_account_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Method 2: Using Unity Catalog External Locations (Recommended with Unity Catalog)

# COMMAND ----------

# MAGIC %sql
# MAGIC -- First, create a storage credential (run once by admin)
# MAGIC -- CREATE STORAGE CREDENTIAL adls_credential
# MAGIC -- WITH (
# MAGIC --   AZURE_SERVICE_PRINCIPAL (
# MAGIC --     DIRECTORY_ID = '<tenant-id>',
# MAGIC --     APPLICATION_ID = '<client-id>',
# MAGIC --     CLIENT_SECRET = '<client-secret>'
# MAGIC --   )
# MAGIC -- );

# MAGIC -- Then create an external location
# MAGIC -- CREATE EXTERNAL LOCATION adls_raw_location
# MAGIC -- URL 'abfss://raw@<storage-account>.dfs.core.windows.net/'
# MAGIC -- WITH (STORAGE CREDENTIAL adls_credential);

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Connection

# COMMAND ----------

# Define container URLs
raw_container = f"abfss://raw@{storage_account_name}.dfs.core.windows.net/"
processed_container = f"abfss://processed@{storage_account_name}.dfs.core.windows.net/"
curated_container = f"abfss://curated@{storage_account_name}.dfs.core.windows.net/"

# Test listing files in raw container
try:
    files = dbutils.fs.ls(raw_container)
    print(f"✅ Successfully connected to raw container")
    print(f"   Files found: {len(files)}")
except Exception as e:
    print(f"❌ Connection failed: {str(e)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Sample Data

# COMMAND ----------

# Create sample DataFrame
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType, TimestampType
from datetime import datetime

# Sample sales data
sales_data = [
    (1, "Product A", 100, 29.99, datetime(2024, 1, 15)),
    (2, "Product B", 50, 49.99, datetime(2024, 1, 16)),
    (3, "Product C", 200, 9.99, datetime(2024, 1, 17)),
    (4, "Product A", 75, 29.99, datetime(2024, 1, 18)),
    (5, "Product D", 30, 99.99, datetime(2024, 1, 19)),
]

schema = StructType([
    StructField("sale_id", IntegerType(), False),
    StructField("product_name", StringType(), False),
    StructField("quantity", IntegerType(), False),
    StructField("unit_price", DoubleType(), False),
    StructField("sale_date", TimestampType(), False),
])

df_sales = spark.createDataFrame(sales_data, schema)
display(df_sales)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write Data to ADLS Gen2

# COMMAND ----------

# Write to raw container as Delta
df_sales.write \
    .format("delta") \
    .mode("overwrite") \
    .save(f"{raw_container}sales/")

print(f"✅ Data written to {raw_container}sales/")

# COMMAND ----------

# Verify the write
df_verify = spark.read.format("delta").load(f"{raw_container}sales/")
print(f"✅ Read back {df_verify.count()} records")
display(df_verify)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC In this notebook, we covered:
# MAGIC 1. **Service Principal Authentication** - Using OAuth 2.0 with Azure AD
# MAGIC 2. **Unity Catalog External Locations** - Centralized governance approach
# MAGIC 3. **Basic Read/Write Operations** - Testing connectivity with sample data
# MAGIC 
# MAGIC Next steps:
# MAGIC - Run `02-read-write-operations.py` for more advanced operations
# MAGIC - Run `03-medallion-architecture.py` to implement the medallion pattern
