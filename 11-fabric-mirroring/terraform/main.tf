terraform {
  required_version = ">= 1.5.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.0"
    }
    fabric = {
      source  = "microsoft/fabric"
      version = ">= 0.1.0-beta.4"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
}

provider "azapi" {}

# Fabric provider - uses Azure AD authentication
provider "fabric" {
  # Uses default Azure authentication (az login)
}

# Data source for existing Resource Group
data "azurerm_resource_group" "main" {
  name = var.resource_group_name
}

# Data source for current Azure client configuration
data "azurerm_client_config" "current" {}

# =============================================================================
# FABRIC CAPACITY (F2 SKU)
# =============================================================================

resource "azurerm_fabric_capacity" "main" {
  name                = "fc${replace(var.prefix, "-", "")}001"
  resource_group_name = data.azurerm_resource_group.main.name
  location            = data.azurerm_resource_group.main.location

  sku {
    name = "F2"
    tier = "Fabric"
  }

  administration_members = [var.fabric_admin_email]

  tags = var.tags
}

# Data source to get the Fabric capacity UUID from the Fabric API
data "fabric_capacity" "main" {
  display_name = azurerm_fabric_capacity.main.name
  depends_on   = [azurerm_fabric_capacity.main]
}

# =============================================================================
# FABRIC WORKSPACE
# =============================================================================

resource "fabric_workspace" "demo" {
  display_name = "Databricks-Mirror-Demo"
  description  = "Workspace for Databricks Unity Catalog mirroring demo"
  capacity_id  = data.fabric_capacity.main.id

  depends_on = [azurerm_fabric_capacity.main]
}

# =============================================================================
# LAKEHOUSE FOR MIRRORED DATA PROCESSING
# =============================================================================

resource "fabric_lakehouse" "demo" {
  display_name = "lh_databricks_mirror"
  workspace_id = fabric_workspace.demo.id
  description  = "Lakehouse for processing mirrored Databricks data"
}

# =============================================================================
# NOTE: Azure Databricks Unity Catalog Mirroring
# =============================================================================
# The Fabric Terraform provider's fabric_mirrored_database resource currently
# doesn't support Azure Databricks Unity Catalog as a source type.
# 
# For Databricks mirroring, you need to either:
# 1. Use the Fabric Portal UI to create the mirrored database
# 2. Use the Fabric REST API (script generated below)
# 
# The resources below provide the infrastructure (workspace, lakehouse) and
# generate a PowerShell script to set up mirroring via REST API.
# =============================================================================

# =============================================================================
# OUTPUT CONFIGURATION SCRIPT FOR MIRRORING SETUP
# =============================================================================

# Generate a PowerShell script that uses Fabric REST API to create Databricks mirroring
resource "local_file" "mirroring_setup_script" {
  filename = "${path.module}/../scripts/setup-mirroring.ps1"
  content  = <<-EOT
# Microsoft Fabric - Databricks Unity Catalog Mirroring Setup Script
# This script creates a mirrored Azure Databricks catalog using the Fabric REST API

param(
    [switch]$Execute = $false
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Fabric Databricks Mirroring Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration from Terraform
$fabricWorkspaceId = "${fabric_workspace.demo.id}"
$databricksWorkspaceUrl = "${var.databricks_workspace_url}"
$databricksCatalog = "${var.databricks_catalog}"
$databricksSchema = "${var.databricks_schema}"
$displayName = "mirror-databricks-unity"

Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "  Fabric Workspace ID: $fabricWorkspaceId" -ForegroundColor White
Write-Host "  Databricks URL: $databricksWorkspaceUrl" -ForegroundColor White
Write-Host "  Catalog: $databricksCatalog" -ForegroundColor White
Write-Host "  Schema: $databricksSchema" -ForegroundColor White
Write-Host ""

Write-Host "Tables to Mirror:" -ForegroundColor Green
Write-Host "  - customers" -ForegroundColor White
Write-Host "  - products" -ForegroundColor White
Write-Host "  - subscriptions" -ForegroundColor White
Write-Host "  - revenue" -ForegroundColor White
Write-Host ""

if (-not $Execute) {
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Manual Setup Steps:" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. Open Microsoft Fabric Portal:" -ForegroundColor White
    Write-Host "   https://app.fabric.microsoft.com/groups/$fabricWorkspaceId" -ForegroundColor Green
    Write-Host ""
    Write-Host "2. Click '+ New Item' > 'Mirrored Azure Databricks Catalog'" -ForegroundColor White
    Write-Host ""
    Write-Host "3. Connect to your Databricks workspace:" -ForegroundColor White
    Write-Host "   URL: $databricksWorkspaceUrl" -ForegroundColor Green
    Write-Host ""
    Write-Host "4. Select the Unity Catalog to mirror:" -ForegroundColor White
    Write-Host "   Catalog: $databricksCatalog" -ForegroundColor Green
    Write-Host ""
    Write-Host "5. Start mirroring - this will replicate all schemas and tables" -ForegroundColor White
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Alternatively, run this script with -Execute to use REST API" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Cyan
    exit 0
}

Write-Host "Attempting to create mirrored Databricks catalog via REST API..." -ForegroundColor Yellow

try {
    # Get access token for Fabric API
    $token = az account get-access-token --resource "https://api.fabric.microsoft.com" --query accessToken -o tsv
    if (-not $token) {
        throw "Failed to get access token. Make sure you're logged in with 'az login'"
    }

    $headers = @{
        "Authorization" = "Bearer $token"
        "Content-Type" = "application/json"
    }

    # Note: MirroredAzureDatabricksCatalog is a separate item type
    # The Fabric REST API endpoint for this specific item type
    $apiUrl = "https://api.fabric.microsoft.com/v1/workspaces/$fabricWorkspaceId/items"
    
    $body = @{
        displayName = $displayName
        type = "MirroredAzureDatabricksCatalog"
        description = "Mirrored catalog from Databricks Unity Catalog - $databricksCatalog"
    } | ConvertTo-Json

    Write-Host "Creating MirroredAzureDatabricksCatalog item..." -ForegroundColor Yellow
    $response = Invoke-RestMethod -Uri $apiUrl -Method POST -Headers $headers -Body $body
    
    Write-Host "Successfully created mirrored Databricks catalog!" -ForegroundColor Green
    Write-Host "Item ID: $($response.id)" -ForegroundColor Yellow
    
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "1. Open Fabric Portal: https://app.fabric.microsoft.com/groups/$fabricWorkspaceId" -ForegroundColor White
    Write-Host "2. Configure the connection to Databricks workspace" -ForegroundColor White
    Write-Host "3. Select catalog '$databricksCatalog' and start mirroring" -ForegroundColor White
}
catch {
    Write-Host "Note: Creating MirroredAzureDatabricksCatalog via REST API may require additional configuration." -ForegroundColor Yellow
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please use the Fabric Portal for Databricks mirroring setup:" -ForegroundColor Cyan
    Write-Host "https://app.fabric.microsoft.com/groups/$fabricWorkspaceId" -ForegroundColor Green
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
EOT
}
