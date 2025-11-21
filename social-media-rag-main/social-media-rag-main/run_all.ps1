# run_all.ps1
# Helper to setup the project and open backend + frontend in new PowerShell windows.

$scriptsDir = Join-Path $PSScriptRoot 'scripts'

if (-Not (Test-Path $scriptsDir)) {
    Write-Error "Expected scripts directory '$scriptsDir' not found."
    exit 1
}

Write-Host "Running setup (create venv, install deps, copy .env)..."
& "$scriptsDir\setup.ps1"

Write-Host "Starting backend in a new PowerShell window..."
Start-Process -FilePath "pwsh" -ArgumentList @('-NoExit','-NoProfile','-Command',"& '$scriptsDir\start_backend.ps1'")

Write-Host "Starting frontend in a new PowerShell window..."
Start-Process -FilePath "pwsh" -ArgumentList @('-NoExit','-NoProfile','-Command',"& '$scriptsDir\start_frontend.ps1'")

Write-Host "Launched backend and frontend. Check the new windows for logs."
