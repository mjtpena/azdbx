output "openai_account_name" {
  description = "Name of the Azure OpenAI account"
  value       = azurerm_cognitive_account.openai.name
}

output "openai_endpoint" {
  description = "Azure OpenAI endpoint URL"
  value       = azurerm_cognitive_account.openai.endpoint
}

output "openai_region" {
  description = "Azure OpenAI deployment region"
  value       = azurerm_cognitive_account.openai.location
}

output "gpt4_deployment_name" {
  description = "GPT-4 deployment name"
  value       = azurerm_cognitive_deployment.gpt4.name
}

output "gpt35_deployment_name" {
  description = "GPT-3.5 Turbo deployment name"
  value       = azurerm_cognitive_deployment.gpt35.name
}

output "embedding_deployment_name" {
  description = "Text embedding deployment name"
  value       = azurerm_cognitive_deployment.embedding.name
}

output "databricks_secret_scope" {
  description = "Databricks secret scope for Azure OpenAI"
  value       = databricks_secret_scope.openai.name
}
