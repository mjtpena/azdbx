# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Azure Key Vault-Backed Secrets
# MAGIC 
# MAGIC This notebook demonstrates how to use Azure Key Vault-backed secret scopes.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Overview
# MAGIC 
# MAGIC Key Vault-backed secret scopes provide:
# MAGIC - Centralized secret management in Azure
# MAGIC - Integration with Azure RBAC
# MAGIC - Secret versioning and rotation
# MAGIC - Audit logging through Azure Monitor

# COMMAND ----------

# MAGIC %md
# MAGIC ## Access Key Vault Secrets

# COMMAND ----------

# Define the Key Vault-backed scope
keyvault_scope = "demo-keyvault-secrets"

# List secrets in Key Vault scope
try:
    secrets = dbutils.secrets.list(scope=keyvault_scope)
    print(f"Secrets in Key Vault scope '{keyvault_scope}':")
    for secret in secrets:
        print(f"  - {secret.key}")
except Exception as e:
    print(f"Error accessing Key Vault scope: {str(e)}")
    print("Ensure the Key Vault-backed scope is properly configured.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Retrieve Key Vault Secrets

# COMMAND ----------

# Get secrets from Key Vault
try:
    db_password = dbutils.secrets.get(scope=keyvault_scope, key="database-password")
    api_key = dbutils.secrets.get(scope=keyvault_scope, key="api-key")
    storage_conn = dbutils.secrets.get(scope=keyvault_scope, key="storage-connection-string")
    
    print("✅ Successfully retrieved secrets from Azure Key Vault")
    print(f"  Database password: {db_password}")  # Will show [REDACTED]
    print(f"  API key: {api_key}")  # Will show [REDACTED]
    print(f"  Storage connection: {storage_conn}")  # Will show [REDACTED]
except Exception as e:
    print(f"Error: {str(e)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Compare Native vs Key Vault Scopes

# COMMAND ----------

native_scope = "demo-native-secrets"

# Get the same secret type from both scopes
native_password = dbutils.secrets.get(scope=native_scope, key="database-password")
keyvault_password = dbutils.secrets.get(scope=keyvault_scope, key="database-password")

print("Secrets retrieved from both scopes:")
print(f"  Native scope: {native_password}")
print(f"  Key Vault scope: {keyvault_password}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Key Vault-Backed Scope via CLI
# MAGIC 
# MAGIC ```bash
# MAGIC # Create a Key Vault-backed secret scope
# MAGIC databricks secrets create-scope \
# MAGIC   --scope my-keyvault-scope \
# MAGIC   --scope-backend-type AZURE_KEYVAULT \
# MAGIC   --resource-id /subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.KeyVault/vaults/<vault-name> \
# MAGIC   --dns-name https://<vault-name>.vault.azure.net/
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## Practical Example: Storage Configuration

# COMMAND ----------

# Use Key Vault secret to configure storage access
storage_account = "mystorageaccount"

# In production, you would store these in Key Vault
# client_id = dbutils.secrets.get(scope=keyvault_scope, key="storage-client-id")
# client_secret = dbutils.secrets.get(scope=keyvault_scope, key="storage-client-secret")
# tenant_id = dbutils.secrets.get(scope=keyvault_scope, key="tenant-id")

# Configure Spark
# spark.conf.set(f"fs.azure.account.auth.type.{storage_account}.dfs.core.windows.net", "OAuth")
# spark.conf.set(f"fs.azure.account.oauth.provider.type.{storage_account}.dfs.core.windows.net", 
#                "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
# spark.conf.set(f"fs.azure.account.oauth2.client.id.{storage_account}.dfs.core.windows.net", client_id)
# spark.conf.set(f"fs.azure.account.oauth2.client.secret.{storage_account}.dfs.core.windows.net", client_secret)
# spark.conf.set(f"fs.azure.account.oauth2.client.endpoint.{storage_account}.dfs.core.windows.net", 
#                f"https://login.microsoftonline.com/{tenant_id}/oauth2/token")

print("Storage configuration example (uncomment to use)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key Vault Benefits
# MAGIC 
# MAGIC | Feature | Native Scope | Key Vault Scope |
# MAGIC |---------|--------------|-----------------|
# MAGIC | Secret Versioning | ❌ | ✅ |
# MAGIC | Automatic Rotation | ❌ | ✅ |
# MAGIC | Azure RBAC | ❌ | ✅ |
# MAGIC | Audit Logging | Limited | ✅ Full Azure Monitor |
# MAGIC | Centralized Management | ❌ | ✅ |
# MAGIC | Cross-Service Access | ❌ | ✅ |
# MAGIC | Compliance Features | Limited | ✅ |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Secret Rotation with Key Vault
# MAGIC 
# MAGIC Key Vault supports automatic secret rotation:
# MAGIC 
# MAGIC 1. **Set rotation policy** in Key Vault
# MAGIC 2. **Use latest version** - Databricks always retrieves the current version
# MAGIC 3. **No code changes needed** - Applications automatically get new secrets
# MAGIC 
# MAGIC ```python
# MAGIC # This always gets the latest version of the secret
# MAGIC current_password = dbutils.secrets.get(scope=keyvault_scope, key="database-password")
# MAGIC ```
