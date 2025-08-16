#!/bin/bash

echo "Discord Bot - Quick Start"
echo "=================================="

# Check if Python 3 is available
if command -v python3 &> /dev/null; then
    echo "Starting Discord bot..."
    python3 main.py
elif command -v python &> /dev/null; then
    echo "Starting Discord bot..."
    python main.py
else
    echo "❌ Python not found. Please install Python 3.8 or higher."
    exit 1
fi
