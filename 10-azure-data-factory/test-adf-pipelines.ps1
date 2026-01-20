# Test ADF Pipelines - Azure Data Factory Databricks Integration
# This script triggers all ADF pipelines and verifies they complete successfully

param(
    [string]$ResourceGroup = "rg-adbxdemo-australiaeast",
    [string]$FactoryName = "adf-adbxdemo-001"
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " ADF Pipeline Test Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Define pipelines to test
$pipelines = @(
    "pipeline_adls_gen2_integration",
    "pipeline_cosmos_db_integration",
    "pipeline_azure_openai_integration",
    "pipeline_master_demo_orchestration",
    "pipeline_data_engineering_workflow"
)

$results = @()

foreach ($pipeline in $pipelines) {
    Write-Host "➡️  Triggering pipeline: $pipeline" -ForegroundColor Yellow
    
    # Trigger pipeline
    $runResult = az datafactory pipeline create-run `
        --resource-group $ResourceGroup `
        --factory-name $FactoryName `
        --name $pipeline 2>&1 | ConvertFrom-Json
    
    if ($null -eq $runResult.runId) {
        Write-Host "   ❌ Failed to trigger pipeline" -ForegroundColor Red
        $results += [PSCustomObject]@{
            Pipeline = $pipeline
            Status = "TRIGGER_FAILED"
            Duration = $null
            RunId = $null
        }
        continue
    }
    
    $runId = $runResult.runId
    Write-Host "   Run ID: $runId" -ForegroundColor Gray
    
    # Poll for completion (max 5 minutes)
    $maxWait = 300
    $waited = 0
    $status = "InProgress"
    
    while ($status -eq "InProgress" -and $waited -lt $maxWait) {
        Start-Sleep -Seconds 15
        $waited += 15
        
        $runStatus = az datafactory pipeline-run show `
            --resource-group $ResourceGroup `
            --factory-name $FactoryName `
            --run-id $runId 2>&1 | ConvertFrom-Json
        
        $status = $runStatus.status
        Write-Host "   Status: $status (waited ${waited}s)" -ForegroundColor Gray
    }
    
    $duration = $runStatus.durationInMs
    
    if ($status -eq "Succeeded") {
        Write-Host "   ✅ $pipeline - SUCCESS (${duration}ms)" -ForegroundColor Green
    } elseif ($status -eq "InProgress") {
        Write-Host "   ⏳ $pipeline - TIMEOUT" -ForegroundColor Yellow
    } else {
        Write-Host "   ❌ $pipeline - $status" -ForegroundColor Red
    }
    
    $results += [PSCustomObject]@{
        Pipeline = $pipeline
        Status = $status
        Duration = $duration
        RunId = $runId
    }
    
    Write-Host ""
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$succeeded = ($results | Where-Object { $_.Status -eq "Succeeded" }).Count
$failed = ($results | Where-Object { $_.Status -ne "Succeeded" }).Count

$results | Format-Table -AutoSize

Write-Host ""
Write-Host "Succeeded: $succeeded / $($results.Count)" -ForegroundColor $(if ($failed -eq 0) { "Green" } else { "Yellow" })

if ($failed -gt 0) {
    Write-Host "Failed: $failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✅ All ADF pipelines executed successfully!" -ForegroundColor Green
