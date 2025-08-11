@echo off
title Intel NUC Skull LED Controller
color 0B

echo.
echo 💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀
echo 💀                                          💀
echo 💀     INTEL NUC SKULL LED CONTROLLER       💀
echo 💀                                          💀
echo 💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀
echo.
echo 🖥️ Initializing Intel NUC connection...
echo 💀 Loading skull LED configuration...
echo 👁️ Setting up eye glow controls...
echo 🎨 Preparing color management...
echo 🌐 Starting web interface...
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python first.
    pause
    exit /b 1
)

REM Check if Flask is available
python -c "import flask" >nul 2>&1
if %errorlevel% neq 0 (
    echo 📦 Installing Flask...
    pip install flask requests
)

echo ✅ All dependencies ready!
echo.
echo 🚀 Launching Intel NUC Skull Controller...
echo 🌐 Open your browser to: http://localhost:5002
echo 📱 Mobile access: http://your-network-ip:5002
echo.
echo 💀 Features:
echo    👁️ Glowing red eyes
echo    🦴 Realistic skull outline
echo    🎨 10 controllable LED points
echo    🎭 Multiple animation modes
echo    📱 Mobile-optimized interface
echo.
echo ⚠️  Press Ctrl+C to stop the controller
echo.

REM Start the Intel NUC skull LED controller
python skull_led_controller.py

echo.
echo 💀 Intel NUC Skull Controller stopped.
pause
