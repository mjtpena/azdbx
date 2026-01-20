# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Secrets Best Practices
# MAGIC 
# MAGIC This notebook covers security best practices for managing secrets in Azure Databricks.

# COMMAND ----------

# MAGIC %md
# MAGIC ## ❌ Anti-Patterns (What NOT to do)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Never hardcode secrets

# COMMAND ----------

# ❌ BAD - Never do this!
# password = "MySecretPassword123!"
# api_key = "sk-abc123xyz"

# ✅ GOOD - Use secret scopes
password = dbutils.secrets.get(scope="demo-native-secrets", key="database-password")
api_key = dbutils.secrets.get(scope="demo-native-secrets", key="api-key")

print("Always retrieve secrets from secret scopes")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Never store secrets in notebooks

# COMMAND ----------

# ❌ BAD - Secrets in notebook variables
# secret_config = {
#     "password": "hardcoded_password",
#     "api_key": "hardcoded_key"
# }

# ✅ GOOD - Load from secure storage
secure_config = {
    "password": dbutils.secrets.get(scope="demo-native-secrets", key="database-password"),
    "api_key": dbutils.secrets.get(scope="demo-native-secrets", key="api-key")
}

print("Configuration loaded securely")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Never log or display secrets

# COMMAND ----------

# ❌ BAD - Attempting to display secrets
# print(f"My password is: {password}")
# spark.log.info(f"API key: {api_key}")

# ✅ GOOD - Secrets are automatically redacted
print(f"Password retrieved: {password}")  # Shows [REDACTED]
print("Secret loaded successfully")

# COMMAND ----------

# MAGIC %md
# MAGIC ## ✅ Best Practices

# COMMAND ----------

# MAGIC %md
# MAGIC ### 1. Use Environment-Specific Scopes

# COMMAND ----------

# Create separate scopes for each environment
# dev-secrets, staging-secrets, prod-secrets

def get_secret(key):
    """Get secret from appropriate environment scope"""
    # In production, this could be set by cluster environment variable
    environment = spark.conf.get("spark.databricks.clusterUsageTags.clusterOwnerOrgId", "dev")
    
    scope_mapping = {
        "dev": "demo-native-secrets",
        "staging": "staging-secrets",
        "prod": "prod-secrets"
    }
    
    scope = scope_mapping.get(environment, "demo-native-secrets")
    return dbutils.secrets.get(scope=scope, key=key)

# Usage
# password = get_secret("database-password")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 2. Implement Secret Caching (with TTL)

# COMMAND ----------

import time
from functools import lru_cache

class SecretCache:
    """Simple secret cache with time-to-live"""
    
    def __init__(self, ttl_seconds=300):
        self._cache = {}
        self._ttl = ttl_seconds
    
    def get_secret(self, scope, key):
        cache_key = f"{scope}:{key}"
        current_time = time.time()
        
        if cache_key in self._cache:
            value, timestamp = self._cache[cache_key]
            if current_time - timestamp < self._ttl:
                return value
        
        # Fetch fresh secret
        value = dbutils.secrets.get(scope=scope, key=key)
        self._cache[cache_key] = (value, current_time)
        return value
    
    def clear_cache(self):
        self._cache.clear()

# Usage
secret_cache = SecretCache(ttl_seconds=300)
# password = secret_cache.get_secret("demo-native-secrets", "database-password")

# COMMAND ----------

# MAGIC %md
# MAGIC ### 3. Use Secret Scopes in Spark Configurations

# COMMAND ----------

# Configure Spark with secrets for external services
def configure_storage_with_secrets(storage_account, scope="demo-keyvault-secrets"):
    """Configure ADLS Gen2 access using secrets"""
    
    client_id = dbutils.secrets.get(scope=scope, key="storage-client-id") if scope else None
    client_secret = dbutils.secrets.get(scope=scope, key="storage-client-secret") if scope else None
    tenant_id = dbutils.secrets.get(scope=scope, key="tenant-id") if scope else None
    
    if all([client_id, client_secret, tenant_id]):
        spark.conf.set(f"fs.azure.account.auth.type.{storage_account}.dfs.core.windows.net", "OAuth")
        spark.conf.set(f"fs.azure.account.oauth.provider.type.{storage_account}.dfs.core.windows.net", 
                       "org.apache.hadoop.fs.azurebfs.oauth2.ClientCredsTokenProvider")
        spark.conf.set(f"fs.azure.account.oauth2.client.id.{storage_account}.dfs.core.windows.net", client_id)
        spark.conf.set(f"fs.azure.account.oauth2.client.secret.{storage_account}.dfs.core.windows.net", client_secret)
        spark.conf.set(f"fs.azure.account.oauth2.client.endpoint.{storage_account}.dfs.core.windows.net", 
                       f"https://login.microsoftonline.com/{tenant_id}/oauth2/token")
        return True
    return False

# COMMAND ----------

# MAGIC %md
# MAGIC ### 4. Implement Least Privilege Access

# COMMAND ----------

# MAGIC %md
# MAGIC ```python
# MAGIC # Grant minimal permissions via Databricks CLI
# MAGIC 
# MAGIC # Give users READ-only access (most common)
# MAGIC databricks secrets put-acl --scope prod-secrets --principal users --permission READ
# MAGIC 
# MAGIC # Give specific group WRITE access
# MAGIC databricks secrets put-acl --scope prod-secrets --principal data-engineers --permission WRITE
# MAGIC 
# MAGIC # Give admins MANAGE access
# MAGIC databricks secrets put-acl --scope prod-secrets --principal admins --permission MANAGE
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ### 5. Audit Secret Access

# COMMAND ----------

# Enable audit logging for secret access
# This is configured at the workspace level through Azure Databricks diagnostic settings

# In Azure Monitor, you can query:
# AzureDatabricks
# | where Category == "secrets"
# | project TimeGenerated, OperationName, Identity, SourceIPAddress
# | order by TimeGenerated desc

print("Enable Azure Databricks diagnostic settings for audit logging")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Security Checklist
# MAGIC 
# MAGIC | ✅ | Practice |
# MAGIC |----|----------|
# MAGIC | ☐ | Use Key Vault-backed scopes for production |
# MAGIC | ☐ | Implement least-privilege access with ACLs |
# MAGIC | ☐ | Enable audit logging through Azure Monitor |
# MAGIC | ☐ | Rotate secrets regularly (automate with Key Vault) |
# MAGIC | ☐ | Use separate scopes per environment |
# MAGIC | ☐ | Never commit secrets to source control |
# MAGIC | ☐ | Use managed identities where possible |
# MAGIC | ☐ | Review secret access logs periodically |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC 1. **Always use secret scopes** - Never hardcode secrets
# MAGIC 2. **Prefer Key Vault-backed scopes** - Better security and compliance
# MAGIC 3. **Implement least privilege** - Only grant necessary permissions
# MAGIC 4. **Enable audit logging** - Track who accesses secrets
# MAGIC 5. **Rotate secrets regularly** - Use Key Vault's rotation features
