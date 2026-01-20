# 05 - Power BI Integration

This demo shows how to integrate Azure Databricks with Power BI for business intelligence and reporting, including **automated deployment to Microsoft Fabric** using the PBIP (Power BI Project) format and REST APIs.

## 📋 Integration Methods

1. **PBIP + Fabric API (NEW!)** - Automated deployment using REST APIs
2. **Partner Connect** - One-click connection from Databricks
3. **SQL Warehouse ODBC/JDBC** - Direct connection to SQL Warehouse
4. **DirectQuery** - Real-time queries from Power BI
5. **Import Mode** - Data cached in Power BI

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Azure Databricks                                    │
│  ┌─────────────────────────────────────────────────────────────────────────┐│
│  │                        Unity Catalog                                     ││
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐         ││
│  │  │   customers     │  │   products      │  │   subscriptions │         ││
│  │  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘         ││
│  │           └───────────────────┬┴───────────────────┘                    ││
│  │                      ┌────────┴────────┐                                ││
│  │                      │     revenue     │                                ││
│  │                      └─────────────────┘                                ││
│  └───────────────────────────────┼─────────────────────────────────────────┘│
│                                  │                                           │
│  ┌───────────────────────────────▼─────────────────────────────────────────┐│
│  │                      Databricks SQL Warehouse                            ││
│  │                   (Serverless or Pro/Classic)                            ││
│  └───────────────────────────────┬─────────────────────────────────────────┘│
└──────────────────────────────────┼──────────────────────────────────────────┘
                                   │ DirectQuery
                                   │
┌──────────────────────────────────┼──────────────────────────────────────────┐
│                     Microsoft Fabric Workspace                               │
│  ┌───────────────────────────────▼─────────────────────────────────────────┐│
│  │                      Semantic Model (TMDL)                               ││
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    ││
│  │  │  customers  │  │  products   │  │subscriptions│  │   revenue   │    ││
│  │  │  (DirectQ)  │  │  (DirectQ)  │  │  (DirectQ)  │  │  (DirectQ)  │    ││
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘    ││
│  │  Measures: Total Customers, MRR, ARR, Total Revenue, Churn Rate...      ││
│  └───────────────────────────────┬─────────────────────────────────────────┘│
│                                  │                                           │
│  ┌───────────────────────────────▼─────────────────────────────────────────┐│
│  │                         Power BI Report                                  ││
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐         ││
│  │  │    Overview     │  │ Revenue Analysis│  │  Subscriptions  │         ││
│  │  │   Dashboard     │  │    Dashboard    │  │    Dashboard    │         ││
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘         ││
│  └─────────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start: Automated Deployment

### Prerequisites

1. Azure CLI authenticated (`az login`)
2. Fabric workspace created (from `11-fabric-mirroring` module)
3. Databricks SQL Warehouse available and running
4. Tables exist in Unity Catalog (customers, products, subscriptions, revenue)

### Deploy to Fabric

```powershell
# Navigate to this directory
cd 05-powerbi-integration

# Deploy using Azure CLI authentication
.\deploy-powerbi-to-fabric.ps1

# Or with custom parameters
.\deploy-powerbi-to-fabric.ps1 `
    -WorkspaceId "your-workspace-id" `
    -DatabricksServer "your-workspace.azuredatabricks.net" `
    -DatabricksHttpPath "/sql/1.0/warehouses/your-warehouse-id" `
    -DatabricksCatalog "your-catalog" `
    -DatabricksSchema "your-schema"
```

## 📁 PBIP Project Structure

The `pbip/` folder contains a Power BI Project in TMDL format:

```
pbip/
├── DatabricksDemo.SemanticModel/
│   ├── .platform                      # Fabric platform metadata
│   ├── definition.pbism               # Semantic model settings
│   ├── diagramLayout.json             # Model diagram
│   └── definition/                    # TMDL format
│       ├── database.tmdl              # Database settings
│       ├── model.tmdl                 # Model culture/settings
│       ├── expressions.tmdl           # Parameters (server, catalog, etc.)
│       ├── relationships.tmdl         # Table relationships
│       └── tables/
│           ├── customers.tmdl         # Customer table + measures
│           ├── products.tmdl          # Product table + measures
│           ├── subscriptions.tmdl     # Subscription table + measures
│           └── revenue.tmdl           # Revenue table + measures
│
└── DatabricksDemo.Report/
    ├── .platform                      # Fabric platform metadata
    ├── definition.pbir                # Report binding to model
    ├── report.json                    # Report pages and visuals
    └── StaticResources/
        └── RegisteredResources/
            └── reportExtendedInfo.json
