@echo off
echo Discord Token Logger - Installation Script
echo ==========================================

echo.
echo Installing Python dependencies...
python -m pip install --upgrade pip

echo.
echo Installing required packages...
python -m pip install requests colorama aiohttp pyaes opencv-python numpy browser-cookie3 Pillow psutil cryptography keyring

echo.
echo Installing Windows-specific packages...
python -m pip install pywin32

echo.
echo Creating necessary directories...
if not exist "data" mkdir data

echo.
echo Installation complete!
echo.
echo To run the Discord Token Logger:
echo python main.py
echo.
pause
