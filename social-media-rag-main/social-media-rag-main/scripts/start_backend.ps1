# scripts/start_backend.ps1
# Activate venv and start the FastAPI backend (uvicorn)

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Host "Looking for virtual environment (.venv or venv)..."
$venvDir = ""
if (Test-Path "$repoRoot\.venv") { $venvDir = "$repoRoot\.venv" }
elseif (Test-Path "$repoRoot\venv") { $venvDir = "$repoRoot\venv" }
else {
	Write-Host ".venv not found — creating .venv now..."
	if (Get-Command python -ErrorAction SilentlyContinue) { & python -m venv .venv }
	elseif (Get-Command py -ErrorAction SilentlyContinue) { & py -3 -m venv .venv }
	else { Write-Error "Python not found. Install Python 3.9+ and try again."; exit 1 }
	$venvDir = "$repoRoot\.venv"
}

$activatePath = Join-Path $venvDir 'Scripts\Activate.ps1'
if (-Not (Test-Path $activatePath)) {
	Write-Warning "Activation script not found at $activatePath. Continuing without activation and using launcher fallback."
} else {
	Write-Host "Activating virtual environment..."
	& $activatePath
}

Write-Host "Starting uvicorn app.main:app on http://127.0.0.1:8000"
# Use the available launcher (python or py -3) to run uvicorn
if (Get-Command python -ErrorAction SilentlyContinue) { & python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 }
elseif (Get-Command py -ErrorAction SilentlyContinue) { & py -3 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 }
else { Write-Error "Python not found. Install Python 3.9+ and try again."; exit 1 }
