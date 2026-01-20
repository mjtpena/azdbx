# Azure Data Factory Integration with Databricks

This module provisions Azure Data Factory (ADF) with integration to Azure Databricks, enabling orchestration of Databricks notebooks through ADF pipelines.

## Components Created

### Azure Data Factory
- **Name**: `adf-adbxdemo-001`
- **Authentication**: System Assigned Managed Identity (MSI)
- **Region**: Australia East

### Linked Service
- **Name**: `ls_databricks_demo`
- **Authentication**: MSI-based authentication to Databricks
- **Cluster**: Uses existing demo-cluster

### Pipelines

| Pipeline Name | Description |
|--------------|-------------|
| `pipeline_adls_gen2_integration` | Runs ADLS Gen2 setup notebook |
| `pipeline_cosmos_db_integration` | Runs Cosmos DB connection setup |
| `pipeline_azure_openai_integration` | Runs Azure OpenAI setup |
| `pipeline_master_demo_orchestration` | Orchestrates multiple notebooks in sequence |
| `pipeline_data_engineering_workflow` | Data engineering pipeline with parameters |

## Prerequisites

1. Azure Databricks workspace must exist
2. Demo cluster must be running
3. Notebooks must be deployed to `/Shared/azure-databricks-demos/`

## Deployment

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

## Running Pipelines

### Via Azure Portal
1. Navigate to Azure Data Factory
2. Open "Author & Monitor"
3. Go to "Monitor" > "Pipeline runs"
4. Click "Add trigger" > "Trigger now"

### Via Azure CLI
```bash
# Trigger a pipeline
az datafactory pipeline create-run \
  --resource-group rg-adbxdemo-australiaeast \
  --factory-name adf-adbxdemo-001 \
  --name pipeline_adls_gen2_integration

# Check pipeline run status
az datafactory pipeline-run show \
  --resource-group rg-adbxdemo-australiaeast \
  --factory-name adf-adbxdemo-001 \
  --run-id <run-id>
```

### Via PowerShell
```powershell
# Trigger pipeline
Invoke-AzDataFactoryV2Pipeline `
  -ResourceGroupName "rg-adbxdemo-australiaeast" `
  -DataFactoryName "adf-adbxdemo-001" `
  -PipelineName "pipeline_master_demo_orchestration"
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Azure Data Factory                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Linked Service (MSI Auth)                │   │
│  │                 ls_databricks_demo                    │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                     Pipelines                         │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │   │
│  │  │    ADLS     │  │   Cosmos    │  │   OpenAI    │   │   │
│  │  │  Pipeline   │  │  Pipeline   │  │  Pipeline   │   │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘   │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────────┐ │   │
│  │  │         Master Orchestration Pipeline           │ │   │
│  │  │  Step1 ──► Step2 ──► Step3                      │ │   │
│  │  └─────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                Azure Databricks Workspace                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                   demo-cluster                        │   │
│  │              (0119-131040-wwpcamjc)                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                           │                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              /Shared/azure-databricks-demos/          │   │
│  │  ├── 01-adls-gen2-integration/                       │   │
│  │  ├── 02-cosmosdb-nosql-integration/                  │   │
│  │  ├── 03-secrets-management/                          │   │
│  │  ├── 05-powerbi-integration/                         │   │
│  │  ├── 08-azure-openai-foundry/                        │   │
│  │  └── 09-unity-catalog-purview/                       │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Security

- ADF uses System Assigned Managed Identity
- MSI is granted Contributor role on Databricks workspace
- No secrets or tokens are stored in ADF
