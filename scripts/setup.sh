#!/usr/bin/env bash

set -euo pipefail

echo "Setting up Quantum-Accelerated API for Battery & Catalyst Discovery..."

# Detect Python version
PYTHON_CMD=${PYTHON:-/usr/bin/python}

echo "Using Python: $PYTHON_CMD"
$PYTHON_CMD --version

# Create virtual environment if needed
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Install pre-commit
echo "Installing pre-commit hooks..."
pip install pre-commit
pre-commit install

# Run tests
echo "Running tests to verify setup..."
python -m pytest -q

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Activate venv: source .venv/bin/activate"
echo "  2. Start API: python -m uvicorn main:app --reload"
echo "  3. Run tests: make test"
echo "  4. Run smoke tests: docker compose up --build -d && make test-container-smoke"
echo ""