```

## 📊 Semantic Model Features

### Tables
| Table | Description | DirectQuery |
|-------|-------------|-------------|
| `customers` | Customer master data | ✅ |
| `products` | Product catalog | ✅ |
| `subscriptions` | Customer subscriptions | ✅ |
| `revenue` | Revenue transactions | ✅ |

### Measures
| Measure | Formula | Table |
|---------|---------|-------|
| Total Customers | `COUNTROWS(customers)` | customers |
| Active Customers | `CALCULATE(COUNTROWS(customers), customers[is_active] = TRUE)` | customers |
| Total Lifetime Value | `SUM(customers[lifetime_value])` | customers |
| Total Products | `COUNTROWS(products)` | products |
| Total Subscriptions | `COUNTROWS(subscriptions)` | subscriptions |
| Active Subscriptions | `CALCULATE(COUNTROWS(...), status = "active")` | subscriptions |
| MRR | Monthly Recurring Revenue | subscriptions |
| ARR | `[MRR] * 12` | subscriptions |
| Churn Rate | Canceled / Total subscriptions | subscriptions |
| Total Revenue | `SUM(revenue[amount])` | revenue |
| Total Transactions | `COUNTROWS(revenue)` | revenue |
| YTD Revenue | `TOTALYTD(SUM(revenue[amount]), ...)` | revenue |

### Relationships
- `subscriptions[customer_id]` → `customers[customer_id]`
- `revenue[customer_id]` → `customers[customer_id]`
- `revenue[product_id]` → `products[product_id]`

## 📄 Report Pages

### 1. Overview Dashboard
- **KPI Cards**: Total Customers, Total Revenue, MRR, Total Products
- **Bar Chart**: Customers by Segment
- **Pie Chart**: MRR by Plan Type

### 2. Revenue Analysis
- **Table**: Customer revenue breakdown
- **Bar Chart**: Revenue by Payment Method
- **Clustered Bar**: Revenue & Transactions by Product Category

### 3. Subscription Analytics
- **KPI Cards**: ARR, Active Subscriptions, Churn Rate
- **Donut Chart**: Subscriptions by Status
- **Bar Chart**: MRR by Billing Cycle

## 🔧 Manual Setup (Alternative)

### Method 1: Partner Connect (Recommended for Desktop)

1. Open Databricks workspace
2. Navigate to **Partner Connect**
3. Select **Power BI**
4. Follow the setup wizard

### Method 2: Direct Connection

1. Get SQL Warehouse connection details
2. Install Databricks ODBC driver
3. Configure Power BI connection

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-prepare-gold-tables.py` | Create optimized tables for BI |

## 📄 Scripts

| Script | Description |
|--------|-------------|
| `deploy-powerbi-to-fabric.ps1` | Deploy PBIP to Fabric via REST API |
| `docs/powerbi-connection-guide.md` | Step-by-step manual setup |

## 🔧 Connection Details

```
Server: adb-7405610468438613.13.azuredatabricks.net
HTTP Path: /sql/1.0/warehouses/af0a86ba72e5ef65
Port: 443
Protocol: HTTPS
Authentication: Azure Active Directory, PAT, or Service Principal
Catalog: dbw_adbxdemo_001
Schema: fabric_mirror_demo
```

## ⚠️ Important Notes

### Before Running
- SQL Warehouse must be running for DirectQuery
- Tables must exist in Unity Catalog (run module 11 first)
- Fabric workspace needs capacity enabled

### Authentication
- The deployment script uses Azure CLI authentication by default
- For Service Principal, provide `-ServicePrincipalId` and `-ServicePrincipalSecret`
- Fabric service needs data source credentials configured after deployment

### DirectQuery Considerations
- Real-time queries to Databricks
- SQL Warehouse incurs costs when queried
- Consider serverless warehouse for cost optimization
- Use Import mode for large historical datasets

## 📤 Best Practices

1. **Use TMDL format** - Human-readable, Git-friendly, supports version control
2. **Create Gold layer tables** - Optimized for BI consumption
3. **Define measures in model** - Consistent calculations across reports
4. **Use parameters** - Easy environment switching (dev/prod)
5. **Set up relationships** - Enable cross-table filtering
6. **Monitor query performance** - Optimize slow DirectQuery patterns

## 🔄 CI/CD Integration

The PBIP format enables Git-based version control and CI/CD:

```yaml
# Example Azure DevOps Pipeline
trigger:
  branches:
    include:
      - main
  paths:
    include:
      - '05-powerbi-integration/pbip/**'

steps:
  - task: AzureCLI@2
    inputs:
      azureSubscription: 'your-subscription'
      scriptType: 'pscore'
      scriptPath: '05-powerbi-integration/deploy-powerbi-to-fabric.ps1'
```

## 📚 References

- [Fabric Semantic Model API](https://learn.microsoft.com/en-us/rest/api/fabric/semanticmodel/)
- [TMDL Overview](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview)
- [Power BI Desktop Projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [Azure Databricks Power BI Connector](https://learn.microsoft.com/en-us/power-query/connectors/databricks-azure)
