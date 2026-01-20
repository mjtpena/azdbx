# Microsoft Purview Integration Guide

This guide provides step-by-step instructions for integrating Azure Databricks Unity Catalog with Microsoft Purview.

## Overview

Microsoft Purview is a unified data governance service that helps you manage and govern your on-premises, multi-cloud, and software-as-a-service (SaaS) data. When integrated with Azure Databricks Unity Catalog, it provides:

- **Centralized Data Catalog**: Discover and understand all your data assets
- **Data Lineage**: Track how data flows through your organization
- **Classification**: Automatically detect and classify sensitive data
- **Access Policies**: Manage who can access what data

## Prerequisites

### Azure Resources
- Azure Databricks workspace (Premium SKU) with Unity Catalog enabled
- Microsoft Purview account
- Azure AD tenant with admin access

### Permissions Required
- Purview Data Source Administrator (to register sources)
- Purview Data Curator (to manage assets)
- Databricks workspace admin access

## Step 1: Register Azure Databricks in Purview

### Via Purview Studio (Recommended)

1. **Open Microsoft Purview Studio**
   - Navigate to https://web.purview.azure.com
   - Sign in with your Azure AD credentials

2. **Navigate to Data Map**
   - Click on "Data map" in the left navigation
   - Select "Sources"

3. **Register Databricks Source**
   - Click "+ Register"
   - Search for "Azure Databricks"
   - Select "Azure Databricks (Unity Catalog)"

4. **Configure Source**
   ```
   Name: databricks-unity-catalog
   Azure subscription: <your-subscription>
   Databricks workspace: <your-workspace>
   Collection: <your-collection>
   ```

5. **Set Up Authentication**
   - Choose "Managed Identity" or "Service Principal"
   - For Service Principal, provide:
     - Application ID
     - Application Secret

### Via Terraform (see terraform/main.tf)

The Terraform configuration automatically:
- Creates a Service Principal for integration
- Stores credentials in Databricks secrets
- Sets up required role assignments

## Step 2: Configure Scans

### Create Scan Rule Set

1. In Purview Studio, go to "Data map" > "Scan rule sets"
2. Create a new rule set for Databricks
3. Configure:
   - Classification rules (PII detection, etc.)
   - File types to scan
   - Metadata extraction rules

### Create Scan

1. Navigate to your Databricks source
2. Click "New scan"
3. Configure scan settings:
   ```
   Scan name: unity-catalog-full-scan
   Scan type: Full scan
   Credential: <your-service-principal>
   Integration runtime: Azure AutoResolveIntegrationRuntime
   ```

4. Set scope:
   - Select specific catalogs/schemas/tables
   - Or scan entire Unity Catalog

5. Configure schedule:
   - **Daily**: For production environments
   - **Weekly**: For development environments
   - **On-demand**: For initial testing

## Step 3: Review Discovered Assets

### View in Data Catalog

1. Go to "Data catalog" in Purview Studio
2. Search for your Databricks assets
3. Review metadata:
   - Table schemas
   - Column data types
   - Classifications
   - Lineage

### Asset Structure

```
databricks://
└── <workspace>
    └── unity-catalog
        └── <catalog>
            └── <schema>
                └── <table>
                    └── <columns>
```

## Step 4: Configure Lineage Capture

### Option 1: Native Purview Lineage

Purview automatically captures lineage during scans when:
- Tables are created from other tables
- Views reference underlying tables
- Materialized views are refreshed

### Option 2: OpenLineage Integration

For more detailed lineage (including notebook transformations):

1. **Add OpenLineage JARs to cluster**
   ```
   io.openlineage:openlineage-spark:1.8.0
   ```

2. **Configure Spark**
   ```
   spark.extraListeners=io.openlineage.spark.agent.OpenLineageSparkListener
   spark.openlineage.transport.type=http
   spark.openlineage.transport.url=https://<purview-account>.purview.azure.com/proxy/api/lineage/v1
   spark.openlineage.transport.auth.type=apiKey
   spark.openlineage.transport.auth.apiKey=<api-key>
   ```

