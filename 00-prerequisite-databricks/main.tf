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

# Data source to get current Azure client configuration
data "azurerm_client_config" "current" {}

# Data source for existing Resource Group
data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

# Azure Databricks Workspace
resource "azurerm_databricks_workspace" "main" {
  name                        = "dbw-${var.prefix}-001"
  resource_group_name         = data.azurerm_resource_group.main.name
  location                    = data.azurerm_resource_group.main.location
  sku                         = var.databricks_sku
  managed_resource_group_name = "rg-${var.prefix}-dbw-managed"

  public_network_access_enabled = true

  tags = var.tags
}

# Configure Databricks provider after workspace is created
provider "databricks" {
  host = azurerm_databricks_workspace.main.workspace_url
}

# Create an initial cluster for demos (Unity Catalog enabled)
resource "databricks_cluster" "demo_cluster" {
  cluster_name            = "demo-cluster"
  spark_version           = "14.3.x-scala2.12"
  node_type_id            = "Standard_D4s_v3"
  autotermination_minutes = 30
  data_security_mode      = "SINGLE_USER"  # Required for Unity Catalog

  autoscale {
    min_workers = 1
    max_workers = 4
  }

  azure_attributes {
    availability       = "ON_DEMAND_AZURE"
    first_on_demand    = 1
    spot_bid_max_price = -1
  }

  library {
    pypi {
      package = "azure-cosmos"
    }
  }

  library {
    pypi {
      package = "azure-storage-file-datalake"
    }
  }

  library {
    pypi {
      package = "openai"
    }
  }

  depends_on = [azurerm_databricks_workspace.main]
}

# Create a SQL Warehouse for BI workloads
resource "databricks_sql_endpoint" "demo_warehouse" {
  name             = "demo-sql-warehouse"
  cluster_size     = "2X-Small"
  max_num_clusters = 1
  auto_stop_mins   = 30

  warehouse_type = "PRO"

  tags {
    custom_tags {
      key   = "Environment"
      value = var.environment
    }
  }

  depends_on = [azurerm_databricks_workspace.main]
}
