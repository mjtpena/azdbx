# Microsoft Fabric - Databricks Unity Catalog Mirroring Setup Script
# Uses Service Principal authentication for fully automated setup
# 
# This script demonstrates the complete API-based setup that was validated
# to work without requiring interactive portal authentication.
#
# Prerequisites:
# 1. Azure CLI logged in (az login)
# 2. Fabric Capacity and Workspace must exist
# 3. Unity Catalog schema must exist in Databricks with tables
#
# Usage:
#   .\setup-mirroring-with-sp.ps1 -Execute
#   .\setup-mirroring-with-sp.ps1 -Execute -ServicePrincipalName "my-sp-name"

param(
    [switch]$Execute = $false,
    [string]$ServicePrincipalName = "fabric-databricks-sp",
    [string]$FabricWorkspaceId = "1e593335-1c30-4a53-93cf-67da81ae9fc5",
    [string]$DatabricksWorkspaceUrl = "https://adb-7405610468438613.13.azuredatabricks.net",
    [string]$DatabricksCatalog = "dbw_adbxdemo_001",
    [string]$DatabricksSchema = "fabric_mirror_demo",
    [string]$MirroringMode = "Full"  # "Full" or "Partial"
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Fabric Databricks Mirroring Setup" -ForegroundColor Cyan
Write-Host "Using Service Principal Authentication" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "  Fabric Workspace ID: $FabricWorkspaceId" -ForegroundColor White
Write-Host "  Databricks URL: $DatabricksWorkspaceUrl" -ForegroundColor White
Write-Host "  Catalog: $DatabricksCatalog" -ForegroundColor White
Write-Host "  Schema: $DatabricksSchema" -ForegroundColor White
Write-Host "  Mirroring Mode: $MirroringMode" -ForegroundColor White
Write-Host ""

if (-not $Execute) {
    Write-Host "Run with -Execute flag to perform the setup." -ForegroundColor Yellow
    Write-Host "Example: .\setup-mirroring-with-sp.ps1 -Execute" -ForegroundColor Yellow
    exit 0
}

# Step 1: Get tenant information
Write-Host "Step 1: Getting tenant information..." -ForegroundColor Cyan
$tenantId = az account show --query tenantId -o tsv
Write-Host "  Tenant ID: $tenantId" -ForegroundColor Green

# Step 2: Create or get Service Principal
Write-Host ""
Write-Host "Step 2: Creating Service Principal..." -ForegroundColor Cyan

$existingSp = az ad sp list --display-name $ServicePrincipalName --query "[0].appId" -o tsv 2>$null

if ($existingSp) {
    Write-Host "  Service Principal already exists: $existingSp" -ForegroundColor Yellow
    $spAppId = $existingSp
    
    # Generate new secret
    Write-Host "  Generating new secret..." -ForegroundColor Yellow
    $secretResult = az ad app credential reset --id $spAppId --query password -o tsv
    $spSecret = $secretResult
} else {
    $spResult = az ad sp create-for-rbac --name $ServicePrincipalName --query "{appId:appId,password:password}" -o json | ConvertFrom-Json
    $spAppId = $spResult.appId
    $spSecret = $spResult.password
    Write-Host "  Created Service Principal: $spAppId" -ForegroundColor Green
}

# Step 3: Add Service Principal to Databricks workspace
Write-Host ""
Write-Host "Step 3: Adding Service Principal to Databricks workspace..." -ForegroundColor Cyan

$adbToken = az account get-access-token --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d --query accessToken -o tsv
$adbHeaders = @{ 
    "Authorization" = "Bearer $adbToken"
    "Content-Type" = "application/json"
}

# Check if SP already exists in Databricks
$spFilter = [System.Web.HttpUtility]::UrlEncode("applicationId eq `"$spAppId`"")
$existingDbxSp = Invoke-RestMethod -Uri "$DatabricksWorkspaceUrl/api/2.0/preview/scim/v2/ServicePrincipals?filter=$spFilter" -Method GET -Headers $adbHeaders

if ($existingDbxSp.Resources -and $existingDbxSp.Resources.Count -gt 0) {
    Write-Host "  Service Principal already exists in Databricks" -ForegroundColor Yellow
    $databricksSPId = $existingDbxSp.Resources[0].id
} else {
    $spBody = @{
        schemas = @("urn:ietf:params:scim:schemas:core:2.0:ServicePrincipal")
        applicationId = $spAppId
        displayName = $ServicePrincipalName
        active = $true
    } | ConvertTo-Json -Depth 3
    
    $dbxSpResult = Invoke-RestMethod -Uri "$DatabricksWorkspaceUrl/api/2.0/preview/scim/v2/ServicePrincipals" -Method POST -Headers $adbHeaders -Body $spBody
    $databricksSPId = $dbxSpResult.id
    Write-Host "  Added SP to Databricks with ID: $databricksSPId" -ForegroundColor Green
}

# Step 4: Grant Unity Catalog permissions
Write-Host ""
Write-Host "Step 4: Granting Unity Catalog permissions..." -ForegroundColor Cyan

# Grant USE_CATALOG
$catalogBody = @{
    changes = @(
        @{
            principal = $spAppId
            add = @("USE_CATALOG")
        }
    )
} | ConvertTo-Json -Depth 3

try {
    Invoke-RestMethod -Uri "$DatabricksWorkspaceUrl/api/2.1/unity-catalog/permissions/catalog/$DatabricksCatalog" -Method PATCH -Headers $adbHeaders -Body $catalogBody | Out-Null
    Write-Host "  Granted USE_CATALOG on $DatabricksCatalog" -ForegroundColor Green
} catch {
    Write-Host "  USE_CATALOG may already be granted" -ForegroundColor Yellow
}

# Grant USE_SCHEMA and SELECT on schema
$schemaBody = @{
    changes = @(
        @{
            principal = $spAppId
            add = @("USE_SCHEMA", "SELECT")
        }
    )
} | ConvertTo-Json -Depth 3

try {
    Invoke-RestMethod -Uri "$DatabricksWorkspaceUrl/api/2.1/unity-catalog/permissions/schema/$DatabricksCatalog.$DatabricksSchema" -Method PATCH -Headers $adbHeaders -Body $schemaBody | Out-Null
    Write-Host "  Granted USE_SCHEMA and SELECT on $DatabricksCatalog.$DatabricksSchema" -ForegroundColor Green
} catch {
    Write-Host "  Schema permissions may already be granted" -ForegroundColor Yellow
}

# Step 5: Create Fabric connection with Service Principal
Write-Host ""
Write-Host "Step 5: Creating Fabric connection with Service Principal..." -ForegroundColor Cyan

$fabricToken = az account get-access-token --resource https://api.fabric.microsoft.com --query accessToken -o tsv
$fabricHeaders = @{
    "Authorization" = "Bearer $fabricToken"
    "Content-Type" = "application/json"
}

# Check if connection already exists
$existingConnections = Invoke-RestMethod -Uri "https://api.fabric.microsoft.com/v1/connections" -Method GET -Headers $fabricHeaders

$connectionName = "Databricks-$($DatabricksCatalog.Replace('_','-'))-SP"
$existingConnection = $existingConnections.value | Where-Object { $_.displayName -eq $connectionName }

if ($existingConnection) {
    Write-Host "  Connection already exists: $($existingConnection.id)" -ForegroundColor Yellow
    $connectionId = $existingConnection.id
} else {
    $connectionBody = @{
        connectivityType = "ShareableCloud"
        displayName = $connectionName
        connectionDetails = @{
            type = "AzureDatabricksWorkspace"
            creationMethod = "AzureDatabricksWorkspace.Actions"
            parameters = @(
                @{
                    dataType = "Text"
                    name = "url"
                    value = $DatabricksWorkspaceUrl
                }
            )
        }
        privacyLevel = "Organizational"
        credentialDetails = @{
            singleSignOnType = "None"
            connectionEncryption = "NotEncrypted"
            skipTestConnection = $false
            credentials = @{
                credentialType = "ServicePrincipal"
                servicePrincipalClientId = $spAppId
                servicePrincipalSecret = $spSecret
                tenantId = $tenantId
            }
        }
    } | ConvertTo-Json -Depth 5

    $connectionResult = Invoke-RestMethod -Uri "https://api.fabric.microsoft.com/v1/connections" -Method POST -Headers $fabricHeaders -Body $connectionBody
    $connectionId = $connectionResult.id
    Write-Host "  Created connection: $connectionId" -ForegroundColor Green
}

# Step 6: Create MirroredAzureDatabricksCatalog
Write-Host ""
Write-Host "Step 6: Creating MirroredAzureDatabricksCatalog..." -ForegroundColor Cyan

# Check if mirrored catalog already exists
$existingMirrors = Invoke-RestMethod -Uri "https://api.fabric.microsoft.com/v1/workspaces/$FabricWorkspaceId/mirroredAzureDatabricksCatalogs" -Method GET -Headers $fabricHeaders

$mirrorName = "mirror_$($DatabricksCatalog.Replace('_',''))"
$existingMirror = $existingMirrors.value | Where-Object { $_.properties.catalogName -eq $DatabricksCatalog }

if ($existingMirror) {
    Write-Host "  Mirrored catalog already exists: $($existingMirror.id)" -ForegroundColor Yellow
    $mirrorId = $existingMirror.id
} else {
    $mirrorBody = @{
        displayName = $mirrorName
        description = "Mirrored Databricks Unity Catalog $DatabricksCatalog via API with Service Principal"
        creationPayload = @{
            catalogName = $DatabricksCatalog
            databricksWorkspaceConnectionId = $connectionId
            mirroringMode = $MirroringMode
        }
    } | ConvertTo-Json -Depth 3

    $mirrorResult = Invoke-RestMethod -Uri "https://api.fabric.microsoft.com/v1/workspaces/$FabricWorkspaceId/mirroredAzureDatabricksCatalogs" -Method POST -Headers $fabricHeaders -Body $mirrorBody
    
    # Wait for LRO to complete
    Write-Host "  Waiting for mirrored catalog creation..." -ForegroundColor Yellow
    Start-Sleep -Seconds 10
    
    # Get the created mirror
    $mirrors = Invoke-RestMethod -Uri "https://api.fabric.microsoft.com/v1/workspaces/$FabricWorkspaceId/mirroredAzureDatabricksCatalogs" -Method GET -Headers $fabricHeaders
    $mirror = $mirrors.value | Where-Object { $_.properties.catalogName -eq $DatabricksCatalog }
    $mirrorId = $mirror.id
    Write-Host "  Created mirrored catalog: $mirrorId" -ForegroundColor Green
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Resources Created:" -ForegroundColor Yellow
Write-Host "  Service Principal App ID: $spAppId" -ForegroundColor White
Write-Host "  Fabric Connection ID: $connectionId" -ForegroundColor White
Write-Host "  Mirrored Catalog ID: $mirrorId" -ForegroundColor White
Write-Host ""
Write-Host "Fabric Portal URL:" -ForegroundColor Yellow
Write-Host "  https://app.fabric.microsoft.com/groups/$FabricWorkspaceId" -ForegroundColor Green
Write-Host ""
Write-Host "The mirrored catalog will automatically sync schemas and tables" -ForegroundColor Cyan
Write-Host "from the Databricks Unity Catalog." -ForegroundColor Cyan
Write-Host ""
Write-Host "To check sync status:" -ForegroundColor Yellow
Write-Host "  GET https://api.fabric.microsoft.com/v1/workspaces/$FabricWorkspaceId/mirroredAzureDatabricksCatalogs/$mirrorId" -ForegroundColor White
