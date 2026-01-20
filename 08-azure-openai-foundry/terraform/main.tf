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
    cognitive_account {
      purge_soft_delete_on_destroy = true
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

# Azure OpenAI Service
resource "azurerm_cognitive_account" "openai" {
  name                  = var.openai_account_name
  location              = var.openai_location # OpenAI may have limited region availability
  resource_group_name   = data.azurerm_resource_group.main.name
  kind                  = "OpenAI"
  sku_name              = "S0"
  custom_subdomain_name = var.openai_account_name

  network_acls {
    default_action = "Allow"
  }

  tags = var.tags
}

# GPT-4o Deployment (GlobalStandard for cross-region access)
resource "azurerm_cognitive_deployment" "gpt4" {
  name                 = "gpt-4o"
  cognitive_account_id = azurerm_cognitive_account.openai.id

  model {
    format  = "OpenAI"
    name    = "gpt-4o"
    version = "2024-08-06"
  }

  scale {
    type     = "GlobalStandard"
    capacity = 10
  }
}

# GPT-4o-mini Deployment (GlobalStandard for cross-region access)
resource "azurerm_cognitive_deployment" "gpt35" {
  name                 = "gpt-4o-mini"
  cognitive_account_id = azurerm_cognitive_account.openai.id

  model {
    format  = "OpenAI"
    name    = "gpt-4o-mini"
    version = "2024-07-18"
  }

  scale {
    type     = "GlobalStandard"
    capacity = 30
  }
}

# Text Embedding Deployment
resource "azurerm_cognitive_deployment" "embedding" {
  name                 = "text-embedding-ada-002"
  cognitive_account_id = azurerm_cognitive_account.openai.id

  model {
    format  = "OpenAI"
    name    = "text-embedding-ada-002"
    version = "2"
  }

  scale {
    type     = "Standard"
    capacity = 50
  }
}

# Create Databricks secret scope for Azure OpenAI
resource "databricks_secret_scope" "openai" {
  name = "azure-openai"
}

resource "databricks_secret" "openai_endpoint" {
  key          = "endpoint"
  string_value = azurerm_cognitive_account.openai.endpoint
  scope        = databricks_secret_scope.openai.name
}

resource "databricks_secret" "openai_key" {
  key          = "api-key"
  string_value = azurerm_cognitive_account.openai.primary_access_key
  scope        = databricks_secret_scope.openai.name
}

resource "databricks_secret" "openai_region" {
  key          = "region"
  string_value = var.openai_location
  scope        = databricks_secret_scope.openai.name
}
