variable "resource_group_name" {
  description = "Name of the Azure resource group"
  type        = string
  default     = "rg-adbxdemo-australiaeast"
}

variable "databricks_workspace_name" {
  description = "Name of the existing Azure Databricks workspace"
  type        = string
  default     = "dbw-adbxdemo-001"
}

variable "existing_purview_account_name" {
  description = "Name of the existing Microsoft Purview account"
  type        = string
  default     = "Datachain"
}

variable "existing_purview_resource_group" {
  description = "Resource group of the existing Microsoft Purview account"
  type        = string
  default     = "RG-PURVIEW"
}

variable "existing_purview_principal_id" {
  description = "Managed identity principal ID of the existing Purview account"
  type        = string
  default     = "17e4efd9-36d9-4c3b-8e0b-a55e9b16590d"
}

variable "storage_account_id" {
  description = "ID of the storage account for lineage capture (optional)"
  type        = string
  default     = ""
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default = {
    Environment = "Demo"
    Project     = "Azure-Databricks-Demos"
    ManagedBy   = "Terraform"
  }
}
