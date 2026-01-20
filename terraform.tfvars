# Shared variables for all Terraform configurations
resource_group_name = "rg-adbxdemo-australiaeast"
location            = "australiaeast"
prefix              = "adbxdemo"

tags = {
  Environment = "Demo"
  Project     = "DatabricksIntegration"
  ManagedBy   = "Terraform"
}
