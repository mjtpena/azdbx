#!/usr/bin/env pwsh
# Deploy all demo notebooks to Databricks workspace

$workspaceUrl = "https://adb-7405610468438613.13.azuredatabricks.net"
$token = (az account get-access-token --resource 2ff814a6-3304-4ab8-85cb-cd0e6f879c1d --query accessToken -o tsv)
$headers = @{ "Authorization" = "Bearer $token" }
$basePath = "c:\Users\mjtpena\dev\tf\azdbx"
$targetPath = "/Shared/azure-databricks-demos"

# Demo folders to process
$demoFolders = @(
    "01-adls-gen2-integration",
    "02-cosmosdb-nosql-integration",
    "03-secrets-management",
    "04-vector-search-index",
    "05-powerbi-integration",
    "06-unity-catalog-fabric-mirror",
    "07-chat-completion-model",
    "08-azure-openai-foundry",
    "09-unity-catalog-purview"
)

foreach ($demo in $demoFolders) {
    $localNotebooksPath = Join-Path $basePath $demo "notebooks"
    
    if (Test-Path $localNotebooksPath) {
        # Create demo folder in workspace
        $demoPath = "$targetPath/$demo"
        $body = @{ path = $demoPath } | ConvertTo-Json
        try {
            Invoke-RestMethod -Uri "$workspaceUrl/api/2.0/workspace/mkdirs" -Headers $headers -Method Post -Body $body -ContentType "application/json" -ErrorAction SilentlyContinue
        } catch {}
        
        # Get all .py files in the notebooks folder
        $notebooks = Get-ChildItem -Path $localNotebooksPath -Filter "*.py"
        
        foreach ($notebook in $notebooks) {
            $notebookName = [System.IO.Path]::GetFileNameWithoutExtension($notebook.Name)
            $content = Get-Content -Path $notebook.FullName -Raw
            $contentBase64 = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes($content))
            
            $importBody = @{
                path = "$demoPath/$notebookName"
                language = "PYTHON"
                content = $contentBase64
                overwrite = $true
                format = "SOURCE"
            } | ConvertTo-Json
            
            try {
                Invoke-RestMethod -Uri "$workspaceUrl/api/2.0/workspace/import" -Headers $headers -Method Post -Body $importBody -ContentType "application/json"
                Write-Host "✅ Deployed: $demo/$notebookName"
            } catch {
                Write-Host "❌ Failed: $demo/$notebookName - $_"
            }
        }
    } else {
        Write-Host "⚠️ No notebooks folder: $demo"
    }
}

Write-Host ""
Write-Host "🎉 Notebook deployment complete!"
Write-Host "📁 Location: $targetPath"
