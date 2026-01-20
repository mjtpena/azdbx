# Power BI Connection Guide

## Step-by-Step: Connect Power BI to Azure Databricks

### Prerequisites

1. **Azure Databricks workspace** with SQL Warehouse
2. **Power BI Desktop** (latest version)
3. **Databricks ODBC driver** (or use Partner Connect)

---

## Method 1: Partner Connect (Recommended)

### Step 1: Access Partner Connect

1. Open your Azure Databricks workspace
2. Click on **Partner Connect** in the left sidebar
3. Find and select **Power BI**

### Step 2: Configure Connection

1. Select the SQL Warehouse to use
2. Choose the catalog and schema
3. Click **Connect to Power BI**

### Step 3: Open in Power BI

1. Download the generated `.pbids` file
2. Open it in Power BI Desktop
3. Authenticate with your Azure AD credentials

---

## Method 2: Direct Connection

### Step 1: Get Connection Details

From your Databricks workspace:

1. Go to **SQL Warehouses**
2. Select your warehouse
3. Click **Connection Details** tab
4. Copy the following:
   - **Server hostname**: `<workspace>.azuredatabricks.net`
   - **HTTP Path**: `/sql/1.0/warehouses/<warehouse-id>`

### Step 2: Install ODBC Driver

1. Download from: https://www.databricks.com/spark/odbc-drivers-download
2. Install the **Simba Spark ODBC Driver**

### Step 3: Connect from Power BI Desktop

1. Open Power BI Desktop
2. Click **Get Data** → **More...**
3. Select **Azure Databricks**
4. Enter connection details:

```
Server: <workspace>.azuredatabricks.net
HTTP Path: /sql/1.0/warehouses/<warehouse-id>
Data Connectivity mode: DirectQuery (recommended) or Import
```

### Step 4: Authentication

Choose one of:

**Option A: Azure Active Directory**
- Select **Azure Active Directory**
- Sign in with your Azure AD credentials

**Option B: Personal Access Token**
- Select **Personal Access Token**
- Enter your Databricks PAT

---

## Connection Settings

### DirectQuery vs Import

| Feature | DirectQuery | Import |
|---------|-------------|--------|
| Data freshness | Real-time | Scheduled refresh |
| Performance | Depends on warehouse | Fast (cached) |
| Data size | Unlimited | Limited by Power BI |
| Cost | Per-query compute | One-time load |

### Recommended Settings

```
Data Connectivity mode: DirectQuery
Connection timeout: 300 seconds
Command timeout: 300 seconds
Enable query folding: Yes
```

---

## Optimize Performance

### 1. Use Aggregation Tables

Instead of querying detailed fact tables, create pre-aggregated tables:

```sql
-- Create daily aggregation
CREATE TABLE catalog.schema.agg_daily_sales AS
SELECT 
    date,
    category,
    SUM(revenue) as total_revenue,
    COUNT(*) as transaction_count
FROM catalog.schema.fact_sales
GROUP BY date, category;
```

### 2. Enable Caching

In Power BI:
1. File → Options → Data Load
2. Enable **Cache data locally**

### 3. Limit Columns

Only select columns needed for your report:

```sql
SELECT date, category, revenue
FROM catalog.schema.fact_sales
-- Instead of SELECT *
```

### 4. Use Table Relationships

Define relationships in Power BI rather than using complex JOINs:

```
dim_date[date_key] → fact_sales[date_key]
dim_product[product_id] → fact_sales[product_id]
```

---

## Sample Power BI Measures

### DAX Measures

```dax
// Total Revenue
Total Revenue = SUM(fact_sales[net_amount])

// Year-over-Year Growth
YoY Growth = 
VAR CurrentYear = [Total Revenue]
VAR PreviousYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(dim_date[full_date]))
RETURN DIVIDE(CurrentYear - PreviousYear, PreviousYear)

// Average Order Value
Avg Order Value = AVERAGE(fact_sales[net_amount])

// Customer Count
Customer Count = DISTINCTCOUNT(fact_sales[customer_id])
```

---

## Troubleshooting

### Connection Errors

| Error | Solution |
|-------|----------|
| "Cannot connect to server" | Check warehouse is running |
| "Authentication failed" | Verify credentials/token |
| "ODBC driver not found" | Install Simba ODBC driver |
| "Query timeout" | Increase timeout, optimize query |

### Performance Issues

1. **Check SQL Warehouse size** - Scale up if needed
2. **Review query plan** - Optimize slow queries in Databricks
3. **Use aggregations** - Pre-aggregate data
4. **Enable incremental refresh** - For large datasets

---

## Security Best Practices

1. **Use Azure AD authentication** - More secure than PAT
2. **Implement row-level security** - In Databricks and Power BI
3. **Audit access** - Monitor who accesses data
4. **Use managed identities** - For automated refreshes
5. **Encrypt connections** - Always use HTTPS

---

## Refresh Configuration

### Scheduled Refresh (Import Mode)

1. Publish report to Power BI Service
2. Go to dataset settings
3. Configure scheduled refresh
4. Set up gateway if needed

### DirectQuery Refresh

No refresh needed - data is always live. Configure:
- Query timeout
- Maximum connections per data source
