<#
.SYNOPSIS
    Deploys Power BI Semantic Model and Report to Microsoft Fabric using REST APIs.

.DESCRIPTION
    This script deploys a PBIP (Power BI Project) to a Microsoft Fabric workspace using REST APIs.
    It uses TMSL format (model.bim) which is fully supported by the Fabric API.
    
    Prerequisites:
    - Azure CLI authenticated
    - Fabric workspace created
    - Databricks SQL Warehouse available

.PARAMETER WorkspaceId
    The Fabric workspace ID to deploy to.

.EXAMPLE
    .\deploy-powerbi-to-fabric.ps1 -WorkspaceId "1e593335-1c30-4a53-93cf-67da81ae9fc5"
#>

param(
    [Parameter(Mandatory = $false)]
    [string]$WorkspaceId = "1e593335-1c30-4a53-93cf-67da81ae9fc5",
    
    [Parameter(Mandatory = $false)]
    [string]$TenantId = "4b7e9d9f-8e54-43da-a1dd-2d1cc793721a",
    
    [Parameter(Mandatory = $false)]
    [string]$ServicePrincipalId = "",
    
    [Parameter(Mandatory = $false)]
    [string]$ServicePrincipalSecret = "",

    [Parameter(Mandatory = $false)]
    [string]$DatabricksServer = "adb-7405610468438613.13.azuredatabricks.net",

    [Parameter(Mandatory = $false)]
    [string]$DatabricksHttpPath = "/sql/1.0/warehouses/af0a86ba72e5ef65",

    [Parameter(Mandatory = $false)]
    [string]$DatabricksCatalog = "dbw_adbxdemo_001",

    [Parameter(Mandatory = $false)]
    [string]$DatabricksSchema = "fabric_mirror_demo",

    [Parameter(Mandatory = $false)]
    [string]$SemanticModelName = "DatabricksDemo",

    [Parameter(Mandatory = $false)]
    [string]$ReportName = "DatabricksDemo"
)

$ErrorActionPreference = "Stop"
$FabricApiBase = "https://api.fabric.microsoft.com/v1"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PbipDir = Join-Path $ScriptDir "pbip"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Power BI to Fabric Deployment Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Function to get access token
function Get-FabricAccessToken {
    param(
        [string]$TenantId,
        [string]$ClientId,
        [string]$ClientSecret
    )
    
    if ($ClientId -and $ClientSecret) {
        Write-Host "Getting token using Service Principal..." -ForegroundColor Yellow
        $tokenEndpoint = "https://login.microsoftonline.com/$TenantId/oauth2/v2.0/token"
        $body = @{
            client_id     = $ClientId
            client_secret = $ClientSecret
            scope         = "https://api.fabric.microsoft.com/.default"
            grant_type    = "client_credentials"
        }
        $response = Invoke-RestMethod -Method Post -Uri $tokenEndpoint -Body $body
        return $response.access_token
    }
    else {
        Write-Host "Getting token using Azure CLI..." -ForegroundColor Yellow
        return (az account get-access-token --resource "https://api.fabric.microsoft.com" --query accessToken -o tsv)
    }
}

# Function to convert file to base64
function ConvertTo-Base64String {
    param([string]$FilePath)
    
    $bytes = [System.IO.File]::ReadAllBytes($FilePath)
    return [System.Convert]::ToBase64String($bytes)
}

# Function to convert string to base64
function ConvertTo-Base64FromString {
    param([string]$Text)
    
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
    return [System.Convert]::ToBase64String($bytes)
}

# Function to wait for long-running operation
function Wait-FabricOperation {
    param(
        [string]$OperationId,
        [hashtable]$Headers,
        [int]$MaxWaitSeconds = 120
    )
    
    $elapsed = 0
    $interval = 5
    
    while ($elapsed -lt $MaxWaitSeconds) {
        Start-Sleep -Seconds $interval
        $elapsed += $interval
        
        try {
            $status = Invoke-RestMethod -Uri "$FabricApiBase/operations/$OperationId" -Headers $Headers -Method Get
            Write-Host "  Operation status: $($status.status)" -ForegroundColor Gray
            
            if ($status.status -eq "Succeeded") {
                return $status
            }
            elseif ($status.status -eq "Failed") {
                throw "Operation failed: $($status.error.message)"
            }
        }
        catch {
            Write-Host "  Checking operation... ($elapsed sec)" -ForegroundColor Gray
        }
    }
    
    throw "Operation timed out after $MaxWaitSeconds seconds"
}

