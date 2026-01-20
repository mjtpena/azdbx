output "resource_group_name" {
  description = "Name of the resource group"
  value       = data.azurerm_resource_group.main.name
}

output "databricks_workspace_name" {
  description = "Name of the Databricks workspace"
  value       = azurerm_databricks_workspace.main.name
}

output "databricks_workspace_id" {
  description = "Azure Resource ID of the Databricks workspace"
  value       = azurerm_databricks_workspace.main.id
}

output "databricks_workspace_url" {
  description = "URL to access the Databricks workspace"
  value       = "https://${azurerm_databricks_workspace.main.workspace_url}"
}

output "databricks_host" {
  description = "Databricks host URL for API calls"
  value       = azurerm_databricks_workspace.main.workspace_url
}

output "managed_resource_group_name" {
  description = "Name of the managed resource group"
  value       = azurerm_databricks_workspace.main.managed_resource_group_name
}

output "managed_resource_group_id" {
  description = "ID of the managed resource group"
  value       = azurerm_databricks_workspace.main.managed_resource_group_id
}

output "demo_cluster_id" {
  description = "ID of the demo cluster"
  value       = databricks_cluster.demo_cluster.id
}

output "sql_warehouse_id" {
  description = "ID of the SQL warehouse"
  value       = databricks_sql_endpoint.demo_warehouse.id
}

output "sql_warehouse_data_source_id" {
  description = "Data source ID for the SQL warehouse"
  value       = databricks_sql_endpoint.demo_warehouse.data_source_id
}
