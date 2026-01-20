# Microsoft Fabric Integration with Databricks Mirroring

This module provisions Microsoft Fabric resources and sets up mirroring from Azure Databricks Unity Catalog using the Fabric REST API with Service Principal authentication.

## 🎉 Fully Automated API-Based Setup

This module demonstrates a **fully automated** approach to setting up Databricks Unity Catalog mirroring in Microsoft Fabric **without requiring interactive portal authentication**. The key innovation is using Service Principal credentials for the Fabric connection.

### Key Components

1. **Service Principal**: Authenticates to Databricks workspace
2. **Fabric Connection**: Uses Service Principal credentials (not OAuth2)
3. **MirroredAzureDatabricksCatalog**: Created via REST API with `creationPayload`

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Azure Databricks                                │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │              Unity Catalog: dbw_adbxdemo_001                   │  │
│  │  ┌─────────────────────────────────────────────────────────┐  │  │
│  │  │           Schema: fabric_mirror_demo                     │  │  │
│  │  │  ┌─────────┐ ┌─────────┐ ┌──────────────┐ ┌─────────┐  │  │  │
│  │  │  │customers│ │products │ │subscriptions │ │ revenue │  │  │  │
│  │  │  └─────────┘ └─────────┘ └──────────────┘ └─────────┘  │  │  │
│  │  └─────────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                           Service Principal
                           Authentication
                                    │
                                    │ Mirroring (Shortcut-based)
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Microsoft Fabric                                │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                  Fabric Capacity (F2)                          │  │
│  │                    fcadbxdemo001                               │  │
│  │  ┌─────────────────────────────────────────────────────────┐  │  │
│  │  │           Workspace: Databricks-Mirror-Demo              │  │  │
│  │  │                                                          │  │  │
│  │  │  ┌──────────────────────────────────────────────────┐   │  │  │
│  │  │  │  MirroredAzureDatabricksCatalog (via REST API)   │   │  │  │
│  │  │  │  ┌─────────┐ ┌─────────┐ ┌──────────┐ ┌───────┐  │   │  │  │
│  │  │  │  │customers│ │products │ │subscript.│ │revenue│  │   │  │  │
│  │  │  │  └─────────┘ └─────────┘ └──────────┘ └───────┘  │   │  │  │
│  │  │  │           (Tables as OneLake Shortcuts)          │   │  │  │
│  │  │  └──────────────────────────────────────────────────┘   │  │  │
│  │  │                                                          │  │  │
│  │  │  ┌──────────────────────────────────────────────────┐   │  │  │
│  │  │  │        Lakehouse: lh_databricks_mirror            │   │  │  │
│  │  │  │         (For additional processing)               │   │  │  │
│  │  │  └──────────────────────────────────────────────────┘   │  │  │
│  │  └─────────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Resources Created

| Resource | Name | Description |
|----------|------|-------------|
| Fabric Capacity | fcadbxdemo001 | F2 SKU Fabric capacity |
| Fabric Workspace | Databricks-Mirror-Demo | Workspace for mirroring |
| Fabric Connection | Databricks-*-SP | Service Principal connection to Databricks |
| MirroredAzureDatabricksCatalog | (auto-generated) | Mirrored Unity Catalog |
| Lakehouse | lh_databricks_mirror | For additional data processing |

## Prerequisites

1. Azure Databricks workspace with Unity Catalog enabled
2. Tables created in Unity Catalog schema
3. Fabric admin permissions
4. Azure subscription with Fabric capacity quota

## Deployment

### Step 1: Deploy Terraform Infrastructure

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

This creates:
- Fabric Capacity (F2)
- Fabric Workspace
- Lakehouse

### Step 2: Run the Mirroring Setup Script

```powershell
cd ../scripts
.\setup-mirroring-with-sp.ps1 -Execute
```

This script:
1. Creates a Service Principal
2. Adds the SP to the Databricks workspace
3. Grants Unity Catalog permissions (USE_CATALOG, USE_SCHEMA, SELECT)
4. Creates a Fabric connection with SP credentials
5. Creates the MirroredAzureDatabricksCatalog via REST API

## API Details

### Create Fabric Connection with Service Principal

```json
POST https://api.fabric.microsoft.com/v1/connections

{
  "connectivityType": "ShareableCloud",
  "displayName": "Databricks-Connection-SP",
  "connectionDetails": {
    "type": "AzureDatabricksWorkspace",
    "creationMethod": "AzureDatabricksWorkspace.Actions",
    "parameters": [
      { "dataType": "Text", "name": "url", "value": "https://adb-xxx.azuredatabricks.net" }
    ]
  },
  "credentialDetails": {
    "singleSignOnType": "None",
    "connectionEncryption": "NotEncrypted",
    "credentials": {
      "credentialType": "ServicePrincipal",
      "servicePrincipalClientId": "<sp-app-id>",
      "servicePrincipalSecret": "<sp-secret>",
      "tenantId": "<tenant-id>"
    }
  }
}
```

### Create MirroredAzureDatabricksCatalog

```json
POST https://api.fabric.microsoft.com/v1/workspaces/{workspaceId}/mirroredAzureDatabricksCatalogs

{
  "displayName": "MyMirroredCatalog",
  "creationPayload": {
    "catalogName": "dbw_adbxdemo_001",
    "databricksWorkspaceConnectionId": "<connection-id>",
    "mirroringMode": "Full"
  }
}
```

## Variables

| Variable | Default | Description |
|----------|---------|-------------|
| fabric_admin_email | michael@datachain.consulting | Fabric capacity admin |
| databricks_catalog | dbw_adbxdemo_001 | Unity Catalog name |
| databricks_schema | fabric_mirror_demo | Schema to mirror |

## Mirroring Modes

| Mode | Description |
|------|-------------|
| Full | Mirror everything in the catalog (all schemas/tables) |
| Partial | Only selected schemas/tables are mirrored |

## Post-Deployment

1. Access Fabric portal: `https://app.fabric.microsoft.com`
2. Navigate to your workspace
3. Verify the MirroredAzureDatabricksCatalog item exists
4. Check sync status via the properties
5. Use SQL Endpoint to query mirrored tables

## Cost Considerations

- F2 SKU: ~$262/month (when running)
- Pause capacity when not in use to reduce costs
- Consider F4+ for production workloads

## Troubleshooting

### Service Principal Issues
- Ensure SP is added to Databricks workspace via SCIM API
- Grant USE_CATALOG, USE_SCHEMA, SELECT permissions
- Verify SP client secret hasn't expired

### Connection Test Fails
- Check Databricks workspace URL is correct
- Verify Service Principal credentials
- Ensure Databricks workspace is not behind private endpoint

### Mirroring Status: NotMirrored
- Wait for initial sync (can take several minutes)
- Check syncDetails.errorInfo for errors
- Verify Unity Catalog permissions

### Permission errors
- Fabric admin must have access to Unity Catalog
- Service principal needs SELECT on source tables
- Check EXTERNAL USE SCHEMA privilege if accessing data externally

## Key Learnings

1. **Service Principal > OAuth2**: Using Service Principal credentials avoids interactive authentication
2. **creationPayload API**: The `/mirroredAzureDatabricksCatalogs` endpoint supports `creationPayload` with `databricksWorkspaceConnectionId`
3. **Fabric Terraform Limitations**: The `fabric_mirrored_database` resource doesn't support Databricks as a source type
4. **REST API is the Way**: Full automation requires using Fabric REST APIs directly
