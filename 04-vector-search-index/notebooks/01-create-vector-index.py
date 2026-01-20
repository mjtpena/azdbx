# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Create Vector Search Index
# MAGIC 
# MAGIC This notebook demonstrates how to create a Vector Search endpoint and index in Azure Databricks.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Prerequisites
# MAGIC 
# MAGIC - Unity Catalog enabled workspace
# MAGIC - Premium tier Databricks workspace
# MAGIC - Serverless compute enabled

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

# Install Vector Search SDK if needed
%pip install databricks-vectorsearch --quiet
dbutils.library.restartPython()

# COMMAND ----------

try:
    from databricks.vector_search.client import VectorSearchClient
    vsc = VectorSearchClient()
    print("✅ Vector Search client initialized")
except Exception as e:
    print(f"⚠️ Vector Search not available: {e}")
    print("This feature requires:")
    print("  - Unity Catalog enabled workspace")
    print("  - Premium tier Databricks workspace")
    print("  - Vector Search enabled in workspace")
    vsc = None

from pyspark.sql.functions import *
from pyspark.sql.types import *
import time

# Configuration - Check if Unity Catalog is available
try:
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

SCHEMA = "vector_search_demo"
TABLE_NAME = "documents"
ENDPOINT_NAME = "demo-vector-endpoint"
INDEX_NAME = f"{CATALOG}.{SCHEMA}.documents_index"

