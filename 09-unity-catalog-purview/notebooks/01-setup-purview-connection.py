# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Setup Purview Connection
# MAGIC 
# MAGIC This notebook configures the connection between Azure Databricks and Microsoft Purview.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Install Dependencies

# COMMAND ----------

%pip install azure-identity azure-purview-catalog azure-purview-scanning azure-purview-administration pyapacheatlas
dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Get Credentials from Databricks Secrets

# COMMAND ----------

# Retrieve Purview credentials from secret scope
purview_account_name = dbutils.secrets.get(scope="microsoft-purview", key="account-name")
purview_endpoint = dbutils.secrets.get(scope="microsoft-purview", key="endpoint")
client_id = dbutils.secrets.get(scope="microsoft-purview", key="client-id")
client_secret = dbutils.secrets.get(scope="microsoft-purview", key="client-secret")
tenant_id = dbutils.secrets.get(scope="microsoft-purview", key="tenant-id")

print(f"✅ Retrieved credentials for Purview account: {purview_account_name}")
print(f"   Endpoint: {purview_endpoint}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Initialize Purview Clients

# COMMAND ----------

from azure.identity import ClientSecretCredential
from azure.purview.catalog import PurviewCatalogClient
from azure.purview.scanning import PurviewScanningClient
from azure.purview.administration.account import PurviewAccountClient

# Create credential
credential = ClientSecretCredential(
    tenant_id=tenant_id,
    client_id=client_id,
    client_secret=client_secret
)

# Initialize clients
catalog_client = PurviewCatalogClient(
    endpoint=purview_endpoint,
    credential=credential
)

scanning_client = PurviewScanningClient(
    endpoint=purview_endpoint,
    credential=credential
)

print("✅ Purview clients initialized")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Connection - List Collections

# COMMAND ----------

# List collections
try:
    collections = catalog_client.collection.list_collections()
    print("Available Collections:")
    for collection in collections:
        print(f"  - {collection.get('friendlyName', collection.get('name'))}")
except Exception as e:
    print(f"Error listing collections: {e}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## List Registered Data Sources

# COMMAND ----------

# List data sources
try:
    sources = scanning_client.data_sources.list_all()
    print("Registered Data Sources:")
    for source in sources:
        print(f"  - {source.get('name')}: {source.get('kind')}")
except Exception as e:
    print(f"Error listing sources: {e}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Register Azure Databricks as Data Source
# MAGIC 
# MAGIC **Note:** This step can also be done via the Purview Studio UI.

# COMMAND ----------

import json

def register_databricks_source(
    collection_name,
    source_name,
    workspace_url,
    subscription_id,
    resource_group,
    workspace_name
):
    """Register Azure Databricks as a data source in Purview"""
    
    body = {
        "kind": "AzureDatabricks",
        "name": source_name,
        "properties": {
            "collection": {
                "type": "CollectionReference",
                "referenceName": collection_name
            },
            "subscriptionId": subscription_id,
            "resourceGroup": resource_group,
            "location": "australiaeast",
            "workspaceUrl": workspace_url,
            "resourceName": workspace_name
        }
    }
    
    try:
        result = scanning_client.data_sources.create_or_update(
            data_source_name=source_name,
            body=body
        )
        return result
    except Exception as e:
        print(f"Error: {e}")
        return None

# Example registration (uncomment to use)
# result = register_databricks_source(
#     collection_name="your-collection",
#     source_name="databricks-unity-catalog",
#     workspace_url="adb-xxxxxxxxxxxx.x.azuredatabricks.net",
#     subscription_id="your-subscription-id",
#     resource_group="your-resource-group",
#     workspace_name="your-workspace-name"
# )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Scan Configuration

# COMMAND ----------

def create_databricks_scan(
    source_name,
    scan_name,
    credential_name
):
    """Create a scan configuration for Databricks"""
    
    body = {
        "kind": "AzureDatabricksMsi",  # Or AzureDatabricksCredential
        "name": scan_name,
        "properties": {
            "scanRulesetName": "AzureDatabricks",
            "scanRulesetType": "System",
            "collection": {
                "type": "CollectionReference",
                "referenceName": source_name
            }
        }
    }
    
    try:
        result = scanning_client.scans.create_or_update(
            data_source_name=source_name,
            scan_name=scan_name,
            body=body
        )
        return result
    except Exception as e:
        print(f"Error: {e}")
        return None

# COMMAND ----------

# MAGIC %md
# MAGIC ## Using PyApacheAtlas for Custom Types

# COMMAND ----------

from pyapacheatlas.auth import ServicePrincipalAuthentication
from pyapacheatlas.core import PurviewClient, AtlasEntity

# Initialize PyApacheAtlas client
auth = ServicePrincipalAuthentication(
    tenant_id=tenant_id,
    client_id=client_id,
    client_secret=client_secret
)

atlas_client = PurviewClient(
    account_name=purview_account_name,
    authentication=auth
)

print("✅ PyApacheAtlas client initialized")

# COMMAND ----------

# MAGIC %md
# MAGIC ## List Available Type Definitions

# COMMAND ----------

# Get Databricks-related types
types = atlas_client.get_all_typedefs()

databricks_types = [t for t in types.get("entityDefs", []) 
                    if "databricks" in t.get("name", "").lower()]

print("Databricks-related Type Definitions:")
for t in databricks_types:
    print(f"  - {t.get('name')}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Helper Class for Purview Integration

# COMMAND ----------

class PurviewHelper:
    """Helper class for Purview operations"""
    
    def __init__(self, catalog_client, atlas_client):
        self.catalog = catalog_client
        self.atlas = atlas_client
    
    def search_assets(self, query, limit=10):
        """Search for assets in Purview"""
        body = {
            "keywords": query,
            "limit": limit
        }
        return self.catalog.discovery.query(body)
    
    def get_asset_by_guid(self, guid):
        """Get asset details by GUID"""
        return self.catalog.entity.get_by_guid(guid)
    
    def get_lineage(self, guid, direction="BOTH", depth=3):
        """Get lineage for an asset"""
        return self.catalog.lineage.get_lineage_graph(
            guid=guid,
            direction=direction,
            depth=depth
        )
    
    def add_classification(self, guid, classification_name):
        """Add classification to an asset"""
        body = [{"typeName": classification_name}]
        return self.catalog.entity.add_classifications(guid, body)
    
    def get_glossary_terms(self):
        """List glossary terms"""
        return self.catalog.glossary.list_glossary_terms()

helper = PurviewHelper(catalog_client, atlas_client)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Test Asset Search

# COMMAND ----------

# Search for assets
try:
    results = helper.search_assets("table", limit=5)
    
    print("Search Results:")
    for item in results.get("value", []):
        print(f"  - {item.get('name')}: {item.get('qualifiedName')}")
        print(f"    Type: {item.get('entityType')}")
        print()
except Exception as e:
    print(f"Search error: {e}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC ✅ Retrieved Purview credentials from Databricks secrets  
# MAGIC ✅ Initialized Purview clients (Catalog, Scanning)  
# MAGIC ✅ Tested connection to Purview  
# MAGIC ✅ Listed collections and data sources  
# MAGIC ✅ Created helper class for Purview operations
