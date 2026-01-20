output "key_vault_name" {
  description = "Name of the Azure Key Vault"
  value       = azurerm_key_vault.main.name
}

output "key_vault_id" {
  description = "ID of the Azure Key Vault"
  value       = azurerm_key_vault.main.id
}

output "key_vault_uri" {
  description = "URI of the Azure Key Vault"
  value       = azurerm_key_vault.main.vault_uri
}

output "native_scope_name" {
  description = "Name of the native Databricks secret scope"
  value       = databricks_secret_scope.native.name
}

output "keyvault_scope_name" {
  description = "Name of the Key Vault-backed secret scope"
  value       = databricks_secret_scope.keyvault.name
}

output "keyvault_secrets" {
  description = "Secrets available in Key Vault"
  value = [
    azurerm_key_vault_secret.database_password.name,
    azurerm_key_vault_secret.api_key.name,
    azurerm_key_vault_secret.storage_connection_string.name
  ]
}

output "native_secrets" {
  description = "Secrets available in native scope"
  value = [
    databricks_secret.native_db_password.key,
    databricks_secret.native_api_key.key
  ]
}