# Get access token
$AccessToken = Get-FabricAccessToken -TenantId $TenantId -ClientId $ServicePrincipalId -ClientSecret $ServicePrincipalSecret
$Headers = @{
    "Authorization" = "Bearer $AccessToken"
    "Content-Type"  = "application/json"
}

Write-Host "`n✅ Successfully obtained access token" -ForegroundColor Green

# ============================================
# Step 1: Check if semantic model already exists
# ============================================
Write-Host "`n📊 Step 1: Checking existing semantic models..." -ForegroundColor Cyan

$SemanticModelId = $null
try {
    $existingModels = Invoke-RestMethod -Uri "$FabricApiBase/workspaces/$WorkspaceId/semanticModels" -Headers $Headers -Method Get
    $existingModel = $existingModels.value | Where-Object { $_.displayName -eq $SemanticModelName }
    
    if ($existingModel) {
        Write-Host "⚠️ Semantic model '$SemanticModelName' already exists (ID: $($existingModel.id))" -ForegroundColor Yellow
        $SemanticModelId = $existingModel.id
    }
    else {
        Write-Host "No existing semantic model found, will create new one" -ForegroundColor Gray
    }
}
catch {
    Write-Host "Note: Could not check existing models: $($_.Exception.Message)" -ForegroundColor Yellow
}

# ============================================
# Step 2: Build semantic model definition (TMSL format)
# ============================================
Write-Host "`n📦 Step 2: Building semantic model definition (TMSL)..." -ForegroundColor Cyan

$SemanticModelDir = Join-Path $PbipDir "DatabricksDemo.SemanticModel"

# Read and modify model.bim
$modelBimPath = Join-Path $SemanticModelDir "model.bim"
$modelBimContent = Get-Content $modelBimPath -Raw

# Replace Databricks parameters
$modelBimContent = $modelBimContent -replace 'adb-7405610468438613\.13\.azuredatabricks\.net', $DatabricksServer
$modelBimContent = $modelBimContent -replace '/sql/1\.0/warehouses/af0a86ba72e5ef65', $DatabricksHttpPath
$modelBimContent = $modelBimContent -replace 'dbw_adbxdemo_001', $DatabricksCatalog
$modelBimContent = $modelBimContent -replace 'fabric_mirror_demo', $DatabricksSchema

$modelBimBase64 = ConvertTo-Base64FromString -Text $modelBimContent
Write-Host "  ✓ Processed: model.bim" -ForegroundColor Gray

# Read definition.pbism
$pbismPath = Join-Path $SemanticModelDir "definition.pbism"
$pbismBase64 = ConvertTo-Base64String -FilePath $pbismPath
Write-Host "  ✓ Processed: definition.pbism" -ForegroundColor Gray

$definitionParts = @(
    @{
        path        = "model.bim"
        payload     = $modelBimBase64
        payloadType = "InlineBase64"
    },
    @{
        path        = "definition.pbism"
        payload     = $pbismBase64
        payloadType = "InlineBase64"
    }
)

Write-Host "✅ Built definition with $($definitionParts.Count) parts" -ForegroundColor Green

# ============================================
# Step 3: Create/Update Semantic Model
# ============================================
Write-Host "`n🚀 Step 3: Deploying semantic model to Fabric..." -ForegroundColor Cyan

$createSemanticModelBody = @{
    displayName = $SemanticModelName
    description = "Power BI semantic model connected to Azure Databricks Unity Catalog via DirectQuery. Tables: customers, products, subscriptions, revenue."
    definition  = @{
        parts = $definitionParts
    }
} | ConvertTo-Json -Depth 10 -Compress

