@echo off
title Skeleton LED Controller
color 0A

echo.
echo 💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀
echo 💀                                          💀
echo 💀    SKELETON LED CONTROLLER STARTING      💀
echo 💀                                          💀
echo 💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀
echo.
echo 🦴 Initializing skeleton animation system...
echo 🎨 Loading realistic bone structure...
echo ⚡ Connecting to Intel NUC LED hardware...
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
echo 🚀 Launching Skeleton LED Controller...
echo 🌐 Open your browser to: http://localhost:5002
echo 📱 Mobile access: http://your-network-ip:5002
echo.
echo ⚠️  Press Ctrl+C to stop the controller
echo.

REM Start the skeleton LED controller
python skeleton_led_controller.py

echo.
echo 💀 Skeleton LED Controller stopped.
pause
