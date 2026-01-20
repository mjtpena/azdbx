#!/usr/bin/env pwsh
# Test demo notebooks

$baseUrl = "https://adb-7405610468438613.13.azuredatabricks.net"
$clusterId = "0119-131040-wwpcamjc"

function Submit-Notebook {
    param($name, $path)
    
    $token = az account get-access-token --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d --query accessToken -o tsv
    $body = @{
        run_name = $name
        existing_cluster_id = $clusterId
        notebook_task = @{ notebook_path = $path }
    } | ConvertTo-Json -Depth 3
    
    $bodyFile = "$env:TEMP\run-body.json"
    Set-Content -Path $bodyFile -Value $body
    
    $result = curl.exe -s -X POST "$baseUrl/api/2.1/jobs/runs/submit" -H "Authorization: Bearer $token" -H "Content-Type: application/json" -d "@$bodyFile" | ConvertFrom-Json
    return $result.run_id
}

function Check-Run {
    param($runId)
    $token = az account get-access-token --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d --query accessToken -o tsv
    $result = curl.exe -s "$baseUrl/api/2.1/jobs/runs/get?run_id=$runId" -H "Authorization: Bearer $token" | ConvertFrom-Json
    return $result.state
}

# Submit all test notebooks
$tests = @(
    @{ name = "Demo01-ADLS"; path = "/Shared/azure-databricks-demos/01-adls-gen2-integration/01-setup-adls-connection" },
    @{ name = "Demo02-Cosmos"; path = "/Shared/azure-databricks-demos/02-cosmosdb-nosql-integration/01-cosmos-connection-setup" },
    @{ name = "Demo08-OpenAI"; path = "/Shared/azure-databricks-demos/08-azure-openai-foundry/01-azure-openai-setup" }
)

$runs = @{}
foreach ($test in $tests) {
    $runId = Submit-Notebook -name $test.name -path $test.path
    $runs[$test.name] = $runId
    Write-Host "Submitted $($test.name): Run ID $runId"
}

# Wait and check results
Write-Host "`nWaiting 60 seconds for notebooks to complete..."
Start-Sleep -Seconds 60

Write-Host "`n=== Results ==="
foreach ($test in $tests) {
    $state = Check-Run -runId $runs[$test.name]
    if ($state.result_state -eq "SUCCESS") {
        Write-Host "✅ $($test.name): SUCCESS"
    } else {
        Write-Host "❌ $($test.name): $($state.life_cycle_state) - $($state.result_state)"
    }
}