print("Configuration:")
print(f"  Catalog: {CATALOG} (Unity Catalog: {USE_UNITY_CATALOG})")
print(f"  Schema: {SCHEMA}")
print(f"  Table: {TABLE_NAME}")
print(f"  Endpoint: {ENDPOINT_NAME}")
print(f"  Vector Search Available: {vsc is not None}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Schema

# COMMAND ----------

# Create schema if not exists
if USE_UNITY_CATALOG:
    spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")
if USE_UNITY_CATALOG:
    spark.sql(f"USE SCHEMA {SCHEMA}")
print(f"✅ Schema {CATALOG}.{SCHEMA} ready")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Sample Documents Table

# COMMAND ----------

# Sample documents for vector search
documents = [
    (1, "Azure Databricks", "Azure Databricks is a data analytics platform optimized for the Microsoft Azure cloud services platform. It offers two environments: Azure Databricks Workspace and Azure Databricks SQL."),
    (2, "Delta Lake", "Delta Lake is an open-source storage layer that brings ACID transactions to Apache Spark and big data workloads. It provides reliability, quality, and performance for data lakes."),
    (3, "Unity Catalog", "Unity Catalog is a unified governance solution for data and AI on the lakehouse. It provides centralized access control, auditing, lineage, and data discovery."),
    (4, "MLflow", "MLflow is an open source platform for managing the end-to-end machine learning lifecycle. It includes experiment tracking, model packaging, and model deployment."),
    (5, "Vector Search", "Databricks Vector Search is a serverless similarity search engine that allows you to store and query embeddings. It supports real-time and batch updates."),
    (6, "Photon Engine", "Photon is the native vectorized query engine on Databricks, written from the ground up in C++. It provides significant performance improvements for SQL workloads."),
    (7, "Mosaic AI", "Mosaic AI provides a unified platform for building, deploying, and managing AI applications. It includes model serving, feature store, and model monitoring."),
    (8, "Data Engineering", "Databricks supports data engineering workflows with Apache Spark, Delta Lake, and orchestration tools. It enables building reliable data pipelines at scale."),
    (9, "Lakehouse Architecture", "The lakehouse architecture combines the best of data warehouses and data lakes. It provides data management features on low-cost object storage."),
    (10, "Real-time Analytics", "Databricks supports real-time analytics with Structured Streaming and Delta Live Tables. Process streaming data with exactly-once semantics."),
]

schema = StructType([
    StructField("id", IntegerType(), False),
    StructField("title", StringType(), False),
    StructField("content", StringType(), False),
])

df_documents = spark.createDataFrame(documents, schema)
display(df_documents)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Generate Embeddings
# MAGIC 
# MAGIC We'll use a Foundation Model endpoint to generate embeddings.

# COMMAND ----------

# For this demo, we'll use the BGE embedding model available in Databricks
# In production, you might use Azure OpenAI embeddings

from pyspark.sql.functions import pandas_udf, udf, concat, col, lit
from pyspark.sql.types import ArrayType, FloatType
import pandas as pd
import builtins  # Use builtins.hash() to avoid PySpark shadow

# Option 1: Use Databricks Foundation Model for embeddings
# This requires a model serving endpoint configured

# For demo purposes, let's create mock embeddings
# In production, replace with actual embedding generation

import numpy as np

def generate_mock_embedding(text, dim=1536):
    """Generate a mock embedding for demo purposes"""
    # In production, use actual embedding model
    np.random.seed(builtins.hash(text) % (2**32 - 1))
    return np.random.randn(dim).tolist()

# Create UDF for embedding generation
@udf(returnType=ArrayType(FloatType()))
def get_embedding(text):
    return generate_mock_embedding(text)

# Add embeddings to documents
df_with_embeddings = df_documents \
    .withColumn("text_for_embedding", concat(col("title"), lit(": "), col("content"))) \
    .withColumn("embedding", get_embedding(col("text_for_embedding")))

display(df_with_embeddings.select("id", "title", "embedding"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save to Delta Table with Change Data Feed

# COMMAND ----------

# Enable Change Data Feed (required for Delta Sync Index)
table_full_name = f"{SCHEMA}.{TABLE_NAME}" if not USE_UNITY_CATALOG else f"{CATALOG}.{SCHEMA}.{TABLE_NAME}"
df_with_embeddings.write \
    .format("delta") \
    .mode("overwrite") \
    .option("delta.enableChangeDataFeed", "true") \
    .saveAsTable(table_full_name)

print(f"✅ Table {table_full_name} created with Change Data Feed enabled")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Vector Search Endpoint

# COMMAND ----------

if vsc is None:
    print("⚠️ Vector Search not available - skipping endpoint creation")
    print("The demo data has been created successfully.")
    print("To use Vector Search, ensure:")
    print("  1. Unity Catalog is enabled")
    print("  2. Vector Search is enabled in workspace settings")
    print("  3. You have Premium tier workspace")
    dbutils.notebook.exit("Vector Search not available - demo data created successfully")

# Vector Search requires Unity Catalog - check if available
if not USE_UNITY_CATALOG:
    print("⚠️ Vector Search requires Unity Catalog, which is not enabled on this cluster.")
    print("\\n✅ Demo data has been created in hive_metastore.")
    print("\\nTo enable Vector Search:")
    print("  1. Enable Unity Catalog for your workspace")
    print("  2. Create a Unity Catalog-enabled cluster")
    print("  3. Re-run this notebook")
    dbutils.notebook.exit("Unity Catalog required for Vector Search - demo data created successfully")

# Check if endpoint exists
try:
    existing_endpoints = vsc.list_endpoints()
    endpoint_exists = any(ep.get('name') == ENDPOINT_NAME for ep in existing_endpoints.get('endpoints', []))
except Exception as e:
    print(f"⚠️ Could not list Vector Search endpoints: {e}")
    print("Vector Search may not be enabled in this workspace.")
    dbutils.notebook.exit("Vector Search not enabled - demo data created successfully")

if not endpoint_exists:
    print(f"Creating endpoint: {ENDPOINT_NAME}")
    try:
        vsc.create_endpoint(name=ENDPOINT_NAME, endpoint_type="STANDARD")
        print("✅ Endpoint creation initiated")
        
        # Wait for endpoint to be ready
        print("Waiting for endpoint to be ready...")
        while True:
            endpoint = vsc.get_endpoint(ENDPOINT_NAME)
            status = endpoint.get('endpoint_status', {}).get('state', 'UNKNOWN')
            print(f"  Status: {status}")
            if status == "ONLINE":
                break
            elif status in ["FAILED", "DELETED"]:
                raise Exception(f"Endpoint creation failed: {status}")
            time.sleep(30)
    except Exception as e:
        print(f"⚠️ Could not create endpoint: {e}")
        dbutils.notebook.exit("Vector Search endpoint creation failed - demo data created successfully")
else:
    print(f"✅ Endpoint {ENDPOINT_NAME} already exists")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Vector Search Index

# COMMAND ----------

# Create Delta Sync Index
source_table = f"{CATALOG}.{SCHEMA}.{TABLE_NAME}"

try:
    # Check if index exists
    existing_index = vsc.get_index(ENDPOINT_NAME, INDEX_NAME)
    print(f"Index {INDEX_NAME} already exists")
except:
    print(f"Creating index: {INDEX_NAME}")
    
    vsc.create_delta_sync_index(
        endpoint_name=ENDPOINT_NAME,
        index_name=INDEX_NAME,
        source_table_name=source_table,
        pipeline_type="TRIGGERED",  # or "CONTINUOUS" for real-time sync
        primary_key="id",
        embedding_dimension=1536,
        embedding_vector_column="embedding"
    )
    
    print("✅ Index creation initiated")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Wait for Index to be Ready

# COMMAND ----------

# Wait for index to sync
print("Waiting for index to sync...")
while True:
    index = vsc.get_index(ENDPOINT_NAME, INDEX_NAME)
    status = index.get('status', {}).get('ready', False)
    detailed_state = index.get('status', {}).get('detailed_state', 'UNKNOWN')
    print(f"  Ready: {status}, State: {detailed_state}")
    
    if status:
        break
    time.sleep(30)

print("✅ Index is ready for queries!")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Query

# COMMAND ----------

# Test similarity search
test_query = "How do I manage machine learning models?"
query_embedding = generate_mock_embedding(test_query)

# Search for similar documents
results = vsc.get_index(ENDPOINT_NAME, INDEX_NAME).similarity_search(
    query_vector=query_embedding,
    columns=["id", "title", "content"],
    num_results=3
)

print(f"Query: {test_query}")
print("\nTop 3 similar documents:")
for i, row in enumerate(results.get('result', {}).get('data_array', [])):
    print(f"\n{i+1}. {row[1]}")
    print(f"   {row[2][:100]}...")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC In this notebook, we:
# MAGIC 1. Created a schema in Unity Catalog
# MAGIC 2. Generated sample documents with embeddings
# MAGIC 3. Saved to Delta table with Change Data Feed
# MAGIC 4. Created a Vector Search endpoint
# MAGIC 5. Created a Delta Sync index
# MAGIC 6. Tested similarity search
# MAGIC 
# MAGIC Next: Run `02-query-vector-index.py` for more query examples.
