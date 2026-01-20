output "storage_account_name" {
  description = "Name of the ADLS Gen2 storage account"
  value       = azurerm_storage_account.adls.name
}

output "storage_account_id" {
  description = "ID of the ADLS Gen2 storage account"
  value       = azurerm_storage_account.adls.id
}

output "storage_account_primary_dfs_endpoint" {
  description = "Primary DFS endpoint for ADLS Gen2"
  value       = azurerm_storage_account.adls.primary_dfs_endpoint
}

output "container_names" {
  description = "Names of the storage containers"
  value = {
    raw       = azurerm_storage_container.raw.name
    processed = azurerm_storage_container.processed.name
    curated   = azurerm_storage_container.curated.name
  }
}

output "service_principal_client_id" {
  description = "Client ID of the service principal"
  value       = azuread_application.databricks_adls.client_id
}

output "abfss_urls" {
  description = "ABFSS URLs for each container"
  value = {
    raw       = "abfss://${azurerm_storage_container.raw.name}@${azurerm_storage_account.adls.name}.dfs.core.windows.net/"
    processed = "abfss://${azurerm_storage_container.processed.name}@${azurerm_storage_account.adls.name}.dfs.core.windows.net/"
    curated   = "abfss://${azurerm_storage_container.curated.name}@${azurerm_storage_account.adls.name}.dfs.core.windows.net/"
  }
}

output "databricks_secret_scope" {
  description = "Name of the Databricks secret scope for ADLS"
  value       = databricks_secret_scope.adls.name
}
