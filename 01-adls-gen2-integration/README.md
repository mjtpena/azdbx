# 01 - Azure Data Lake Storage Gen2 Integration

This demo shows how to integrate Azure Databricks with Azure Data Lake Storage Gen2 for scalable data lake operations.

## 📋 What Gets Deployed

- Azure Storage Account with Hierarchical Namespace (ADLS Gen2)
- Storage Containers for raw, processed, and curated data zones
- Service Principal for authentication
- Storage access configuration in Databricks

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Azure Databricks                             │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    Spark Cluster                         │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │    │
│  │  │    Read     │  │  Transform  │  │    Write    │      │    │
│  │  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘      │    │
│  └─────────┼────────────────┼────────────────┼──────────────┘    │
└────────────┼────────────────┼────────────────┼──────────────────┘
             │                │                │
             ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│              Azure Data Lake Storage Gen2                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │    raw/     │  │  processed/ │  │   curated/  │              │
│  │  (Bronze)   │  │   (Silver)  │  │   (Gold)    │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Deployment Steps

### 1. Deploy Infrastructure

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

### 2. Configure Databricks Connection

The Terraform will automatically create the necessary secrets and mount points.

### 3. Run Demo Notebooks

Import the notebooks from the `notebooks/` folder into your Databricks workspace.

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-setup-adls-connection.py` | Configure ADLS connection using different auth methods |
| `02-read-write-operations.py` | Basic read/write operations with Delta Lake |
| `03-medallion-architecture.py` | Implement Bronze/Silver/Gold medallion pattern |

## 🔐 Authentication Methods

### 1. Service Principal (Recommended for Production)

```python
spark.conf.set("fs.azure.account.auth.type.<storage-account>.dfs.core.windows.net", "OAuth")
spark.conf.set("fs.azure.account.oauth.provider.type.<storage-account>.dfs.core.windows.net", 
               "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
spark.conf.set("fs.azure.account.oauth2.client.id.<storage-account>.dfs.core.windows.net", "<client-id>")
spark.conf.set("fs.azure.account.oauth2.client.secret.<storage-account>.dfs.core.windows.net", "<client-secret>")
spark.conf.set("fs.azure.account.oauth2.client.endpoint.<storage-account>.dfs.core.windows.net", 
               "https://login.microsoftonline.com/<tenant-id>/oauth2/token")
```

### 2. Unity Catalog External Location (Recommended)

```sql
CREATE EXTERNAL LOCATION adls_location
URL 'abfss://container@storageaccount.dfs.core.windows.net/'
WITH (STORAGE CREDENTIAL adls_credential);
```

### 3. Access Key (Development Only)

```python
spark.conf.set("fs.azure.account.key.<storage-account>.dfs.core.windows.net", "<access-key>")
```

## 📤 Outputs

| Output | Description |
|--------|-------------|
| `storage_account_name` | Name of the ADLS Gen2 storage account |
| `storage_account_primary_dfs_endpoint` | Primary DFS endpoint URL |
| `container_names` | Names of created containers |

## 🧹 Cleanup

```bash
cd terraform
terraform destroy
```
