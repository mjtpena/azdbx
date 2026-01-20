variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
  default     = "e51f8b70-4dd1-449c-b5a3-4ec742e7c647"
}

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

variable "prefix" {
  description = "Prefix for resource naming"
  type        = string
  default     = "adbxdemo"
}

variable "fabric_admin_email" {
  description = "Email of the Fabric capacity administrator"
  type        = string
  default     = "michael@datachain.consulting"
}

variable "databricks_catalog" {
  description = "Unity Catalog name for mirroring"
  type        = string
  default     = "dbw_adbxdemo_001"
}

variable "databricks_schema" {
  description = "Schema name for mirroring"
  type        = string
  default     = "fabric_mirror_demo"
}

variable "databricks_workspace_url" {
  description = "Databricks workspace URL"
  type        = string
  default     = "https://adb-7405610468438613.13.azuredatabricks.net"
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Project     = "Databricks-Integration-Demos"
    Environment = "Demo"
    ManagedBy   = "Terraform"
  }
}
