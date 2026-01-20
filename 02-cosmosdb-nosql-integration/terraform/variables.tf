variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
  default     = "rg-adbxdemo-australiaeast"
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "australiaeast"
}

variable "cosmos_account_name" {
  description = "Name of the Cosmos DB account (must be globally unique)"
  type        = string
  default     = "cosmos-adbxdemo-001"
}

variable "database_name" {
  description = "Name of the Cosmos DB database"
  type        = string
  default     = "ecommerce"
}

variable "databricks_workspace_name" {
  description = "Name of the existing Databricks workspace"
  type        = string
  default     = "dbw-adbxdemo-001"
}

variable "databricks_resource_group_name" {
  description = "Resource group of the existing Databricks workspace"
  type        = string
  default     = "rg-adbxdemo-australiaeast"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "demo"
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "Databricks-CosmosDB-Integration"
    Environment = "Demo"
    ManagedBy   = "Terraform"
  }
}
