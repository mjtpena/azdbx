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

variable "databricks_workspace_url" {
  description = "URL of the Databricks workspace"
  type        = string
  default     = "https://adb-7405610468438613.13.azuredatabricks.net"
}

variable "databricks_workspace_id" {
  description = "Resource ID of the Databricks workspace"
  type        = string
  default     = "/subscriptions/e51f8b70-4dd1-449c-b5a3-4ec742e7c647/resourceGroups/rg-adbxdemo-australiaeast/providers/Microsoft.Databricks/workspaces/dbw-adbxdemo-001"
}

variable "databricks_cluster_id" {
  description = "ID of the Databricks cluster to use"
  type        = string
  default     = "0119-131040-wwpcamjc"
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
