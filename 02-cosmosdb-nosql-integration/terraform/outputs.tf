output "cosmos_account_name" {
  description = "Name of the Cosmos DB account"
  value       = azurerm_cosmosdb_account.main.name
}

output "cosmos_endpoint" {
  description = "Cosmos DB account endpoint"
  value       = azurerm_cosmosdb_account.main.endpoint
}

output "cosmos_database_name" {
  description = "Name of the Cosmos DB database"
  value       = azurerm_cosmosdb_sql_database.main.name
}

output "cosmos_container_names" {
  description = "Names of the Cosmos DB containers"
  value = {
    products  = azurerm_cosmosdb_sql_container.products.name
    orders    = azurerm_cosmosdb_sql_container.orders.name
    customers = azurerm_cosmosdb_sql_container.customers.name
  }
}

output "databricks_secret_scope" {
  description = "Name of the Databricks secret scope for Cosmos DB"
  value       = databricks_secret_scope.cosmos.name
}

output "cosmos_connection_string" {
  description = "Cosmos DB primary connection string"
  value       = azurerm_cosmosdb_account.main.primary_sql_connection_string
  sensitive   = true
}
