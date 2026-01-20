#!/bin/bash

# Real Estate Comp Inventory Tracker - Run Script

echo "Starting Real Estate Comp Inventory Tracker..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check if requirements are installed
if ! python3 -c "import flask" 2> /dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the Flask app
echo "Starting Flask application..."
echo "Open your browser to: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 app.py
