output "data_factory_name" {
  description = "Name of the Azure Data Factory"
  value       = azurerm_data_factory.main.name
}

output "data_factory_id" {
  description = "Resource ID of the Azure Data Factory"
  value       = azurerm_data_factory.main.id
}

output "data_factory_principal_id" {
  description = "Principal ID of the ADF managed identity"
  value       = azurerm_data_factory.main.identity[0].principal_id
}

output "linked_service_name" {
  description = "Name of the Databricks linked service"
  value       = azurerm_data_factory_linked_service_azure_databricks.main.name
}

output "pipeline_names" {
  description = "Names of all pipelines created"
  value = [
    azurerm_data_factory_pipeline.adls_integration.name,
    azurerm_data_factory_pipeline.cosmos_integration.name,
    azurerm_data_factory_pipeline.openai_integration.name,
    azurerm_data_factory_pipeline.master_demo_pipeline.name,
    azurerm_data_factory_pipeline.data_engineering.name
  ]
}
