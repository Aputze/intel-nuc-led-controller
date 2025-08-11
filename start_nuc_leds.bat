@echo off
REM Intel NUC LED Controller Startup Script

echo 🖥️ Starting Intel NUC LED Controller...
echo 🎨 Control your skeleton LEDs with style!
echo 🌐 Web interface: http://localhost:5002
echo 📱 Mobile: http://172.16.0.65:5002
echo.

cd /d "%~dp0"

echo 🔧 Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python first.
    pause
    exit /b 1
)

echo 📦 Checking Flask installation...
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing Flask...
    pip install flask
    if errorlevel 1 (
        echo ❌ Failed to install Flask!
        pause
        exit /b 1
    )
)

echo ✅ All dependencies OK!
echo 🚀 Launching LED Controller...
echo.

python nuc_led_controller.py

pause
