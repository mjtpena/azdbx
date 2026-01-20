# 02 - Azure Cosmos DB for NoSQL Integration

This demo shows how to integrate Azure Databricks with Azure Cosmos DB for NoSQL API, featuring **two integration patterns**:

1. **Data Ingestion** - Write data from Databricks to Cosmos DB (OLTP)
2. **Analytical Storage** - Use Cosmos DB as a source for analytics via Synapse Link (OLAP)

## 📋 What Gets Deployed

- Azure Cosmos DB Account (NoSQL API, Serverless)
- Database: `ecommerce`
- Containers with Analytical Storage enabled:
  - `products` (partition key: `/category`)
  - `orders` (partition key: `/customerId`)
  - `customers` (partition key: `/region`)
- Databricks Secret Scope with credentials
- Cosmos DB Spark Connector installed on cluster

## 🏗️ Architecture

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                           Azure Databricks                                     │
│  ┌─────────────────────────────────────────────────────────────────────────┐  │
│  │                         Spark Cluster                                    │  │
│  │  ┌───────────────────────────────────────────────────────────────────┐  │  │
│  │  │            Azure Cosmos DB Spark Connector                         │  │  │
│  │  │     (com.azure.cosmos.spark:azure-cosmos-spark_3-4_2-12)          │  │  │
│  │  └───────────────────┬───────────────────────┬───────────────────────┘  │  │
│  └──────────────────────┼───────────────────────┼──────────────────────────┘  │
└─────────────────────────┼───────────────────────┼─────────────────────────────┘
                          │                       │
              ┌───────────┘                       └───────────┐
              │ WRITE (OLTP)                    READ (OLAP)   │
              ▼                                               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Azure Cosmos DB Account                              │
│  ┌─────────────────────────────┐    ┌─────────────────────────────────────┐ │
│  │    Transactional Store      │───▶│       Analytical Store              │ │
│  │    (Row-oriented)           │    │       (Column-oriented)             │ │
│  │                             │    │       Azure Synapse Link            │ │
│  │    - Low latency writes     │    │       - Complex aggregations        │ │
│  │    - Point queries          │    │       - No RU cost for queries      │ │
│  │    - CRUD operations        │    │       - Auto-sync (2-5 min)         │ │
│  └─────────────────────────────┘    └─────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🔄 Two Integration Patterns

### Pattern 1: Data Ingestion (Databricks → Cosmos DB)

Write data from Databricks into Cosmos DB for operational use:

```python
# Write to Cosmos DB (Transactional Store)
df.write \
    .format("cosmos.oltp") \
    .option("spark.cosmos.accountEndpoint", endpoint) \
    .option("spark.cosmos.accountKey", key) \
    .option("spark.cosmos.database", "ecommerce") \
    .option("spark.cosmos.container", "orders") \
    .option("spark.cosmos.write.strategy", "ItemOverwrite") \
    .mode("append") \
    .save()
```

**Use Cases:**
- ETL pipelines loading processed data
- Bulk data migrations
- Streaming ingestion from Event Hub/Kafka
- Batch updates from data warehouses

### Pattern 2: Analytical Storage (Cosmos DB → Databricks)

Query Cosmos DB data for analytics without impacting transactional workloads:

```python
# Read from Analytical Store (Synapse Link) - No RU cost!
df = spark.read \
    .format("cosmos.olap") \
    .option("spark.cosmos.accountEndpoint", endpoint) \
    .option("spark.cosmos.accountKey", key) \
    .option("spark.cosmos.database", "ecommerce") \
    .option("spark.cosmos.container", "orders") \
    .load()

# Run complex analytics
df.groupBy("status").agg(sum("total_amount")).show()
```

**Use Cases:**
- Real-time dashboards and BI
- Ad-hoc analytical queries
- Machine learning feature extraction
- Data lakehouse integration (Bronze layer)

## 🚀 Deployment Steps

### 1. Deploy Infrastructure

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

### 2. Run Demo Notebooks

Import notebooks from the `notebooks/` folder into your Databricks workspace.

## 📓 Demo Notebooks

| Notebook | Description | Pattern |
|----------|-------------|---------|
| `01-cosmos-connection-setup.py` | Configure Cosmos DB Spark connector | Setup |
| `02-read-write-operations.py` | Basic CRUD operations | Both |
| `03-change-feed-processing.py` | Process Cosmos DB change feed | Ingestion |
| `04-data-ingestion-pipeline.py` | **Batch & streaming ingestion patterns** | **Ingestion** |
| `05-analytical-storage-synapse-link.py` | **Analytics with Synapse Link** | **Analytics** |

## 🔧 Write Strategies

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `ItemAppend` | Insert only, fail if exists | New records |
| `ItemOverwrite` | Upsert (update or insert) | Sync/updates |
| `ItemOverwriteIfNotModified` | Optimistic concurrency | Concurrent writes |
| `ItemDelete` | Delete items | Cleanup |
| `ItemDeleteIfNotModified` | Conditional delete | Safe deletes |

## 📊 OLTP vs OLAP Comparison

| Aspect | OLTP (`cosmos.oltp`) | OLAP (`cosmos.olap`) |
|--------|---------------------|----------------------|
| **Storage** | Row-oriented | Column-oriented |
| **Optimized for** | Point queries, CRUD | Aggregations, scans |
| **RU Cost** | Yes (provisioned) | No |
| **Latency** | Milliseconds | Seconds |
| **Data Freshness** | Real-time | 2-5 min sync |
| **Use Case** | Transactions | Analytics |

## 📤 Outputs

| Output | Description |
|--------|-------------|
| `cosmos_endpoint` | Cosmos DB account endpoint |
| `cosmos_database_name` | Name of the database |
| `cosmos_container_names` | Names of containers created |
| `databricks_secret_scope` | Secret scope name |

## ⚠️ Important Notes

- **Analytical Storage** must be enabled on containers (done via Terraform)
- **Synapse Link** provides zero-ETL analytics on operational data
- Use `cosmos.olap` for analytics, `cosmos.oltp` for transactions
- Partition keys should align with query patterns
- Consider serverless vs provisioned throughput based on workload

## 🧹 Cleanup

```bash
cd terraform
terraform destroy
```
