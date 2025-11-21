# scripts/setup.ps1
# Create virtual environment, install dependencies, and copy .env.example -> .env

param(
    [switch]$SkipInstall
)


$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Host "Detecting Python executable (python or py)..."
$hasPython = (Get-Command python -ErrorAction SilentlyContinue) -ne $null
$hasPy = (Get-Command py -ErrorAction SilentlyContinue) -ne $null

if (-Not $hasPython -and -Not $hasPy) {
    Write-Error "Python not found. Install Python 3.9+ and ensure 'python' or the 'py' launcher is available on PATH."
    Write-Host "See: https://www.python.org/downloads/windows/ or disable the Microsoft Store App execution alias for 'python.exe' in Settings > Apps > App execution aliases."
    exit 1
}

Write-Host "Creating virtual environment .venv if missing..."
if (-Not (Test-Path ".venv")) {
    if ($hasPython) { & python -m venv .venv } else { & py -3 -m venv .venv }
}

Write-Host "Allowing script execution for this session..."
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force

Write-Host "Activating virtual environment if available..."
$activatePath = Join-Path $repoRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $activatePath) { & $activatePath } else { Write-Warning "Activation script not found at $activatePath. You can activate manually with .\.venv\Scripts\Activate.ps1" }

if (-Not $SkipInstall) {
    Write-Host "Upgrading pip and installing requirements..."
    if ($hasPython) { & python -m pip install --upgrade pip; & python -m pip install -r requirements.txt }
    else { & py -3 -m pip install --upgrade pip; & py -3 -m pip install -r requirements.txt }
} else {
    Write-Host "Skipping dependency installation (--SkipInstall)"
}

Write-Host "Copying .env.example to .env if missing..."
if (Test-Path ".env.example" -and -Not (Test-Path ".env")) {
    Copy-Item -Path .env.example -Destination .env
    Write-Host "Created .env from .env.example. Edit .env to add API keys."
} else {
    Write-Host ".env already exists or .env.example missing."
}

Write-Host "Setup complete. To activate venv manually, run: .\.venv\Scripts\Activate.ps1"
