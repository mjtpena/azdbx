output "fabric_capacity_id" {
  description = "ID of the Fabric capacity"
  value       = azurerm_fabric_capacity.main.id
}

output "fabric_capacity_uuid" {
  description = "UUID of the Fabric capacity (for Fabric API)"
  value       = data.fabric_capacity.main.id
}

output "fabric_capacity_name" {
  description = "Name of the Fabric capacity"
  value       = azurerm_fabric_capacity.main.name
}

output "fabric_workspace_id" {
  description = "ID of the Fabric workspace"
  value       = fabric_workspace.demo.id
}

output "fabric_workspace_name" {
  description = "Name of the Fabric workspace"
  value       = fabric_workspace.demo.display_name
}

output "lakehouse_id" {
  description = "ID of the Lakehouse"
  value       = fabric_lakehouse.demo.id
}

output "fabric_portal_url" {
  description = "URL to access Fabric portal workspace"
  value       = "https://app.fabric.microsoft.com/groups/${fabric_workspace.demo.id}"
}

output "databricks_mirroring_source" {
  description = "The Databricks source to be mirrored"
  value       = "${var.databricks_catalog}.${var.databricks_schema}"
}

output "mirroring_tables" {
  description = "Tables available for mirroring from Databricks"
  value       = ["customers", "products", "subscriptions", "revenue"]
}

output "setup_script_path" {
  description = "Path to the mirroring setup script"
  value       = "${path.module}/../scripts/setup-mirroring.ps1"
}
