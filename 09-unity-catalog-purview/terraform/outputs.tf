output "purview_account_name" {
  description = "Name of the Purview account"
  value       = local.purview_account_name
}

output "purview_endpoint" {
  description = "Purview account endpoint URL"
  value       = "https://${local.purview_account_name}.purview.azure.com"
}

output "purview_catalog_endpoint" {
  description = "Purview catalog endpoint URL"
  value       = local.purview_catalog_endpoint
}

output "purview_scan_endpoint" {
  description = "Purview scan endpoint URL"
  value       = local.purview_scan_endpoint
}

output "purview_managed_identity_id" {
  description = "Purview managed identity principal ID"
  value       = local.purview_identity_principal
}

output "integration_service_principal_id" {
  description = "Service Principal ID for integration"
  value       = azuread_service_principal.purview_integration.object_id
}

output "integration_client_id" {
  description = "Application (Client) ID for integration"
  value       = azuread_application.purview_integration.client_id
  sensitive   = true
}

output "databricks_secret_scope" {
  description = "Databricks secret scope for Purview credentials"
  value       = databricks_secret_scope.purview.name
}
