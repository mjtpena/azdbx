# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Databricks Native Secrets
# MAGIC 
# MAGIC This notebook demonstrates how to use Databricks native secret scopes.

# COMMAND ----------

# MAGIC %md
# MAGIC ## List Available Secret Scopes

# COMMAND ----------

# List all secret scopes
scopes = dbutils.secrets.listScopes()
for scope in scopes:
    print(f"Scope: {scope.name}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## List Secrets in a Scope

# COMMAND ----------

# List secrets in the native scope
native_scope = "demo-native-secrets"

try:
    secrets = dbutils.secrets.list(scope=native_scope)
    print(f"Secrets in '{native_scope}':")
    for secret in secrets:
        print(f"  - {secret.key}")
except Exception as e:
    print(f"Error: {str(e)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Retrieve Secrets

# COMMAND ----------

# Get a secret value
# Note: Secrets are redacted in notebook output for security

db_password = dbutils.secrets.get(scope=native_scope, key="database-password")
api_key = dbutils.secrets.get(scope=native_scope, key="api-key")

# Secrets appear as [REDACTED] in output
print(f"Database password: {db_password}")
print(f"API key: {api_key}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Using Secrets in Configurations
# MAGIC 
# MAGIC Secrets are commonly used for:
# MAGIC - Database connections
# MAGIC - API authentication
# MAGIC - Storage account keys

# COMMAND ----------

# Example: Using secret in JDBC connection
jdbc_url = f"jdbc:sqlserver://myserver.database.windows.net:1433;database=mydb"
jdbc_properties = {
    "user": "admin",
    "password": dbutils.secrets.get(scope=native_scope, key="database-password"),
    "driver": "com.microsoft.sqlserver.jdbc.SQLServerDriver"
}

print("JDBC configuration ready (password securely retrieved)")

# COMMAND ----------

# Example: Using secret for API calls
import requests

api_headers = {
    "Authorization": f"Bearer {dbutils.secrets.get(scope=native_scope, key='api-key')}",
    "Content-Type": "application/json"
}

print("API headers configured (key securely retrieved)")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create Secrets via CLI
# MAGIC 
# MAGIC You can also manage secrets using the Databricks CLI:
# MAGIC 
# MAGIC ```bash
# MAGIC # Create a secret scope
# MAGIC databricks secrets create-scope --scope my-scope
# MAGIC 
# MAGIC # Add a secret
# MAGIC databricks secrets put --scope my-scope --key my-secret --string-value "secret-value"
# MAGIC 
# MAGIC # List secrets
# MAGIC databricks secrets list --scope my-scope
# MAGIC 
# MAGIC # Delete a secret
# MAGIC databricks secrets delete --scope my-scope --key my-secret
# MAGIC 
# MAGIC # Delete a scope
# MAGIC databricks secrets delete-scope --scope my-scope
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## Secret ACLs (Access Control Lists)
# MAGIC 
# MAGIC Control who can access secrets:
# MAGIC 
# MAGIC | Permission | Description |
# MAGIC |------------|-------------|
# MAGIC | READ | Can read secret values |
# MAGIC | WRITE | Can create/update secrets |
# MAGIC | MANAGE | Full control including ACLs |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Best Practices
# MAGIC 
# MAGIC 1. **Never print or log secrets** - They are redacted automatically, but avoid displaying them
# MAGIC 2. **Use least-privilege access** - Only grant READ permission to users who need it
# MAGIC 3. **Rotate secrets regularly** - Update secrets periodically
# MAGIC 4. **Use descriptive key names** - Make it clear what the secret is for
# MAGIC 5. **Audit secret access** - Monitor who is accessing secrets
