$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptDir

$env:STREAMLIT_GLOBAL_DEVELOPMENTMODE = "false"
$env:STREAMLIT_SERVER_PORT = "8501"
$env:STREAMLIT_BROWSER_SERVERPORT = "8501"
$env:PYTHONPATH = $scriptDir
$env:LINEAGE_REPO_ROOT = $scriptDir

$distExe = Join-Path $scriptDir "dist\lineage_web\LineageWeb.exe"

if (Test-Path $distExe) {
    Write-Host "Starting LineageWeb from dist..."
    Start-Process -FilePath $distExe -WorkingDirectory (Split-Path $distExe)
    Write-Host "Waiting for server to start..."
    Start-Sleep -Seconds 4
    
    Write-Host "Opening browser..."
    $url = "http://localhost:8501"
    Start-Process $url
    Write-Host "Server started. You can access LineageWeb at: $url"
    exit 0
}

$appScript = Join-Path $scriptDir "tools\lineage\lineage_web_app.py"

if (Get-Command "py" -ErrorAction SilentlyContinue) {
    Write-Host "Starting with py command..."
    Start-Process "py" -ArgumentList "-m", "streamlit", "run", "`"$appScript`"", "--server.port=8501"
    Write-Host "Waiting for server to start..."
    Start-Sleep -Seconds 4
    
    Write-Host "Opening browser..."
    $url = "http://localhost:8501"
    Start-Process $url
    Write-Host "Server started. You can access LineageWeb at: $url"
    exit 0
}

if (Get-Command "python" -ErrorAction SilentlyContinue) {
    Write-Host "Starting with python command..."
    Start-Process "python" -ArgumentList "-m", "streamlit", "run", "`"$appScript`"", "--server.port=8501"
    Write-Host "Waiting for server to start..."
    Start-Sleep -Seconds 4
    
    Write-Host "Opening browser..."
    $url = "http://localhost:8501"
    Start-Process $url
    Write-Host "Server started. You can access LineageWeb at: $url"
    exit 0
}

Write-Error "Error: Could not find py or python command, and no built executable found: $distExe"
Read-Host "Press Enter to exit"
exit 1
