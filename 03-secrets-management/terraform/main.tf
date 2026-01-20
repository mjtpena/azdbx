terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.85.0"
    }
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.35.0"
    }
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }
  skip_provider_registration = true
}

data "azurerm_client_config" "current" {}

data "azurerm_databricks_workspace" "existing" {
  name                = var.databricks_workspace_name
  resource_group_name = var.databricks_resource_group_name
}

provider "databricks" {
  host = data.azurerm_databricks_workspace.existing.workspace_url
}

# Data source for existing Resource Group
data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

# Azure Key Vault
resource "azurerm_key_vault" "main" {
  name                        = var.key_vault_name
  location                    = data.azurerm_resource_group.main.location
  resource_group_name         = data.azurerm_resource_group.main.name
  enabled_for_disk_encryption = false
  tenant_id                   = data.azurerm_client_config.current.tenant_id
  soft_delete_retention_days  = 7
  purge_protection_enabled    = false
  sku_name                    = "standard"

  # Enable RBAC authorization
  enable_rbac_authorization = true

  network_acls {
    bypass         = "AzureServices"
    default_action = "Allow"
  }

  tags = var.tags
}

# Grant current user Key Vault Administrator role
resource "azurerm_role_assignment" "kv_admin" {
  scope                = azurerm_key_vault.main.id
  role_definition_name = "Key Vault Administrator"
  principal_id         = data.azurerm_client_config.current.object_id
}

# Sample secrets in Key Vault
resource "azurerm_key_vault_secret" "database_password" {
  name         = "database-password"
  value        = "SuperSecureP@ssw0rd123!"
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_role_assignment.kv_admin]
}

resource "azurerm_key_vault_secret" "api_key" {
  name         = "api-key"
  value        = "sk-demo-api-key-12345-abcde"
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_role_assignment.kv_admin]
}

resource "azurerm_key_vault_secret" "storage_connection_string" {
  name         = "storage-connection-string"
  value        = "DefaultEndpointsProtocol=https;AccountName=demoaccount;AccountKey=demokey123=="
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_role_assignment.kv_admin]
}

# Databricks Native Secret Scope
resource "databricks_secret_scope" "native" {
  name = "demo-native-secrets"
}

# Sample secrets in native scope
resource "databricks_secret" "native_db_password" {
  key          = "database-password"
  string_value = "NativeSecretP@ssw0rd!"
  scope        = databricks_secret_scope.native.name
}

resource "databricks_secret" "native_api_key" {
  key          = "api-key"
  string_value = "native-api-key-67890"
  scope        = databricks_secret_scope.native.name
}

# Databricks Key Vault-backed Secret Scope
resource "databricks_secret_scope" "keyvault" {
  name = "demo-keyvault-secrets"

  keyvault_metadata {
    resource_id = azurerm_key_vault.main.id
    dns_name    = azurerm_key_vault.main.vault_uri
  }
}

# Secret ACLs for native scope
resource "databricks_secret_acl" "native_read" {
  principal  = "users"
  permission = "READ"
  scope      = databricks_secret_scope.native.name
}

resource "databricks_secret_acl" "keyvault_read" {
  principal  = "users"
  permission = "READ"
  scope      = databricks_secret_scope.keyvault.name
}
