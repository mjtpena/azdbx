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
  features {}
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

# Azure Cosmos DB Account
resource "azurerm_cosmosdb_account" "main" {
  name                = var.cosmos_account_name
  location            = data.azurerm_resource_group.main.location
  resource_group_name = data.azurerm_resource_group.main.name
  offer_type          = "Standard"
  kind                = "GlobalDocumentDB"

  consistency_policy {
    consistency_level       = "Session"
    max_interval_in_seconds = 5
    max_staleness_prefix    = 100
  }

  geo_location {
    location          = var.location
    failover_priority = 0
  }

  # Enable Analytical Storage for Synapse Link
  analytical_storage_enabled = true

  capabilities {
    name = "EnableServerless"
  }

  tags = var.tags
}

# Cosmos DB SQL Database
resource "azurerm_cosmosdb_sql_database" "main" {
  name                = var.database_name
  resource_group_name = data.azurerm_resource_group.main.name
  account_name        = azurerm_cosmosdb_account.main.name
}

# Container: Products
resource "azurerm_cosmosdb_sql_container" "products" {
  name                = "products"
  resource_group_name = data.azurerm_resource_group.main.name
  account_name        = azurerm_cosmosdb_account.main.name
  database_name       = azurerm_cosmosdb_sql_database.main.name
  partition_key_path  = "/category"

  indexing_policy {
    indexing_mode = "consistent"

    included_path {
      path = "/*"
    }

    excluded_path {
      path = "/\"_etag\"/?"
    }
  }

  analytical_storage_ttl = -1 # Enable analytical store
}

# Container: Orders
resource "azurerm_cosmosdb_sql_container" "orders" {
  name                = "orders"
  resource_group_name = data.azurerm_resource_group.main.name
  account_name        = azurerm_cosmosdb_account.main.name
  database_name       = azurerm_cosmosdb_sql_database.main.name
  partition_key_path  = "/customerId"

  indexing_policy {
    indexing_mode = "consistent"

    included_path {
      path = "/*"
    }
  }

  analytical_storage_ttl = -1
}

# Container: Customers
resource "azurerm_cosmosdb_sql_container" "customers" {
  name                = "customers"
  resource_group_name = data.azurerm_resource_group.main.name
  account_name        = azurerm_cosmosdb_account.main.name
  database_name       = azurerm_cosmosdb_sql_database.main.name
  partition_key_path  = "/region"

  indexing_policy {
    indexing_mode = "consistent"

    included_path {
      path = "/*"
    }
  }

  analytical_storage_ttl = -1
}

# Create Databricks secret scope for Cosmos DB
resource "databricks_secret_scope" "cosmos" {
  name = "cosmos-secrets"
}

resource "databricks_secret" "cosmos_endpoint" {
  key          = "endpoint"
  string_value = azurerm_cosmosdb_account.main.endpoint
  scope        = databricks_secret_scope.cosmos.name
}

resource "databricks_secret" "cosmos_key" {
  key          = "key"
  string_value = azurerm_cosmosdb_account.main.primary_key
  scope        = databricks_secret_scope.cosmos.name
}

resource "databricks_secret" "cosmos_database" {
  key          = "database"
  string_value = azurerm_cosmosdb_sql_database.main.name
  scope        = databricks_secret_scope.cosmos.name
}

# Install Cosmos DB Spark connector on existing cluster
data "databricks_cluster" "demo" {
  cluster_name = "demo-cluster"
}

resource "databricks_library" "cosmos_spark" {
  cluster_id = data.databricks_cluster.demo.id
  maven {
    coordinates = "com.azure.cosmos.spark:azure-cosmos-spark_3-4_2-12:4.25.0"
  }
}

