# =============================================================================
# Invoice PDF → Excel Extractor - Local Development Setup Script
# =============================================================================
# Run this script to set up your local development environment.
# Usage: .\setup.ps1
# =============================================================================

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Invoice PDF → Excel Extractor Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# --- Check Python ---
Write-Host "[1/4] Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python is not installed. Please install Python 3.12+." -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ $pythonVersion" -ForegroundColor Green

# --- Create Virtual Environment ---
Write-Host "[2/4] Creating Python virtual environment..." -ForegroundColor Yellow
if (Test-Path ".venv") {
    Write-Host "  ✓ Virtual environment already exists." -ForegroundColor Green
} else {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment." -ForegroundColor Red
        exit 1
    }
    Write-Host "  ✓ Virtual environment created." -ForegroundColor Green
}

# --- Install Dependencies ---
Write-Host "[3/4] Installing Python dependencies..." -ForegroundColor Yellow
.\.venv\Scripts\pip install -r backend\requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies." -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ Dependencies installed." -ForegroundColor Green

# --- Setup Environment Variables ---
Write-Host "[4/4] Setting up environment variables..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" -Destination ".env"
    Write-Host "  ✓ Created .env file from .env.example" -ForegroundColor Green
    Write-Host "  ⚠ Please update .env with your actual configuration values." -ForegroundColor Yellow
} else {
    Write-Host "  ✓ .env file already exists." -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor White
Write-Host "  1. Activate the virtual environment:" -ForegroundColor Gray
Write-Host "     .\.venv\Scripts\Activate" -ForegroundColor White
Write-Host "  2. Start the backend server:" -ForegroundColor Gray
Write-Host "     uvicorn backend.app.main:app --reload --port 8000" -ForegroundColor White
Write-Host "  3. Open the API docs:" -ForegroundColor Gray
Write-Host "     http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
