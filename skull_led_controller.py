from flask import Flask, render_template_string, request, jsonify
import platform
import subprocess
import os
import time
import json

app = Flask(__name__)

# Skull LED Controller HTML Template - Based on Intel NUC Skull Design
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="NUC Skull LEDs">
    <meta name="theme-color" content="#000000">
    <title>💀 Intel NUC Skull LED Controller</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background: linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 50%, #0c0c0c 100%);
            color: #fff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            overflow-x: hidden;
            min-height: 100vh;
        }

        /* Animated background with circuit pattern */
        .background {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                radial-gradient(circle at 20% 80%, rgba(0, 255, 255, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(255, 0, 100, 0.1) 0%, transparent 50%),
                linear-gradient(135deg, #000 0%, #111 100%);
            z-index: -1;
        }

        .container {
            display: flex;
            min-height: 100vh;
            padding: 20px;
            gap: 30px;
            align-items: center;
            justify-content: center;
        }

        /* Control Panel */
        .control-panel {
            width: 380px;
            background: rgba(0, 0, 0, 0.8);
            backdrop-filter: blur(20px);
            border: 2px solid rgba(0, 255, 255, 0.3);
            border-radius: 15px;
            padding: 30px;
            box-shadow: 
                0 0 30px rgba(0, 255, 255, 0.2),
                inset 0 0 20px rgba(0, 0, 0, 0.3);
        }

        .control-panel h1 {
            text-align: center;
            margin-bottom: 25px;
            font-size: 22px;
            background: linear-gradient(45deg, #00ffff, #ff0080);
            background-size: 200% 200%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradientShift 3s ease infinite;
            text-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
        }

        @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
        }

        .control-group {
            margin-bottom: 20px;
        }

        .control-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #00ffff;
            text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
        }

        select, input, button {
            width: 100%;
            padding: 12px;
            border: 1px solid rgba(0, 255, 255, 0.3);
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.6);
            color: #fff;
            font-size: 14px;
            transition: all 0.3s ease;
        }

        select:focus, input:focus {
            outline: none;
            border-color: #00ffff;
            box-shadow: 0 0 15px rgba(0, 255, 255, 0.4);
        }

        button {
            background: linear-gradient(45deg, #001a1a, #003333);
            border: 2px solid #00ffff;
            cursor: pointer;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin: 8px 0;
            color: #00ffff;
        }

        button:hover {
            background: linear-gradient(45deg, #003333, #006666);
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(0, 255, 255, 0.3);
        }

        .color-picker {
            height: 50px;
            border-radius: 8px;
            border: 2px solid rgba(0, 255, 255, 0.3);
            cursor: pointer;
        }

        .brightness-slider {
            height: 8px;
            border-radius: 4px;
            background: linear-gradient(to right, #000, #00ffff);
            outline: none;
            cursor: pointer;
        }

        /* Intel NUC Skull Display */
        .nuc-display {
            flex: 1;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
        }

        .nuc-container {
            position: relative;
            width: 600px;
            height: 400px;
            background: linear-gradient(145deg, #2a2a2a, #1a1a1a);
            border-radius: 15px;
            border: 3px solid #333;
            box-shadow: 
                0 20px 40px rgba(0, 0, 0, 0.5),
                inset 0 2px 10px rgba(255, 255, 255, 0.1);
            display: flex;
            justify-content: center;
            align-items: center;
        }

        /* Mesh pattern overlay */
        .nuc-container::before {
            content: '';
            position: absolute;
            top: 10px;
            left: 10px;
            right: 10px;
            bottom: 10px;
            background: 
                radial-gradient(circle at 2px 2px, rgba(0, 0, 0, 0.3) 1px, transparent 1px);
            background-size: 8px 8px;
            border-radius: 10px;
            z-index: 1;
        }

        .skull-svg {
            width: 400px;
            height: 320px;
            filter: drop-shadow(0 0 30px rgba(0, 255, 255, 0.8));
            z-index: 2;
            position: relative;
        }

        /* LED Points - Skull Specific */
        .skull-led {
            cursor: pointer;
            transition: all 0.3s ease;
            animation: pulse 2s ease-in-out infinite;
        }

        .skull-led:hover {
            r: 8;
            filter: drop-shadow(0 0 15px currentColor);
        }

        .eye-led {
            animation: eyeGlow 3s ease-in-out infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 0.8; r: 4; }
            50% { opacity: 1; r: 6; }
        }

        @keyframes eyeGlow {
            0%, 100% { fill: #ff0000; opacity: 0.7; }
            50% { fill: #ff6666; opacity: 1; }
        }

        @keyframes breathing {
            0%, 100% { transform: scale(1); filter: drop-shadow(0 0 20px rgba(0, 255, 255, 0.6)); }
            50% { transform: scale(1.05); filter: drop-shadow(0 0 30px rgba(0, 255, 255, 0.8)); }
        }

        @keyframes flicker {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }

        @keyframes rainbow {
            0% { fill: #ff0000; }
            16% { fill: #ff8000; }
            33% { fill: #ffff00; }
            50% { fill: #00ff00; }
            66% { fill: #0080ff; }
            83% { fill: #8000ff; }
            100% { fill: #ff0000; }
        }

        .breathing { animation: breathing 3s ease-in-out infinite; }
        .flicker { animation: flicker 0.5s ease-in-out infinite; }
        .rainbow-mode .skull-led { animation: rainbow 3s linear infinite; }

        /* Preset Buttons */
        .preset-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 20px;
        }

        .preset-btn {
            padding: 10px;
            font-size: 11px;
            text-align: center;
        }

        .preset-scary { 
            background: linear-gradient(45deg, #330000, #660000);
            border-color: #ff0000;
            color: #ff6666;
        }

        .preset-cool { 
            background: linear-gradient(45deg, #000033, #000066);
            border-color: #0066ff;
            color: #66aaff;
        }

        .preset-matrix { 
            background: linear-gradient(45deg, #003300, #006600);
            border-color: #00ff00;
            color: #66ff66;
        }

        .preset-neon { 
            background: linear-gradient(45deg, #330033, #660066);
            border-color: #ff00ff;
            color: #ff66ff;
        }

        /* Status Display */
        .status-panel {
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(0, 0, 0, 0.9);
            padding: 15px;
            border-radius: 10px;
            border: 1px solid rgba(0, 255, 255, 0.3);
            min-width: 200px;
            font-size: 12px;
        }

        .status-dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            margin-right: 8px;
            background: #00ff00;
            animation: pulse 1s ease-in-out infinite;
        }

        /* Responsive Design */
        @media (max-width: 768px) {
            .container {
                flex-direction: column;
                padding: 15px;
                gap: 20px;
            }

            .control-panel {
                width: 100%;
                order: 2;
            }

            .nuc-container {
                width: 500px;
                height: 350px;
            }

            .skull-svg {
                width: 350px;
                height: 280px;
            }
        }

        @media (max-width: 480px) {
            .nuc-container {
                width: 400px;
                height: 300px;
            }

            .skull-svg {
                width: 280px;
                height: 220px;
            }
        }

        /* NUC Model Info */
        .nuc-info {
            position: absolute;
            bottom: -30px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 12px;
            color: #666;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="background"></div>
    
    <div class="container">
        <!-- Control Panel -->
        <div class="control-panel">
            <h1>💀 NUC Skull Controller</h1>
            
            <div class="control-group">
                <label>🎨 Skull Color</label>
                <input type="color" class="color-picker" id="colorPicker" value="#00ffff">
            </div>

            <div class="control-group">
                <label>💡 Brightness</label>
                <input type="range" class="brightness-slider" id="brightnessSlider" min="0" max="100" value="80">
                <span id="brightnessValue">80%</span>
            </div>

            <div class="control-group">
                <label>👁️ Eye Glow</label>
                <select id="eyeMode">
                    <option value="red">Red Glow</option>
                    <option value="blue">Blue Glow</option>
                    <option value="green">Green Glow</option>
                    <option value="cyan">Cyan Glow</option>
                    <option value="rainbow">Rainbow Eyes</option>
                    <option value="off">Eyes Off</option>
                </select>
            </div>

            <div class="control-group">
                <label>🎭 Animation Mode</label>
                <select id="animationMode">
                    <option value="static">Static</option>
                    <option value="breathing">Breathing</option>
                    <option value="flicker">Flicker</option>
                    <option value="rainbow">Rainbow Cycle</option>
                    <option value="pulse">Pulse</option>
                </select>
            </div>

            <div class="control-group">
                <label>⚡ Speed</label>
                <input type="range" id="speedSlider" min="1" max="10" value="5">
                <span id="speedValue">5</span>
            </div>

            <button onclick="applySettings()">🚀 Apply Settings</button>
            <button onclick="powerToggle()">⚡ Power Toggle</button>
            
            <div class="preset-grid">
                <button class="preset-btn preset-scary" onclick="presetScary()">😈 Scary Red</button>
                <button class="preset-btn preset-cool" onclick="presetCool()">❄️ Cool Blue</button>
                <button class="preset-btn preset-matrix" onclick="presetMatrix()">🟢 Matrix</button>
                <button class="preset-btn preset-neon" onclick="presetNeon()">💜 Neon</button>
            </div>
        </div>

        <!-- Intel NUC with Skull Display -->
        <div class="nuc-display">
            <div class="nuc-container">
                <svg class="skull-svg" viewBox="0 0 300 350" xmlns="http://www.w3.org/2000/svg">
                    <!-- EXACT Intel NUC Skull - Matching Photo Precisely -->
                    
                    <!-- Main Skull Outline - Based on Your Photo -->
                    <ellipse cx="150" cy="120" rx="65" ry="80" 
                             fill="none" 
                             stroke="#00ffff" 
                             stroke-width="3"/>

                    <!-- Top Skull Connection Points (2 dots at crown) -->
                    <circle cx="145" cy="50" r="3" fill="#00ffff" data-part="crown-left"/>
                    <circle cx="155" cy="50" r="3" fill="#00ffff" data-part="crown-right"/>
                    
                    <!-- Top Center Point -->
                    <circle class="skull-led" cx="150" cy="55" r="3" fill="#00ffff" data-part="forehead"/>
                    
                    <!-- Side Temple Points -->
                    <circle class="skull-led" cx="100" cy="90" r="3" fill="#00ffff" data-part="left-temple"/>
                    <circle class="skull-led" cx="200" cy="90" r="3" fill="#00ffff" data-part="right-temple"/>

                    <!-- Large Red-Filled Eye Sockets - Exact Match to Photo -->
                    <ellipse cx="125" cy="100" rx="20" ry="28" 
                             fill="#ff0000" 
                             stroke="#00ffff" 
                             stroke-width="2"/>
                    
                    <ellipse cx="175" cy="100" rx="20" ry="28" 
                             fill="#ff0000" 
                             stroke="#00ffff" 
                             stroke-width="2"/>

                    <!-- Eye LED Control Points -->
                    <circle class="skull-led eye-led" cx="125" cy="100" r="4" fill="#ff3333" data-part="left-eye"/>
                    <circle class="skull-led eye-led" cx="175" cy="100" r="4" fill="#ff3333" data-part="right-eye"/>

                    <!-- Lower Cheek Points -->
                    <circle class="skull-led" cx="110" cy="140" r="3" fill="#00ffff" data-part="left-cheek"/>
                    <circle class="skull-led" cx="190" cy="140" r="3" fill="#00ffff" data-part="right-cheek"/>

                    <!-- Nasal Cavity - Diamond Shape Matching Photo -->
                    <path d="M150 150
                             L140 165
                             L150 180
                             L160 165 Z" 
                          fill="none" 
                          stroke="#00ffff" 
                          stroke-width="3"/>
                    
                    <!-- Nose Center LED -->
                    <circle class="skull-led" cx="150" cy="165" r="2" fill="#00ffff" data-part="nose"/>

                    <!-- Jaw Opening - Curved Like Photo -->
                    <path d="M120 210
                             C130 220 150 225 150 225
                             C150 225 170 220 180 210" 
                          fill="none" 
                          stroke="#00ffff" 
                          stroke-width="3"/>

                    <!-- Teeth - Vertical Bars Like Intel NUC -->
                    <rect x="135" y="230" width="3" height="20" fill="#00ffff"/>
                    <rect x="142" y="230" width="3" height="25" fill="#00ffff"/>
                    <rect x="149" y="230" width="3" height="27" fill="#00ffff"/>
                    <rect x="156" y="230" width="3" height="25" fill="#00ffff"/>
                    <rect x="163" y="230" width="3" height="20" fill="#00ffff"/>

                    <!-- Lower Jaw Line -->
                    <path d="M125 260
                             C135 270 150 272 150 272
                             C150 272 165 270 175 260" 
                          fill="none" 
                          stroke="#00ffff" 
                          stroke-width="2"/>

                    <!-- Jaw Control LEDs -->
                    <circle class="skull-led" cx="135" cy="245" r="2" fill="#00ffff" data-part="jaw-left"/>
                    <circle class="skull-led" cx="150" cy="250" r="2" fill="#00ffff" data-part="jaw-center"/>
                    <circle class="skull-led" cx="165" cy="245" r="2" fill="#00ffff" data-part="jaw-right"/>

                    <!-- Skull Connection Lines - Matching Photo Structure -->
                    <path d="M105 130 C110 135 115 140 120 145" fill="none" stroke="#00ffff" stroke-width="2" opacity="0.7"/>
                    <path d="M195 130 C190 135 185 140 180 145" fill="none" stroke="#00ffff" stroke-width="2" opacity="0.7"/>
                    
                    <!-- Lower Skull Connection -->
                    <path d="M120 190 C125 200 130 210 135 215" fill="none" stroke="#00ffff" stroke-width="2"/>
                    <path d="M180 190 C175 200 170 210 165 215" fill="none" stroke="#00ffff" stroke-width="2"/>
                </svg>
                
                <div class="nuc-info">Intel NUC - Skull Canyon Edition</div>
            </div>
        </div>
    </div>

    <!-- Status Panel -->
    <div class="status-panel">
        <div><span class="status-dot"></span>NUC Connected</div>
        <div id="activeAnimation">Mode: Static</div>
        <div id="ledCount">LEDs: 14 Active</div>
        <div id="currentColor">Color: Cyan</div>
    </div>

    <script>
        let currentAnimation = 'static';
        let currentColor = '#00ffff';
        let isAnimating = true;

        // Initialize UI
        document.addEventListener('DOMContentLoaded', function() {
            updateBrightnessDisplay();
            updateSpeedDisplay();
            applySettings();
        });

        // Event listeners
        document.getElementById('colorPicker').addEventListener('change', function() {
            currentColor = this.value;
            updateSkullColor();
        });

        document.getElementById('brightnessSlider').addEventListener('input', updateBrightnessDisplay);
        document.getElementById('speedSlider').addEventListener('input', updateSpeedDisplay);

        function updateBrightnessDisplay() {
            const value = document.getElementById('brightnessSlider').value;
            document.getElementById('brightnessValue').textContent = value + '%';
            updateLEDOpacity(value / 100);
        }

        function updateSpeedDisplay() {
            const value = document.getElementById('speedSlider').value;
            document.getElementById('speedValue').textContent = value;
            updateAnimationSpeed(value);
        }

        function updateSkullColor() {
            const skullLeds = document.querySelectorAll('.skull-led:not(.eye-led)');
            const skullOutline = document.querySelectorAll('path, ellipse, rect');
            
            skullLeds.forEach(led => {
                if (!led.classList.contains('eye-led')) {
                    led.setAttribute('fill', currentColor);
                }
            });
            
            skullOutline.forEach(element => {
                element.setAttribute('stroke', currentColor);
            });

            document.getElementById('currentColor').textContent = 'Color: ' + currentColor.toUpperCase();
        }

        function updateLEDOpacity(opacity) {
            const skullLeds = document.querySelectorAll('.skull-led');
            skullLeds.forEach(led => {
                led.style.opacity = opacity;
            });
        }

        function updateAnimationSpeed(speed) {
            const skull = document.querySelector('.skull-svg');
            const animationDuration = (11 - speed) * 0.3;
            skull.style.animationDuration = animationDuration + 's';
        }

        function updateEyeMode() {
            const eyeMode = document.getElementById('eyeMode').value;
            const eyeLeds = document.querySelectorAll('.eye-led');
            
            eyeLeds.forEach(eye => {
                eye.style.animation = '';
                switch(eyeMode) {
                    case 'red':
                        eye.setAttribute('fill', '#ff0000');
                        break;
                    case 'blue':
                        eye.setAttribute('fill', '#0080ff');
                        break;
                    case 'green':
                        eye.setAttribute('fill', '#00ff00');
                        break;
                    case 'cyan':
                        eye.setAttribute('fill', '#00ffff');
                        break;
                    case 'rainbow':
                        eye.style.animation = 'rainbow 2s linear infinite';
                        break;
                    case 'off':
                        eye.style.opacity = '0';
                        return;
                }
                eye.style.opacity = '1';
            });
        }

        function applySettings() {
            const mode = document.getElementById('animationMode').value;
            const skull = document.querySelector('.skull-svg');
            
            // Remove existing animation classes
            skull.classList.remove('breathing', 'flicker', 'rainbow-mode');
            
            // Apply new animation
            switch(mode) {
                case 'breathing':
                    skull.classList.add('breathing');
                    break;
                case 'flicker':
                    skull.classList.add('flicker');
                    break;
                case 'rainbow':
                    skull.classList.add('rainbow-mode');
                    break;
                case 'pulse':
                    startPulseAnimation();
                    break;
                default:
                    stopAllAnimations();
            }
            
            currentAnimation = mode;
            document.getElementById('activeAnimation').textContent = 'Mode: ' + mode.charAt(0).toUpperCase() + mode.slice(1);
            
            updateEyeMode();
            updateSkullColor();
            
            // Send to backend
            sendControlCommand({
                animation: mode,
                color: currentColor,
                brightness: document.getElementById('brightnessSlider').value,
                speed: document.getElementById('speedSlider').value,
                eye_mode: document.getElementById('eyeMode').value
            });
        }

        function startPulseAnimation() {
            const skullLeds = document.querySelectorAll('.skull-led');
            skullLeds.forEach((led, index) => {
                setTimeout(() => {
                    led.style.animation = 'pulse 1.5s ease-in-out infinite';
                }, index * 100);
            });
        }

        function stopAllAnimations() {
            const skullLeds = document.querySelectorAll('.skull-led');
            skullLeds.forEach(led => {
                led.style.animation = '';
            });
        }

        // Preset functions
        function presetScary() {
            document.getElementById('colorPicker').value = '#ff0000';
            document.getElementById('animationMode').value = 'flicker';
            document.getElementById('eyeMode').value = 'red';
            document.getElementById('brightnessSlider').value = 95;
            currentColor = '#ff0000';
            applySettings();
        }

        function presetCool() {
            document.getElementById('colorPicker').value = '#0080ff';
            document.getElementById('animationMode').value = 'breathing';
            document.getElementById('eyeMode').value = 'blue';
            document.getElementById('brightnessSlider').value = 75;
            currentColor = '#0080ff';
            applySettings();
        }

        function presetMatrix() {
            document.getElementById('colorPicker').value = '#00ff00';
            document.getElementById('animationMode').value = 'pulse';
            document.getElementById('eyeMode').value = 'green';
            document.getElementById('brightnessSlider').value = 90;
            currentColor = '#00ff00';
            applySettings();
        }

        function presetNeon() {
            document.getElementById('colorPicker').value = '#ff00ff';
            document.getElementById('animationMode').value = 'rainbow';
            document.getElementById('eyeMode').value = 'rainbow';
            document.getElementById('brightnessSlider').value = 100;
            currentColor = '#ff00ff';
            applySettings();
        }

        function powerToggle() {
            const skullLeds = document.querySelectorAll('.skull-led');
            const skullOutline = document.querySelectorAll('path, ellipse, rect');
            const isOn = skullLeds[0].style.opacity !== '0';
            
            skullLeds.forEach(led => {
                led.style.opacity = isOn ? '0' : '1';
            });
            
            skullOutline.forEach(element => {
                element.style.opacity = isOn ? '0.3' : '1';
            });
        }

        // Individual LED control
        document.querySelectorAll('.skull-led').forEach(led => {
            led.addEventListener('click', function() {
                const part = this.getAttribute('data-part');
                this.style.fill = this.style.fill === 'rgb(255, 255, 255)' ? currentColor : '#ffffff';
                
                // Mobile haptic feedback
                if (navigator.vibrate) {
                    navigator.vibrate(50);
                }
                
                console.log('Clicked skull part:', part);
            });
        });

        // Backend communication
        function sendControlCommand(data) {
            fetch('/api/skull-control', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            })
            .then(response => response.json())
            .then(result => {
                console.log('Command sent:', result);
            })
            .catch(error => {
                console.error('Error:', error);
            });
        }

        // Initialize
        updateSkullColor();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "running", 
        "message": "Intel NUC Skull LED controller is active.",
        "leds_active": 10,
        "current_animation": "static",
        "nuc_model": "Skull Canyon"
    })

@app.route('/api/skull-control', methods=['POST'])
def skull_control():
    data = request.json
    animation = data.get('animation', 'static')
    color = data.get('color', '#00ffff')
    brightness = data.get('brightness', 80)
    speed = data.get('speed', 5)
    eye_mode = data.get('eye_mode', 'red')
    
    print(f"💀 Intel NUC Skull Control:")
    print(f"   Animation: {animation}")
    print(f"   Color: {color}")
    print(f"   Brightness: {brightness}%")
    print(f"   Speed: {speed}")
    print(f"   Eye Mode: {eye_mode}")
    
    # Intel NUC specific LED control implementation
    if platform.system() == "Linux":
        try:
            # Intel NUC LED paths (actual paths depend on model)
            nuc_led_paths = {
                'power': '/sys/class/leds/nuc::power/brightness',
                'ring': '/sys/class/leds/nuc::ring/brightness',
                'skull': '/sys/class/leds/nuc::skull/brightness'  # If available
            }
            
            brightness_value = int(brightness * 255 / 100)
            
            for led_name, path in nuc_led_paths.items():
                if os.path.exists(path):
                    with open(path, 'w') as f:
                        f.write(str(brightness_value))
                        print(f"✅ Set {led_name} LED to {brightness_value}")
                        
        except Exception as e:
            print(f"❌ Linux NUC LED control error: {e}")
            
    elif platform.system() == "Windows":
        try:
            # Windows Intel NUC LED control using WMI or utilities
            # This requires Intel NUC WMI drivers or utilities
            cmd = f'powershell -Command "Get-WmiObject -Namespace root\\Intel_NUC -Class Intel_NucLed"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            print(f"🖥️ Windows NUC LED control attempted")
            
        except Exception as e:
            print(f"❌ Windows NUC LED control error: {e}")
    
    return jsonify({
        "status": "success", 
        "message": f"Intel NUC skull LEDs set to {animation} mode with {color} color",
        "animation": animation,
        "color": color,
        "brightness": brightness,
        "eye_mode": eye_mode,
        "nuc_model": "Skull Canyon"
    })

@app.route('/api/preset/<preset_name>', methods=['POST'])
def apply_preset(preset_name):
    presets = {
        'scary': {
            'animation': 'flicker',
            'color': '#ff0000',
            'brightness': 95,
            'speed': 7,
            'eye_mode': 'red'
        },
        'cool': {
            'animation': 'breathing',
            'color': '#0080ff',
            'brightness': 75,
            'speed': 4,
            'eye_mode': 'blue'
        },
        'matrix': {
            'animation': 'pulse',
            'color': '#00ff00',
            'brightness': 90,
            'speed': 6,
            'eye_mode': 'green'
        },
        'neon': {
            'animation': 'rainbow',
            'color': '#ff00ff',
            'brightness': 100,
            'speed': 8,
            'eye_mode': 'rainbow'
        }
    }
    
    if preset_name in presets:
        preset = presets[preset_name]
        print(f"🎭 Applying Intel NUC preset: {preset_name.upper()}")
        return jsonify({"status": "success", "preset": preset_name, "settings": preset})
    else:
        return jsonify({"status": "error", "message": "Preset not found"}), 404

if __name__ == '__main__':
    print("💀 Starting Intel NUC Skull LED Controller...")
    print("🦴 Realistic skull design matching Intel NUC aesthetics")
    print("🌐 Web interface: http://localhost:5002")
    print("📱 Mobile access: http://your-ip:5002")
    print("⚡ Ready to control your Intel NUC skull LEDs!")
    app.run(debug=True, host='0.0.0.0', port=5002)
