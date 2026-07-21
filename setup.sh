#!/bin/bash
# =============================================================================
# Invoice PDF → Excel Extractor - Local Development Setup Script
# =============================================================================
# Run this script to set up your local development environment.
# Usage: chmod +x setup.sh && ./setup.sh
# =============================================================================

set -e

echo "========================================"
echo "  Invoice PDF → Excel Extractor Setup"
echo "========================================"
echo ""

# --- Check Python ---
echo "[1/4] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed. Please install Python 3.12+."
    exit 1
fi
echo "  ✓ $(python3 --version)"

# --- Create Virtual Environment ---
echo "[2/4] Creating Python virtual environment..."
if [ -d ".venv" ]; then
    echo "  ✓ Virtual environment already exists."
else
    python3 -m venv .venv
    echo "  ✓ Virtual environment created."
fi

# --- Install Dependencies ---
echo "[3/4] Installing Python dependencies..."
source .venv/bin/activate
pip install -r backend/requirements.txt
echo "  ✓ Dependencies installed."

# --- Setup Environment Variables ---
echo "[4/4] Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "  ✓ Created .env file from .env.example"
    echo "  ⚠ Please update .env with your actual configuration values."
else
    echo "  ✓ .env file already exists."
fi

echo ""
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Activate the virtual environment:"
echo "     source .venv/bin/activate"
echo "  2. Start the backend server:"
echo "     uvicorn backend.app.main:app --reload --port 8000"
echo "  3. Open the API docs:"
echo "     http://localhost:8000/docs"
echo ""
