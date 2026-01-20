# Microsoft Fabric Mirroring Setup Guide

## Overview

Unity Catalog mirroring in Microsoft Fabric allows you to access Databricks data directly from Fabric without data movement.

---

## Prerequisites

1. **Azure Databricks**
   - Premium workspace
   - Unity Catalog enabled
   - Catalog admin permissions

2. **Microsoft Fabric**
   - Fabric capacity (F64 or higher)
   - Workspace admin permissions
   - Azure AD linked to Fabric tenant

3. **Network**
   - Network connectivity between services
   - Firewall rules configured

---

## Step 1: Prepare Databricks Unity Catalog

### 1.1 Create Catalog and Schema

```sql
-- Create catalog for mirroring
CREATE CATALOG IF NOT EXISTS fabric_data;

-- Create schema
CREATE SCHEMA IF NOT EXISTS fabric_data.sales;

-- Grant permissions
GRANT USAGE ON CATALOG fabric_data TO `fabric-users`;
GRANT SELECT ON SCHEMA fabric_data.sales TO `fabric-users`;
```

### 1.2 Create Tables with Delta Format

```sql
-- Tables must be Delta format
CREATE TABLE fabric_data.sales.customers (
    customer_id STRING,
    name STRING,
    email STRING,
    region STRING
) USING DELTA;
```

### 1.3 Enable Change Data Feed

```sql
-- Enable for real-time sync
ALTER TABLE fabric_data.sales.customers
SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
```

---

## Step 2: Configure External Access

### 2.1 Create Service Principal

In Azure Portal:
1. Go to Azure Active Directory
2. App Registrations → New Registration
3. Name: `fabric-databricks-mirror`
4. Create client secret

### 2.2 Grant Databricks Permissions

```sql
-- Grant to service principal
GRANT USAGE ON CATALOG fabric_data TO `<service-principal-id>`;
GRANT SELECT ON SCHEMA fabric_data.sales TO `<service-principal-id>`;
```

### 2.3 Configure External Location (if needed)

```sql
-- For external tables
CREATE EXTERNAL LOCATION fabric_location
URL 'abfss://container@storage.dfs.core.windows.net/path'
WITH (STORAGE CREDENTIAL fabric_credential);
```

---

## Step 3: Create Mirrored Database in Fabric

### 3.1 Open Microsoft Fabric

1. Navigate to [Microsoft Fabric](https://app.fabric.microsoft.com)
2. Select your workspace
3. Click **+ New** → **Mirrored Database**

### 3.2 Select Data Source

1. Choose **Azure Databricks** as source
2. Enter connection details:
   - Workspace URL: `https://<workspace>.azuredatabricks.net`
   - Catalog: `fabric_data`
   - Schema: `sales`

### 3.3 Authenticate

1. Select authentication method:
   - **Service Principal** (recommended for production)
   - **Personal Access Token** (for testing)

2. Enter credentials:
   - Client ID: `<service-principal-client-id>`
   - Client Secret: `<service-principal-secret>`
   - Tenant ID: `<azure-tenant-id>`

### 3.4 Select Tables

1. Browse available tables
2. Select tables to mirror:
   - ☑️ customers
   - ☑️ products
   - ☑️ subscriptions
   - ☑️ revenue

3. Configure sync mode:
   - **Snapshot**: One-time copy
   - **Continuous**: Real-time sync (recommended)

### 3.5 Complete Setup

1. Review configuration
2. Click **Create**
3. Wait for initial sync to complete

---

## Step 4: Verify Mirroring

### 4.1 Check Sync Status

In Fabric workspace:
1. Open mirrored database
2. View **Monitoring** tab
3. Check table sync status

### 4.2 Query Mirrored Data

Using SQL Endpoint:

```sql
-- Query mirrored table
SELECT TOP 100 *
FROM fabric_data_sales.customers;

-- Verify row count
SELECT COUNT(*) AS row_count
FROM fabric_data_sales.revenue;
```

### 4.3 Test Real-time Sync

1. Insert data in Databricks:
```sql
INSERT INTO fabric_data.sales.customers
VALUES ('CUST999', 'Test Customer', 'test@example.com', 'Test Region');
```

2. Query in Fabric:
```sql
SELECT * FROM fabric_data_sales.customers
WHERE customer_id = 'CUST999';
```

---

## Step 5: Use Mirrored Data

### 5.1 Power BI DirectLake

1. In Power BI Desktop, connect to **Fabric SQL Endpoint**
2. Select **DirectLake** connection mode
3. Choose mirrored tables
4. Build reports with real-time data

### 5.2 Fabric Notebooks

```python
# Read mirrored data in Fabric notebook
df = spark.sql("SELECT * FROM fabric_data_sales.customers")
display(df)
```

### 5.3 T-SQL Queries

```sql
-- Join across mirrored tables
SELECT 
    c.customer_name,
    c.region,
    SUM(r.amount) as total_revenue
FROM fabric_data_sales.customers c
JOIN fabric_data_sales.revenue r ON c.customer_id = r.customer_id
GROUP BY c.customer_name, c.region
ORDER BY total_revenue DESC;
```

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Connection failed | Invalid credentials | Verify service principal |
| Tables not showing | Permission denied | Grant SELECT on tables |
| Sync lag | Large data volume | Check Fabric capacity |
| Data mismatch | Schema changes | Refresh mirror config |

### Check Connectivity

```sql
-- In Databricks: Verify table accessibility
SHOW TABLES IN fabric_data.sales;

-- Check table properties
DESCRIBE EXTENDED fabric_data.sales.customers;
```

---

## Best Practices

1. **Use Change Data Feed** - Enable on all mirrored tables
2. **Optimize table size** - Partition large tables
3. **Monitor sync health** - Set up alerts for sync failures
4. **Control access** - Use least-privilege permissions
5. **Test updates** - Verify real-time sync working
6. **Plan capacity** - Size Fabric capacity appropriately

---

## Limitations

- Only Delta format tables supported
- Some complex data types may not map directly
- Real-time sync has slight latency (seconds to minutes)
- Fabric capacity costs apply for queries
- Cross-region mirroring may have higher latency
