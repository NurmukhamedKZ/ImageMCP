# Run from project root in PowerShell:
#   .\scripts\setup_windows.ps1

$ErrorActionPreference = "Stop"

Write-Host "==> Checking for uv..." -ForegroundColor Cyan
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv..." -ForegroundColor Yellow
    irm https://astral.sh/uv/install.ps1 | iex
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}

Write-Host "==> Creating venv with Python 3.11..." -ForegroundColor Cyan
if (-not (Test-Path .venv)) {
    uv venv --python 3.11
}

Write-Host "==> Installing dependencies (this can take a few minutes)..." -ForegroundColor Cyan
uv pip install -e .

Write-Host ""
Write-Host "==> Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Activate venv:        .venv\Scripts\Activate.ps1"
Write-Host "  2. Login to HuggingFace: huggingface-cli login"
Write-Host "  3. Start the server:     uv run main.py"
Write-Host ""
Write-Host "The first generate_image call will download the model (~10 GB)." -ForegroundColor Yellow
Write-Host "Listen for '[pipeline] ready' in the server output before invoking tools." -ForegroundColor Yellow