3. **Set namespace**
   ```
   spark.openlineage.namespace=databricks-<workspace-name>
   ```

### Option 3: REST API

Use Apache Atlas REST API to push custom lineage:

```python
from pyapacheatlas.core import AtlasProcess

process = AtlasProcess(
    name="my_transformation",
    typeName="Process",
    qualified_name="databricks://process/my_transformation",
    inputs=[source_entity],
    outputs=[target_entity]
)

client.upload_entities([process])
```

## Step 5: Apply Classifications

### Built-in Classifications

Purview provides 200+ built-in classifications for:
- Personal information (PII)
- Financial data
- Healthcare data (PHI)
- Government identifiers

### Custom Classifications

Create custom classifications for your business:

1. Go to "Data map" > "Classification rules"
2. Click "+ New"
3. Define pattern matching:
   ```json
   {
     "name": "COMPANY_CUSTOMER_ID",
     "description": "Internal customer identifier",
     "classificationRule": {
       "pattern": "CUST-[A-Z0-9]{8}"
     }
   }
   ```

### Apply Classifications

Classifications can be applied:
- **Automatically**: During scans based on rules
- **Manually**: In Purview Studio
- **Programmatically**: Via REST API

## Step 6: Manage Glossary Terms

### Create Business Glossary

1. Go to "Data catalog" > "Glossary"
2. Create a new glossary or use default
3. Add terms:
   ```
   Term: Customer Lifetime Value
   Definition: Total revenue expected from a customer over their relationship
   Status: Approved
   Owners: data-governance@company.com
   ```

### Link Terms to Assets

1. Open an asset in Purview Studio
2. Click "Edit"
3. Under "Glossary terms", add relevant terms
4. Save changes

## Step 7: Set Up Access Policies (Preview)

Microsoft Purview can now enforce access policies on Azure Databricks:

1. **Enable Data Owner Access**
   - In Purview Studio, enable access policies
   - Assign data owners to assets

2. **Create Policy**
   ```json
   {
     "name": "Marketing Data Access",
     "source": "databricks://main/marketing",
     "principals": ["marketing-analysts@company.com"],
     "permissions": ["Read"]
   }
   ```

3. **Enforcement**
   - Policies are pushed to Unity Catalog
   - Access is enforced at query time

## Best Practices

### Scanning
- Schedule scans during off-peak hours
- Use incremental scans for large catalogs
- Monitor scan success and failures

### Classification
- Review auto-classifications before approving
- Create custom rules for business-specific data
- Document classification rationale

### Lineage
- Enable column-level lineage for detailed tracking
- Use OpenLineage for notebook transformations
- Validate lineage accuracy regularly

### Governance
- Establish data ownership policies
- Create approval workflows for sensitive data access
- Regular audits of access and usage

## Troubleshooting

### Scan Failures

| Error | Solution |
|-------|----------|
| Authentication failed | Verify Service Principal credentials |
| Network timeout | Check firewall rules, consider Self-hosted IR |
| Missing metadata | Ensure Unity Catalog metastore is accessible |

### Lineage Issues

| Issue | Solution |
|-------|----------|
| Missing lineage | Check OpenLineage configuration |
| Broken lineage | Verify qualified names match |
| Duplicate assets | Check namespace configuration |

### Access Issues

| Issue | Solution |
|-------|----------|
| Policy not enforced | Check policy sync status |
| Unauthorized access | Verify principal membership |
| Stale permissions | Force policy refresh |

## Resources

- [Microsoft Purview Documentation](https://docs.microsoft.com/azure/purview/)
- [Unity Catalog Documentation](https://docs.databricks.com/data-governance/unity-catalog/)
- [OpenLineage Specification](https://openlineage.io/)
- [PyApacheAtlas Library](https://github.com/wjohnson/pyapacheatlas)