try {
    if ($SemanticModelId) {
        # Delete and recreate (update definition doesn't always work well)
        Write-Host "Deleting existing semantic model..." -ForegroundColor Yellow
        try {
            Invoke-RestMethod -Uri "$FabricApiBase/workspaces/$WorkspaceId/semanticModels/$SemanticModelId" -Headers $Headers -Method Delete
            Write-Host "  Deleted old model, waiting..." -ForegroundColor Gray
            Start-Sleep -Seconds 5
        }
        catch {
            Write-Host "  Could not delete: $($_.Exception.Message)" -ForegroundColor Yellow
        }
    }
    
    # Create new
    $createUrl = "$FabricApiBase/workspaces/$WorkspaceId/semanticModels"
    $response = Invoke-WebRequest -Uri $createUrl -Headers $Headers -Method Post -Body $createSemanticModelBody
    
    if ($response.StatusCode -eq 201) {
        # Created immediately
        $result = $response.Content | ConvertFrom-Json
        $SemanticModelId = $result.id
        Write-Host "✅ Created semantic model: $SemanticModelName (ID: $SemanticModelId)" -ForegroundColor Green
    }
    elseif ($response.StatusCode -eq 202) {
        # Long running operation
        $operationId = $response.Headers["x-ms-operation-id"]
        $location = $response.Headers["Location"]
        Write-Host "  Semantic model creation in progress (Operation: $operationId)..." -ForegroundColor Yellow
        
        if ($operationId) {
            $operationResult = Wait-FabricOperation -OperationId $operationId -Headers $Headers
            # Get the created model
            $existingModels = Invoke-RestMethod -Uri "$FabricApiBase/workspaces/$WorkspaceId/semanticModels" -Headers $Headers -Method Get
            $newModel = $existingModels.value | Where-Object { $_.displayName -eq $SemanticModelName }
            $SemanticModelId = $newModel.id
            Write-Host "✅ Created semantic model: $SemanticModelName (ID: $SemanticModelId)" -ForegroundColor Green
        }
    }
}
catch {
    $errorDetails = $_.ErrorDetails.Message | ConvertFrom-Json -ErrorAction SilentlyContinue
    if ($errorDetails) {
        Write-Host "❌ Error: $($errorDetails.message)" -ForegroundColor Red
        if ($errorDetails.moreDetails) {
            $errorDetails.moreDetails | ForEach-Object { Write-Host "   - $($_.message)" -ForegroundColor Red }
        }
    }
    else {
        Write-Host "❌ Error creating semantic model: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    if (-not $SemanticModelId) {
        throw "Cannot continue without semantic model"
    }
}

# ============================================
# Step 4: Check if report already exists
# ============================================
Write-Host "`n📊 Step 4: Checking existing reports..." -ForegroundColor Cyan

$ReportId = $null
try {
    $existingReports = Invoke-RestMethod -Uri "$FabricApiBase/workspaces/$WorkspaceId/reports" -Headers $Headers -Method Get
    $existingReport = $existingReports.value | Where-Object { $_.displayName -eq $ReportName }
    
    if ($existingReport) {
        Write-Host "⚠️ Report '$ReportName' already exists (ID: $($existingReport.id))" -ForegroundColor Yellow
        $ReportId = $existingReport.id
    }
    else {
        Write-Host "No existing report found, will create new one" -ForegroundColor Gray
    }
}
catch {
    Write-Host "Note: Could not check existing reports: $($_.Exception.Message)" -ForegroundColor Yellow
}

# ============================================
# Step 5: Build report definition  
# ============================================
Write-Host "`n📦 Step 5: Building report definition..." -ForegroundColor Cyan

$ReportDir = Join-Path $PbipDir "DatabricksDemo.Report"

# Create definition.pbir referencing the semantic model
$pbirContent = @{
    version          = "4.0"
    datasetReference = @{
        byPath       = $null
        byConnection = @{
            connectionString        = $null
            pbiServiceModelId       = $null
            pbiModelVirtualServerName = "sobe_wowvirtualserver"
            pbiModelDatabaseName    = $SemanticModelId
            name                    = "EntityDataSource"
            connectionType          = "pbiServiceXmlaStyleLive"
        }
    }
} | ConvertTo-Json -Depth 10

$pbirBase64 = ConvertTo-Base64FromString -Text $pbirContent
Write-Host "  ✓ Processed: definition.pbir (linked to semantic model $SemanticModelId)" -ForegroundColor Gray

# Read report.json
$reportJsonPath = Join-Path $ReportDir "report.json"
$reportJsonBase64 = ConvertTo-Base64String -FilePath $reportJsonPath
Write-Host "  ✓ Processed: report.json" -ForegroundColor Gray

