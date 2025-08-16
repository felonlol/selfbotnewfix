#!/bin/bash

echo "Discord Token Logger - Installation Script"
echo "=========================================="

echo ""
echo "Installing Python dependencies..."
python3 -m pip install --upgrade pip

echo ""
echo "Installing required packages..."
python3 -m pip install requests colorama aiohttp pyaes opencv-python numpy browser-cookie3 Pillow psutil cryptography keyring

echo ""
echo "Installing platform-specific dependencies..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Installing macOS-specific packages..."
    python3 -m pip install secretstorage
    echo "Setting up macOS permissions..."
    if [ -f "macos_permissions.sh" ]; then
        chmod +x macos_permissions.sh
        echo "Run './macos_permissions.sh' to set up required permissions"
    fi
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Installing Linux-specific packages..."
    python3 -m pip install secretstorage
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    echo "Installing Windows-specific packages..."
    python3 -m pip install pywin32
fi

echo ""
echo "Creating necessary directories..."
mkdir -p data

echo ""
echo "Setting up permissions..."
chmod +x main.py

echo ""
echo "Installation complete!"
echo ""
echo "To run the Discord Token Logger:"
echo "python3 main.py"
echo ""
