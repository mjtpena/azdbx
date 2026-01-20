# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Query Vector Search Index
# MAGIC 
# MAGIC This notebook demonstrates various ways to query a Vector Search index.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient
import numpy as np

# Initialize client
vsc = VectorSearchClient()

# Configuration
ENDPOINT_NAME = "demo-vector-endpoint"
INDEX_NAME = "main.vector_search_demo.documents_index"

# Mock embedding function (replace with actual in production)
def generate_embedding(text, dim=1536):
    np.random.seed(hash(text) % (2**32 - 1))
    return np.random.randn(dim).tolist()

print(f"Connected to index: {INDEX_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Get Index Information

# COMMAND ----------

# Get index details
index = vsc.get_index(ENDPOINT_NAME, INDEX_NAME)
print("Index Information:")
print(f"  Name: {index.get('name')}")
print(f"  Status: {index.get('status')}")
print(f"  Primary Key: {index.get('primary_key')}")
print(f"  Embedding Dimension: {index.get('embedding_dimension')}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Basic Similarity Search

# COMMAND ----------

def search_documents(query_text, num_results=5):
    """Search for similar documents"""
    query_embedding = generate_embedding(query_text)
    
    results = vsc.get_index(ENDPOINT_NAME, INDEX_NAME).similarity_search(
        query_vector=query_embedding,
        columns=["id", "title", "content"],
        num_results=num_results
    )
    
    return results

# Test query
query = "What is Databricks used for?"
results = search_documents(query)

print(f"Query: {query}\n")
print("Results:")
for i, row in enumerate(results.get('result', {}).get('data_array', [])):
    score = row[-1] if len(row) > 3 else "N/A"
    print(f"\n{i+1}. [{row[0]}] {row[1]}")
    print(f"   Score: {score}")
    print(f"   Content: {row[2][:150]}...")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Search with Filters

# COMMAND ----------

# Search with metadata filters
query = "How do I work with data?"
query_embedding = generate_embedding(query)

# Filter by specific IDs
results = vsc.get_index(ENDPOINT_NAME, INDEX_NAME).similarity_search(
    query_vector=query_embedding,
    columns=["id", "title", "content"],
    filters={"id": (">=", 1), "id": ("<=", 5)},  # Only search first 5 documents
    num_results=3
)

print(f"Query with filter (id 1-5): {query}\n")
for i, row in enumerate(results.get('result', {}).get('data_array', [])):
    print(f"{i+1}. [{row[0]}] {row[1]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Batch Similarity Search

# COMMAND ----------

# Multiple queries at once
queries = [
    "How to manage ML models?",
    "What is a data lake?",
    "How to do real-time processing?"
]

print("Batch Search Results:")
print("=" * 60)

for query in queries:
    results = search_documents(query, num_results=2)
    print(f"\nQuery: {query}")
    for row in results.get('result', {}).get('data_array', []):
        print(f"  → {row[1]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Search with Score Threshold

# COMMAND ----------

def search_with_threshold(query_text, score_threshold=0.7, num_results=5):
    """Search with minimum score threshold"""
    query_embedding = generate_embedding(query_text)
    
    results = vsc.get_index(ENDPOINT_NAME, INDEX_NAME).similarity_search(
        query_vector=query_embedding,
        columns=["id", "title", "content"],
        num_results=num_results,
        score_threshold=score_threshold
    )
    
    return results

query = "Governance and security"
results = search_with_threshold(query, score_threshold=0.5)

print(f"Query with score threshold 0.5: {query}\n")
data = results.get('result', {}).get('data_array', [])
if data:
    for row in data:
        print(f"  → {row[1]} (score: {row[-1] if len(row) > 3 else 'N/A'})")
else:
    print("  No results above threshold")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Hybrid Search (Vector + Keyword)

# COMMAND ----------

# Note: Hybrid search may require specific index configuration
# This shows the concept

def hybrid_search(query_text, keyword_filter=None, num_results=5):
    """Combine vector search with keyword filtering"""
    query_embedding = generate_embedding(query_text)
    
    # Build filter if keyword provided
    filters = None
    if keyword_filter:
        filters = {"title LIKE": f"%{keyword_filter}%"}
    
    results = vsc.get_index(ENDPOINT_NAME, INDEX_NAME).similarity_search(
        query_vector=query_embedding,
        columns=["id", "title", "content"],
        filters=filters,
        num_results=num_results
    )
    
    return results

# Search with keyword filter
results = hybrid_search("data processing", keyword_filter="Delta")
print("Hybrid search: 'data processing' + keyword 'Delta'")
for row in results.get('result', {}).get('data_array', []):
    print(f"  → {row[1]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Search in SQL

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Vector search can also be called from SQL using ai_similarity_search
# MAGIC -- Note: This requires proper setup and may have different syntax
# MAGIC 
# MAGIC -- Example (syntax may vary):
# MAGIC -- SELECT * FROM ai_similarity_search(
# MAGIC --   index => 'main.vector_search_demo.documents_index',
# MAGIC --   query => 'What is Databricks?',
# MAGIC --   num_results => 5
# MAGIC -- )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Performance Tips
# MAGIC 
# MAGIC 1. **Batch queries** when possible to reduce latency
# MAGIC 2. **Use filters** to narrow search space
# MAGIC 3. **Adjust num_results** - fetch only what you need
# MAGIC 4. **Monitor endpoint metrics** for capacity planning
# MAGIC 5. **Consider index type** - TRIGGERED vs CONTINUOUS sync

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC Query types demonstrated:
# MAGIC - Basic similarity search
# MAGIC - Filtered search
# MAGIC - Batch search
# MAGIC - Threshold-based search
# MAGIC - Hybrid search concept
# MAGIC 
# MAGIC Next: Run `03-rag-application.py` to build a RAG application.
