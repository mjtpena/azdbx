/**
 * Unity Catalog in Microsoft Purview Integration
 * 
 * This Terraform configuration creates:
 * - Microsoft Purview account
 * - Service Principal for Databricks-Purview integration
 * - Required role assignments
 */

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

data "azurerm_resource_group" "this" {
  name = var.resource_group_name
}

data "azurerm_databricks_workspace" "this" {
  name                = var.databricks_workspace_name
  resource_group_name = var.resource_group_name
}

# Use existing Microsoft Purview Account (tenant allows only one enterprise account)
# Purview data source not available in azurerm, using local values
locals {
  purview_account_name        = var.existing_purview_account_name
  purview_account_id          = "/subscriptions/${data.azurerm_client_config.current.subscription_id}/resourceGroups/${var.existing_purview_resource_group}/providers/Microsoft.Purview/accounts/${var.existing_purview_account_name}"
  purview_identity_principal  = var.existing_purview_principal_id
  purview_catalog_endpoint    = "https://${data.azurerm_client_config.current.tenant_id}-api.purview-service.microsoft.com/catalog"
  purview_scan_endpoint       = "https://${data.azurerm_client_config.current.tenant_id}-api.purview-service.microsoft.com/scan"
}

# Azure AD Application for Integration
resource "azuread_application" "purview_integration" {
  display_name = "${local.purview_account_name}-databricks-integration"
  owners       = [data.azurerm_client_config.current.object_id]

  required_resource_access {
    resource_app_id = "2ff814a6-3304-4ab8-85cb-cd0e6f879c1d" # Azure Databricks
    
    resource_access {
      id   = "739f35ec-7d96-4a77-9f6d-7b8a56c4c3f5" # user_impersonation
      type = "Scope"
    }
  }

  web {
    redirect_uris = ["https://purview.azure.com/oauth2/callback"]
  }
}

resource "azuread_service_principal" "purview_integration" {
  client_id                    = azuread_application.purview_integration.client_id
  app_role_assignment_required = false
  owners                       = [data.azurerm_client_config.current.object_id]
}

resource "azuread_service_principal_password" "purview_integration" {
  service_principal_id = azuread_service_principal.purview_integration.object_id
  display_name         = "purview-integration-secret"
  end_date_relative    = "8760h" # 1 year
}

# Role Assignments for Purview Managed Identity
resource "azurerm_role_assignment" "purview_reader" {
  scope                = data.azurerm_databricks_workspace.this.id
  role_definition_name = "Reader"
  principal_id         = local.purview_identity_principal
}

# Role assignment for Storage Account (for lineage capture)
resource "azurerm_role_assignment" "purview_storage_blob_reader" {
  count                = var.storage_account_id != "" ? 1 : 0
  scope                = var.storage_account_id
  role_definition_name = "Storage Blob Data Reader"
  principal_id         = local.purview_identity_principal
}

# Note: Purview Data Curator and Data Source Administrator roles must be assigned 
# through the Purview Governance Portal, not via Azure RBAC.
# Visit: https://Datachain.purview.azure.com to assign roles to the service principal.

# Databricks Provider Configuration
provider "databricks" {
  host = data.azurerm_databricks_workspace.this.workspace_url
}

# Databricks Secret Scope for Purview credentials
resource "databricks_secret_scope" "purview" {
  name = "microsoft-purview"
}

resource "databricks_secret" "purview_account_name" {
  key          = "account-name"
  string_value = local.purview_account_name
  scope        = databricks_secret_scope.purview.name
}

resource "databricks_secret" "purview_endpoint" {
  key          = "endpoint"
  string_value = "https://${local.purview_account_name}.purview.azure.com"
  scope        = databricks_secret_scope.purview.name
}

resource "databricks_secret" "purview_client_id" {
  key          = "client-id"
  string_value = azuread_application.purview_integration.client_id
  scope        = databricks_secret_scope.purview.name
}

resource "databricks_secret" "purview_client_secret" {
  key          = "client-secret"
  string_value = azuread_service_principal_password.purview_integration.value
  scope        = databricks_secret_scope.purview.name
}

resource "databricks_secret" "purview_tenant_id" {
  key          = "tenant-id"
  string_value = data.azurerm_client_config.current.tenant_id
  scope        = databricks_secret_scope.purview.name
}