$reportParts = @(
    @{
        path        = "definition.pbir"
        payload     = $pbirBase64
        payloadType = "InlineBase64"
    },
    @{
        path        = "report.json"
        payload     = $reportJsonBase64
        payloadType = "InlineBase64"
    }
)

Write-Host "✅ Built report definition with $($reportParts.Count) parts" -ForegroundColor Green

# ============================================
# Step 6: Create/Update Report
# ============================================
Write-Host "`n🚀 Step 6: Deploying report to Fabric..." -ForegroundColor Cyan

$createReportBody = @{
    displayName = $ReportName
    description = "Power BI report visualizing data from Azure Databricks Unity Catalog. Includes Overview, Revenue Analysis, and Subscription Analytics pages."
    definition  = @{
        parts = $reportParts
    }
} | ConvertTo-Json -Depth 10 -Compress

try {
    if ($ReportId) {
        Write-Host "Deleting existing report..." -ForegroundColor Yellow
        try {
            Invoke-RestMethod -Uri "$FabricApiBase/workspaces/$WorkspaceId/reports/$ReportId" -Headers $Headers -Method Delete
            Write-Host "  Deleted old report, waiting..." -ForegroundColor Gray
            Start-Sleep -Seconds 5
        }
        catch {
            Write-Host "  Could not delete: $($_.Exception.Message)" -ForegroundColor Yellow
        }
    }
    
    $createUrl = "$FabricApiBase/workspaces/$WorkspaceId/reports"
    $response = Invoke-WebRequest -Uri $createUrl -Headers $Headers -Method Post -Body $createReportBody
    
    if ($response.StatusCode -eq 201) {
        $result = $response.Content | ConvertFrom-Json
        $ReportId = $result.id
        Write-Host "✅ Created report: $ReportName (ID: $ReportId)" -ForegroundColor Green
    }
    elseif ($response.StatusCode -eq 202) {
        $operationId = $response.Headers["x-ms-operation-id"]
        Write-Host "  Report creation in progress (Operation: $operationId)..." -ForegroundColor Yellow
        
        if ($operationId) {
            Wait-FabricOperation -OperationId $operationId -Headers $Headers
            $existingReports = Invoke-RestMethod -Uri "$FabricApiBase/workspaces/$WorkspaceId/reports" -Headers $Headers -Method Get
            $newReport = $existingReports.value | Where-Object { $_.displayName -eq $ReportName }
            $ReportId = $newReport.id
            Write-Host "✅ Created report: $ReportName (ID: $ReportId)" -ForegroundColor Green
        }
    }
}
catch {
    $errorDetails = $_.ErrorDetails.Message | ConvertFrom-Json -ErrorAction SilentlyContinue
    if ($errorDetails) {
        Write-Host "⚠️ Report deployment note: $($errorDetails.message)" -ForegroundColor Yellow
        if ($errorDetails.moreDetails) {
            $errorDetails.moreDetails | ForEach-Object { Write-Host "   - $($_.message)" -ForegroundColor Yellow }
        }
    }
    else {
        Write-Host "⚠️ Report deployment note: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

# ============================================
# Summary
# ============================================
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Deployment Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Write-Host @"

📊 Semantic Model:
   Name: $SemanticModelName
   ID: $SemanticModelId
   
📄 Report:
   Name: $ReportName
   ID: $ReportId

🔗 Databricks Connection:
   Server: $DatabricksServer
   HTTP Path: $DatabricksHttpPath
   Catalog: $DatabricksCatalog
   Schema: $DatabricksSchema

🌐 Fabric Workspace:
   ID: $WorkspaceId
   URL: https://app.fabric.microsoft.com/groups/$WorkspaceId

📈 View Report:
   https://app.fabric.microsoft.com/groups/$WorkspaceId/reports/$ReportId

"@ -ForegroundColor White

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "⚠️ Important Next Steps:" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host @"

1. Configure Data Gateway (if needed):
   - For DirectQuery, you may need an on-premises data gateway
   - Or use Databricks OAuth credentials in the Fabric service

2. Set Credentials in Fabric:
   - Go to Workspace Settings > Data source credentials
   - Configure Azure Databricks credentials (AAD or PAT)

3. Start SQL Warehouse:
   - Ensure the Databricks SQL Warehouse is running
   - DirectQuery requires an active warehouse

4. Refresh/Test:
   - Open the report in Fabric
   - Verify data loads correctly from Databricks

"@ -ForegroundColor White
