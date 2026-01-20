variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
  default     = "rg-adbxdemo-australiaeast"
}

variable "location" {
  description = "Azure region for most resources"
  type        = string
  default     = "australiaeast"
}

variable "openai_location" {
  description = "Azure region for OpenAI (limited availability)"
  type        = string
  default     = "australiaeast" # Check availability: eastus, westeurope, etc.
}

variable "openai_account_name" {
  description = "Name of the Azure OpenAI account (must be globally unique)"
  type        = string
  default     = "aoai-adbxdemo-001"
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
    Project     = "Databricks-OpenAI-Integration"
    Environment = "Demo"
    ManagedBy   = "Terraform"
  }
}
