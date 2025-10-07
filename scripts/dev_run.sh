#!/bin/bash
# Development script to run the file manager

set -e

# Change to project root
cd "$(dirname "$0")/.."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies in editable mode
echo "Installing dependencies..."
pip install -e ".[dev]" --quiet

# Run the application
echo "Starting file manager..."
python -m file_manager
