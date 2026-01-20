# 04 - Vector Search Index

This demo shows how to create and query vector search indexes in Azure Databricks for semantic search and RAG applications.

## 📋 What Gets Deployed

- Databricks Vector Search endpoint
- Vector Search index
- Sample embeddings table
- Demo notebooks for indexing and querying

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Azure Databricks                                 │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                      Unity Catalog                                 │  │
│  │  ┌─────────────────────────────────────────────────────────────┐  │  │
│  │  │              Delta Table (Source)                            │  │  │
│  │  │  ┌─────────┐ ┌─────────┐ ┌───────────────────────────────┐  │  │  │
│  │  │  │   ID    │ │  Text   │ │        Embeddings             │  │  │  │
│  │  │  └─────────┘ └─────────┘ └───────────────────────────────┘  │  │  │
│  │  └──────────────────────────────┬──────────────────────────────┘  │  │
│  └─────────────────────────────────┼─────────────────────────────────┘  │
│                                    │                                     │
│  ┌─────────────────────────────────▼─────────────────────────────────┐  │
│  │                    Vector Search Endpoint                          │  │
│  │  ┌───────────────────────────────────────────────────────────┐    │  │
│  │  │                   Vector Search Index                      │    │  │
│  │  │         (Automatically synced from Delta table)            │    │  │
│  │  └───────────────────────────────────────────────────────────┘    │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

## 🚀 Deployment Steps

### 1. Prerequisites

- Unity Catalog enabled workspace
- Premium Databricks workspace
- Serverless compute enabled

### 2. Run Demo Notebooks

Import the notebooks from the `notebooks/` folder into your Databricks workspace.

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-create-vector-index.py` | Create Vector Search endpoint and index |
| `02-query-vector-index.py` | Query the vector index for similarity search |
| `03-rag-application.py` | Build a RAG application using vector search |

## 🔧 Vector Search Index Types

### 1. Delta Sync Index (Recommended)
- Automatically syncs with Delta table changes
- Supports Change Data Feed
- Best for dynamic data

### 2. Direct Vector Access Index
- Manual embedding management
- More control over embeddings
- Best for static data

## 📤 Key Concepts

| Concept | Description |
|---------|-------------|
| **Endpoint** | Compute resource for hosting vector indexes |
| **Index** | The actual vector search index |
| **Embedding** | Vector representation of text/data |
| **Similarity Search** | Finding nearest neighbors in vector space |

## ⚠️ Important Notes

- Vector Search requires Unity Catalog
- Endpoints may take a few minutes to provision
- Consider embedding dimensions (typically 1536 for OpenAI)
- Monitor costs - endpoints are compute resources

## 🧹 Cleanup

Delete endpoints and indexes through the Databricks UI or CLI to stop costs.
