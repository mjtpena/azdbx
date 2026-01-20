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
$fabricWorkspaceId = "1e593335-1c30-4a53-93cf-67da81ae9fc5"
$databricksWorkspaceUrl = "https://adb-7405610468438613.13.azuredatabricks.net"
$databricksCatalog = "dbw_adbxdemo_001"
$databricksSchema = "fabric_mirror_demo"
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
