# Unity Catalog in Microsoft Purview

This demo shows how to integrate Azure Databricks Unity Catalog with Microsoft Purview for enterprise data governance.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Data Governance Flow                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────┐      ┌─────────────────────┐          │
│  │  Azure Databricks   │      │  Microsoft Purview  │          │
│  │                     │      │                     │          │
│  │  ┌───────────────┐  │      │  ┌───────────────┐  │          │
│  │  │ Unity Catalog │  │──────│  │ Data Map      │  │          │
│  │  │               │  │      │  │               │  │          │
│  │  │ • Catalogs    │  │      │  │ • Assets      │  │          │
│  │  │ • Schemas     │  │      │  │ • Lineage     │  │          │
│  │  │ • Tables      │  │      │  │ • Classifications│          │
│  │  │ • Columns     │  │      │  │ • Glossary    │  │          │
│  │  └───────────────┘  │      │  └───────────────┘  │          │
│  │                     │      │                     │          │
│  │  ┌───────────────┐  │      │  ┌───────────────┐  │          │
│  │  │   Lineage     │──│──────│──│ Data Lineage  │  │          │
│  │  │   Tracking    │  │      │  │  Visualization│  │          │
│  │  └───────────────┘  │      │  └───────────────┘  │          │
│  │                     │      │                     │          │
│  │  ┌───────────────┐  │      │  ┌───────────────┐  │          │
│  │  │ Column-Level  │──│──────│──│ Sensitivity   │  │          │
│  │  │  Tags/Labels  │  │      │  │   Labels      │  │          │
│  │  └───────────────┘  │      │  └───────────────┘  │          │
│  └─────────────────────┘      └─────────────────────┘          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

1. **Azure Databricks Workspace** (Premium SKU)
   - Unity Catalog enabled
   - External metastore configured

2. **Microsoft Purview Account**
   - Data Map collection created
   - Self-hosted integration runtime (optional for private endpoints)

3. **Azure AD App Registration**
   - Permissions for Databricks and Purview APIs

## Features Demonstrated

### 1. Metadata Synchronization
- Catalog, schema, and table metadata
- Column names and data types
- Table descriptions and comments

### 2. Data Lineage
- Table-to-table lineage
- Column-level lineage
- Transformation tracking

### 3. Classification & Labels
- Sensitivity labels
- Business glossary terms
- Custom classifications

### 4. Data Discovery
- Search across Databricks assets
- Explore data relationships
- View data quality metrics

## Folder Structure

```
09-unity-catalog-purview/
├── README.md
├── terraform/
│   ├── main.tf              # Purview account, Databricks connection
│   ├── variables.tf
│   └── outputs.tf
├── notebooks/
│   ├── 01-setup-purview-connection.py
│   ├── 02-push-metadata-to-purview.py
│   └── 03-lineage-and-classification.py
└── docs/
    └── purview-integration-guide.md
```

## Quick Start

### Step 1: Deploy Infrastructure
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

### Step 2: Configure Connection in Purview
1. Open Microsoft Purview Studio
2. Navigate to Data Map → Sources
3. Register Azure Databricks as a source
4. Configure scan rules

### Step 3: Run Demo Notebooks
Execute notebooks in order to set up and test the integration.

## Integration Methods

### Method 1: Native Purview Connector
Microsoft Purview provides a native connector for Azure Databricks Unity Catalog.

**Setup Steps:**
1. Register Databricks source in Purview
2. Configure authentication (Service Principal or OAuth)
3. Set up recurring scans

### Method 2: Apache Atlas API
Use Apache Atlas REST API for programmatic metadata push.

### Method 3: OpenLineage
Capture lineage events from Databricks jobs using OpenLineage protocol.

## Key Benefits

| Feature | Description |
|---------|-------------|
| **Unified Governance** | Single view of all data assets |
| **Automated Discovery** | Scan and catalog data automatically |
| **Lineage Tracking** | Understand data flow across systems |
| **Compliance** | Apply sensitivity labels and policies |
| **Collaboration** | Share glossary terms and definitions |

## Best Practices

1. **Scan Scheduling**: Configure regular scans during off-peak hours
2. **Classification Rules**: Use built-in rules for PII detection
3. **Glossary Management**: Maintain consistent business definitions
4. **Access Policies**: Leverage Purview policies for access control
5. **Lineage Capture**: Enable SQL lineage in Databricks clusters

## Resources

- [Microsoft Purview + Databricks Documentation](https://docs.microsoft.com/azure/purview/)
- [Unity Catalog External Connections](https://docs.databricks.com/data-governance/unity-catalog/)
- [Apache Atlas API Reference](https://atlas.apache.org/api/v2/)
- [OpenLineage Specification](https://openlineage.io/)
