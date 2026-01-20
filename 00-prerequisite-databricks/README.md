# 00 - Prerequisite: Azure Databricks Workspace

This module deploys the core Azure Databricks workspace that will be used by all other demos.

## 📋 What Gets Deployed

- Resource Group
- Azure Databricks Workspace (Premium SKU for Unity Catalog support)
- Managed Resource Group for Databricks
- Unity Catalog Metastore (optional)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Resource Group                        │
│  ┌───────────────────────────────────────────────────┐  │
│  │           Azure Databricks Workspace               │  │
│  │                (Premium SKU)                       │  │
│  │  ┌─────────────┐  ┌─────────────┐                 │  │
│  │  │   Control   │  │    Data     │                 │  │
│  │  │    Plane    │  │    Plane    │                 │  │
│  │  └─────────────┘  └─────────────┘                 │  │
│  └───────────────────────────────────────────────────┘  │
│                                                          │
│  ┌───────────────────────────────────────────────────┐  │
│  │         Managed Resource Group                     │  │
│  │  (VNet, NSG, Storage for DBFS)                    │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Deployment Steps

### 1. Initialize Terraform

```bash
terraform init
```

### 2. Create Variables File

Create a `terraform.tfvars` file:

```hcl
resource_group_name     = "rg-databricks-demo"
location                = "australiaeast"
databricks_workspace_name = "dbw-demo-aue"
databricks_sku          = "premium"
environment             = "demo"

tags = {
  Project     = "Databricks-Integration-Demos"
  Environment = "Demo"
  Owner       = "Your Name"
}
```

### 3. Plan and Apply

```bash
terraform plan -out=tfplan
terraform apply tfplan
```

### 4. Save Outputs

```bash
terraform output -json > ../outputs.json
```

## 📤 Outputs

| Output | Description |
|--------|-------------|
| `databricks_workspace_url` | URL to access the Databricks workspace |
| `databricks_workspace_id` | Azure Resource ID of the workspace |
| `databricks_host` | Databricks host URL for API calls |
| `managed_resource_group_name` | Name of the managed resource group |

## 🔧 Post-Deployment Configuration

### Create a Personal Access Token

1. Open the Databricks workspace URL
2. Navigate to User Settings > Developer > Access Tokens
3. Generate a new token and save it securely

### Configure Databricks CLI

```bash
databricks configure --token
# Workspace URL: <databricks_workspace_url from output>
# Token: <your personal access token>
```

### Enable Unity Catalog (if not using metastore)

```bash
# Unity Catalog requires additional setup through the account console
# https://accounts.azuredatabricks.net
```

## 🧹 Cleanup

```bash
terraform destroy
```

## ⚠️ Important Notes

- Premium SKU is required for Unity Catalog, Vector Search, and several other features
- The managed resource group is automatically created and managed by Azure
- Do not modify resources in the managed resource group directly
