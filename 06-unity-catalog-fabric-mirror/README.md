# 06 - Unity Catalog Mirror in Microsoft Fabric

This demo shows how to mirror Unity Catalog tables in Microsoft Fabric for seamless data sharing between Databricks and Fabric.

## 📋 Overview

Unity Catalog mirroring enables Microsoft Fabric to access Databricks tables without data movement, providing:
- Real-time access to Databricks data in Fabric
- Unified governance through Unity Catalog
- T-SQL query support via Fabric SQL endpoints
- Power BI DirectLake mode support

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Azure Databricks                                    │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                        Unity Catalog                                   │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐       │  │
│  │  │   my_catalog    │  │   my_catalog    │  │   my_catalog    │       │  │
│  │  │   .sales.orders │  │   .sales.items  │  │   .sales.custs  │       │  │
│  │  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘       │  │
│  │           └───────────────────┬┴───────────────────┘                  │  │
│  └───────────────────────────────┼───────────────────────────────────────┘  │
└──────────────────────────────────┼──────────────────────────────────────────┘
                                   │
                                   │ Delta Sharing / Mirroring
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Microsoft Fabric                                    │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                     Mirrored Database                                  │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐       │  │
│  │  │     orders      │  │      items      │  │    customers    │       │  │
│  │  │   (mirrored)    │  │   (mirrored)    │  │   (mirrored)    │       │  │
│  │  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘       │  │
│  │           └───────────────────┬┴───────────────────┘                  │  │
│  └───────────────────────────────┼───────────────────────────────────────┘  │
│                                  │                                           │
│  ┌───────────────────────────────▼───────────────────────────────────────┐  │
│  │              Fabric Analytics                                          │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                   │  │
│  │  │  Notebooks  │  │   Power BI  │  │   T-SQL     │                   │  │
│  │  │  (Spark)    │  │  DirectLake │  │  Endpoint   │                   │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘                   │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🚀 Setup Steps

### Prerequisites

1. Azure Databricks workspace with Unity Catalog
2. Microsoft Fabric capacity (F64 or higher recommended)
3. Azure AD permissions for cross-service access

### Step 1: Enable Unity Catalog for Mirroring

Configure Unity Catalog to allow external sharing.

### Step 2: Create Mirrored Database in Fabric

1. Open Microsoft Fabric workspace
2. Create new **Mirrored Database**
3. Select **Azure Databricks** as source
4. Authenticate and select catalog/schema

### Step 3: Configure Tables to Mirror

Select tables to mirror from Unity Catalog.

## 📓 Demo Notebooks

| Notebook | Description |
|----------|-------------|
| `01-prepare-unity-catalog-tables.py` | Create tables for mirroring |
| `02-verify-mirroring-setup.py` | Verify mirroring configuration |

## 📄 Documentation

| Document | Description |
|----------|-------------|
| `fabric-mirroring-guide.md` | Step-by-step setup guide |

## 🔧 Mirroring Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| **Snapshot** | Point-in-time copy | Historical analysis |
| **Continuous** | Real-time sync | Live dashboards |

## ⚠️ Important Notes

- Mirroring requires Unity Catalog (not Hive metastore)
- Tables must be Delta format
- Fabric capacity costs apply
- Some data types may need mapping

## 📤 Benefits

1. **No data movement** - Read directly from Databricks storage
2. **Unified governance** - Single source of truth
3. **T-SQL access** - Familiar SQL syntax in Fabric
4. **Power BI DirectLake** - Optimal BI performance
5. **Cost efficiency** - Avoid data duplication

## 🧹 Cleanup

To remove mirroring:
1. Delete mirrored database in Fabric
2. Revoke external access in Unity Catalog
