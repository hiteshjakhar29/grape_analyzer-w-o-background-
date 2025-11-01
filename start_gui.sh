#!/bin/bash
# Grape Analyzer GUI Startup Script

echo "🍇 Starting Grape Analyzer GUI..."
echo "================================"
echo ""
echo "📦 Checking dependencies..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python 3 found"

# Check if required packages are installed
python3 -c "import gradio; import cv2; import numpy; import pandas; import scipy; import skimage" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "⚠️  Some dependencies are missing!"
    echo "Installing required packages..."
    pip install -r requirements.txt --break-system-packages
fi

echo "✓ All dependencies installed"
echo ""
echo "🚀 Launching Grape Analyzer GUI..."
echo "================================"
echo ""
echo "The app will open at: http://localhost:7860"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Launch the application
python3 app.py
