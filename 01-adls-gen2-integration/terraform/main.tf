terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.85.0"
    }
    azuread = {
      source  = "hashicorp/azuread"
      version = "~> 2.47.0"
    }
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.35.0"
    }
  }
}

provider "azurerm" {
  features {}
  skip_provider_registration = true
}

provider "azuread" {}

# Data sources
data "azurerm_client_config" "current" {}

data "azurerm_databricks_workspace" "existing" {
  name                = var.databricks_workspace_name
  resource_group_name = var.databricks_resource_group_name
}

provider "databricks" {
  host = data.azurerm_databricks_workspace.existing.workspace_url
}

# Use existing resource group
data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

# Azure Data Lake Storage Gen2 Account
resource "azurerm_storage_account" "adls" {
  name                     = var.storage_account_name
  resource_group_name      = data.azurerm_resource_group.main.name
  location                 = data.azurerm_resource_group.main.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  account_kind             = "StorageV2"
  is_hns_enabled           = true # Hierarchical namespace for ADLS Gen2
  min_tls_version          = "TLS1_2"

  blob_properties {
    delete_retention_policy {
      days = 7
    }
    container_delete_retention_policy {
      days = 7
    }
  }

  tags = var.tags
}

# Storage Containers for Medallion Architecture
resource "azurerm_storage_container" "raw" {
  name                  = "raw"
  storage_account_name  = azurerm_storage_account.adls.name
  container_access_type = "private"
}

resource "azurerm_storage_container" "processed" {
  name                  = "processed"
  storage_account_name  = azurerm_storage_account.adls.name
  container_access_type = "private"
}

resource "azurerm_storage_container" "curated" {
  name                  = "curated"
  storage_account_name  = azurerm_storage_account.adls.name
  container_access_type = "private"
}

# Service Principal for Databricks access
resource "azuread_application" "databricks_adls" {
  display_name = "sp-databricks-adls-${var.environment}"
  owners       = [data.azurerm_client_config.current.object_id]
}

resource "azuread_service_principal" "databricks_adls" {
  client_id                    = azuread_application.databricks_adls.client_id
  app_role_assignment_required = false
  owners                       = [data.azurerm_client_config.current.object_id]
}

resource "azuread_service_principal_password" "databricks_adls" {
  service_principal_id = azuread_service_principal.databricks_adls.id
  end_date_relative    = "8760h" # 1 year
}

# Assign Storage Blob Data Contributor role to Service Principal
resource "azurerm_role_assignment" "databricks_adls_contributor" {
  scope                = azurerm_storage_account.adls.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azuread_service_principal.databricks_adls.object_id
}

# Create Databricks secret scope for ADLS credentials
resource "databricks_secret_scope" "adls" {
  name = "adls-secrets"
}

resource "databricks_secret" "adls_client_id" {
  key          = "client-id"
  string_value = azuread_application.databricks_adls.client_id
  scope        = databricks_secret_scope.adls.name
}

resource "databricks_secret" "adls_client_secret" {
  key          = "client-secret"
  string_value = azuread_service_principal_password.databricks_adls.value
  scope        = databricks_secret_scope.adls.name
}

resource "databricks_secret" "adls_tenant_id" {
  key          = "tenant-id"
  string_value = data.azurerm_client_config.current.tenant_id
  scope        = databricks_secret_scope.adls.name
}

resource "databricks_secret" "adls_storage_account" {
  key          = "storage-account-name"
  string_value = azurerm_storage_account.adls.name
  scope        = databricks_secret_scope.adls.name
}
