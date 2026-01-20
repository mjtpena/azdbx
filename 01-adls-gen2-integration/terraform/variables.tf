variable "resource_group_name" {
  description = "Name of the resource group for ADLS resources"
  type        = string
  default     = "rg-adbxdemo-australiaeast"
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "australiaeast"
}

variable "storage_account_name" {
  description = "Name of the ADLS Gen2 storage account (must be globally unique)"
  type        = string
  default     = "stadlsadbxdemo001"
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
    Project     = "Databricks-ADLS-Integration"
    Environment = "Demo"
    ManagedBy   = "Terraform"
  }
}
