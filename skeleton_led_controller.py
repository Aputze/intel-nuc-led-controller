from flask import Flask, render_template_string, request, jsonify
import platform
import subprocess
import os
import time
import json

app = Flask(__name__)

# Realistic Skeleton LED Controller HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Skeleton LEDs">
    <meta name="theme-color" content="#000000">
    <title>💀 Skeleton LED Controller</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background: #000;
            color: #fff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            overflow-x: hidden;
            position: relative;
        }

        /* Animated background */
        .background {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: radial-gradient(circle at 50% 50%, #1a0033 0%, #000000 70%);
            z-index: -2;
        }

        .background::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="stars" x="0" y="0" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="%23444"/><circle cx="15" cy="8" r="0.5" fill="%23666"/><circle cx="8" cy="15" r="0.8" fill="%23555"/></pattern></defs><rect width="100" height="100" fill="url(%23stars)"/></svg>');
            opacity: 0.3;
            animation: twinkle 8s ease-in-out infinite;
        }

        @keyframes twinkle {
            0%, 100% { opacity: 0.3; }
            50% { opacity: 0.6; }
        }

        .container {
            display: flex;
            min-height: 100vh;
            padding: 20px;
            gap: 30px;
        }

        /* Control Panel */
        .control-panel {
            width: 350px;
            background: rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(15px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 25px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        }

        .control-panel h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 24px;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
            background-size: 200% 200%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradientShift 3s ease infinite;
        }

        @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
        }

        .control-group {
            margin-bottom: 25px;
        }

        .control-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #fff;
            text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
        }

        select, input, button {
            width: 100%;
            padding: 12px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
            font-size: 14px;
            transition: all 0.3s ease;
        }

        select:focus, input:focus {
            outline: none;
            border-color: #4ecdc4;
            box-shadow: 0 0 20px rgba(78, 205, 196, 0.3);
        }

        button {
            background: linear-gradient(45deg, #667eea, #764ba2);
            border: none;
            cursor: pointer;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin: 5px 0;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }

        .color-picker {
            width: 100%;
            height: 50px;
            border-radius: 10px;
            border: 2px solid rgba(255, 255, 255, 0.2);
            cursor: pointer;
        }

        .brightness-slider {
            width: 100%;
            height: 8px;
            border-radius: 4px;
            background: linear-gradient(to right, #000, #fff);
            outline: none;
            cursor: pointer;
        }

        /* Skeleton Display */
        .skeleton-display {
            flex: 1;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
        }

        .skeleton-container {
            position: relative;
            width: 400px;
            height: 600px;
            margin: 0 auto;
        }

        .skeleton-svg {
            width: 100%;
            height: 100%;
            filter: drop-shadow(0 0 20px rgba(255, 255, 255, 0.3));
        }

        /* LED Points */
        .led-point {
            cursor: pointer;
            transition: all 0.3s ease;
            animation: pulse 2s ease-in-out infinite;
        }

        .led-point:hover {
            r: 8;
            filter: drop-shadow(0 0 15px currentColor);
        }

        @keyframes pulse {
            0%, 100% { opacity: 0.8; r: 4; }
            50% { opacity: 1; r: 6; }
        }

        @keyframes breathing {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }

        @keyframes wave {
            0%, 100% { transform: translateY(0); }
            25% { transform: translateY(-10px); }
            75% { transform: translateY(10px); }
        }

        .breathing { animation: breathing 3s ease-in-out infinite; }
        .wave { animation: wave 2s ease-in-out infinite; }

        /* Status Panel */
        .status-panel {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: rgba(0, 0, 0, 0.8);
            padding: 15px;
            border-radius: 10px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            min-width: 200px;
        }

        .status-indicator {
            display: flex;
            align-items: center;
            margin: 5px 0;
        }

        .status-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            margin-right: 10px;
            background: #4ecdc4;
            animation: pulse 1s ease-in-out infinite;
        }

        /* Responsive Design */
        @media (max-width: 768px) {
            .container {
                flex-direction: column;
                padding: 10px;
                gap: 20px;
            }

            .control-panel {
                width: 100%;
                order: 2;
            }

            .skeleton-container {
                width: 300px;
                height: 450px;
            }
        }

        /* Preset Animations */
        .preset-buttons {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 15px;
        }

        .preset-btn {
            padding: 8px;
            font-size: 12px;
            background: linear-gradient(45deg, #ff6b6b, #ee5a52);
        }

        .preset-btn:nth-child(2) { background: linear-gradient(45deg, #4ecdc4, #44a08d); }
        .preset-btn:nth-child(3) { background: linear-gradient(45deg, #feca57, #ff9ff3); }
        .preset-btn:nth-child(4) { background: linear-gradient(45deg, #8e44ad, #3742fa); }
    </style>
</head>
<body>
    <div class="background"></div>
    
    <div class="container">
        <!-- Control Panel -->
        <div class="control-panel">
            <h1>💀 Skeleton LED Controller</h1>
            
            <div class="control-group">
                <label>🎨 LED Color</label>
                <input type="color" class="color-picker" id="colorPicker" value="#4ecdc4">
            </div>

            <div class="control-group">
                <label>💡 Brightness</label>
                <input type="range" class="brightness-slider" id="brightnessSlider" min="0" max="100" value="80">
                <span id="brightnessValue">80%</span>
            </div>

            <div class="control-group">
                <label>🎭 Animation Mode</label>
                <select id="animationMode">
                    <option value="static">Static</option>
                    <option value="breathing">Breathing</option>
                    <option value="wave">Wave</option>
                    <option value="rainbow">Rainbow Cycle</option>
                    <option value="lightning">Lightning</option>
                    <option value="heartbeat">Heartbeat</option>
                </select>
            </div>

            <div class="control-group">
                <label>⚡ Animation Speed</label>
                <input type="range" id="speedSlider" min="1" max="10" value="5">
                <span id="speedValue">5</span>
            </div>

            <div class="control-group">
                <label>🦴 Target Bones</label>
                <select id="targetBones" multiple>
                    <option value="skull">Skull</option>
                    <option value="spine">Spine</option>
                    <option value="ribs">Ribs</option>
                    <option value="arms">Arms</option>
                    <option value="legs">Legs</option>
                    <option value="all" selected>All Bones</option>
                </select>
            </div>

            <button onclick="applySettings()">🚀 Apply Settings</button>
            <button onclick="powerToggle()">⚡ Power Toggle</button>
            
            <div class="preset-buttons">
                <button class="preset-btn" onclick="presetSpooky()">👻 Spooky</button>
                <button class="preset-btn" onclick="presetRave()">🎉 Rave</button>
                <button class="preset-btn" onclick="presetCalm()">😌 Calm</button>
                <button class="preset-btn" onclick="presetEnergy()">⚡ Energy</button>
            </div>
        </div>

        <!-- Skeleton Display -->
        <div class="skeleton-display">
            <div class="skeleton-container">
                <svg class="skeleton-svg" viewBox="0 0 400 600" xmlns="http://www.w3.org/2000/svg">
                    <!-- Skeleton Structure -->
                    
                    <!-- Skull -->
                    <g id="skull">
                        <ellipse cx="200" cy="80" rx="45" ry="50" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle cx="185" cy="70" r="8" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle cx="215" cy="70" r="8" fill="none" stroke="#fff" stroke-width="2"/>
                        <path d="M180 95 Q200 105 220 95" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="200" cy="60" r="4" fill="#4ecdc4" data-bone="skull"/>
                    </g>

                    <!-- Spine -->
                    <g id="spine">
                        <line x1="200" y1="130" x2="200" y2="180" stroke="#fff" stroke-width="3"/>
                        <line x1="200" y1="180" x2="200" y2="230" stroke="#fff" stroke-width="3"/>
                        <line x1="200" y1="230" x2="200" y2="280" stroke="#fff" stroke-width="3"/>
                        <line x1="200" y1="280" x2="200" y2="330" stroke="#fff" stroke-width="3"/>
                        <circle class="led-point" cx="200" cy="150" r="4" fill="#4ecdc4" data-bone="spine"/>
                        <circle class="led-point" cx="200" cy="200" r="4" fill="#4ecdc4" data-bone="spine"/>
                        <circle class="led-point" cx="200" cy="250" r="4" fill="#4ecdc4" data-bone="spine"/>
                        <circle class="led-point" cx="200" cy="300" r="4" fill="#4ecdc4" data-bone="spine"/>
                    </g>

                    <!-- Ribs -->
                    <g id="ribs">
                        <path d="M200 150 Q160 160 150 180 Q160 200 200 200" fill="none" stroke="#fff" stroke-width="2"/>
                        <path d="M200 150 Q240 160 250 180 Q240 200 200 200" fill="none" stroke="#fff" stroke-width="2"/>
                        <path d="M200 170 Q165 175 155 190 Q165 205 200 210" fill="none" stroke="#fff" stroke-width="2"/>
                        <path d="M200 170 Q235 175 245 190 Q235 205 200 210" fill="none" stroke="#fff" stroke-width="2"/>
                        <path d="M200 190 Q170 195 160 210 Q170 225 200 230" fill="none" stroke="#fff" stroke-width="2"/>
                        <path d="M200 190 Q230 195 240 210 Q230 225 200 230" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="175" cy="175" r="4" fill="#4ecdc4" data-bone="ribs"/>
                        <circle class="led-point" cx="225" cy="175" r="4" fill="#4ecdc4" data-bone="ribs"/>
                        <circle class="led-point" cx="170" cy="200" r="4" fill="#4ecdc4" data-bone="ribs"/>
                        <circle class="led-point" cx="230" cy="200" r="4" fill="#4ecdc4" data-bone="ribs"/>
                    </g>

                    <!-- Left Arm -->
                    <g id="leftArm">
                        <line x1="200" y1="160" x2="160" y2="180" stroke="#fff" stroke-width="3"/>
                        <line x1="160" y1="180" x2="130" y2="220" stroke="#fff" stroke-width="3"/>
                        <line x1="130" y1="220" x2="110" y2="260" stroke="#fff" stroke-width="3"/>
                        <circle cx="160" cy="180" r="6" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle cx="130" cy="220" r="5" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="160" cy="180" r="4" fill="#4ecdc4" data-bone="arms"/>
                        <circle class="led-point" cx="130" cy="220" r="4" fill="#4ecdc4" data-bone="arms"/>
                        <circle class="led-point" cx="110" cy="260" r="4" fill="#4ecdc4" data-bone="arms"/>
                    </g>

                    <!-- Right Arm -->
                    <g id="rightArm">
                        <line x1="200" y1="160" x2="240" y2="180" stroke="#fff" stroke-width="3"/>
                        <line x1="240" y1="180" x2="270" y2="220" stroke="#fff" stroke-width="3"/>
                        <line x1="270" y1="220" x2="290" y2="260" stroke="#fff" stroke-width="3"/>
                        <circle cx="240" cy="180" r="6" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle cx="270" cy="220" r="5" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="240" cy="180" r="4" fill="#4ecdc4" data-bone="arms"/>
                        <circle class="led-point" cx="270" cy="220" r="4" fill="#4ecdc4" data-bone="arms"/>
                        <circle class="led-point" cx="290" cy="260" r="4" fill="#4ecdc4" data-bone="arms"/>
                    </g>

                    <!-- Pelvis -->
                    <g id="pelvis">
                        <ellipse cx="200" cy="330" rx="40" ry="15" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="200" cy="330" r="4" fill="#4ecdc4" data-bone="pelvis"/>
                    </g>

                    <!-- Left Leg -->
                    <g id="leftLeg">
                        <line x1="180" y1="340" x2="170" y2="420" stroke="#fff" stroke-width="3"/>
                        <line x1="170" y1="420" x2="165" y2="500" stroke="#fff" stroke-width="3"/>
                        <line x1="165" y1="500" x2="160" y2="550" stroke="#fff" stroke-width="2"/>
                        <circle cx="170" cy="420" r="6" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle cx="165" cy="500" r="5" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="170" cy="420" r="4" fill="#4ecdc4" data-bone="legs"/>
                        <circle class="led-point" cx="165" cy="500" r="4" fill="#4ecdc4" data-bone="legs"/>
                        <circle class="led-point" cx="160" cy="550" r="4" fill="#4ecdc4" data-bone="legs"/>
                    </g>

                    <!-- Right Leg -->
                    <g id="rightLeg">
                        <line x1="220" y1="340" x2="230" y2="420" stroke="#fff" stroke-width="3"/>
                        <line x1="230" y1="420" x2="235" y2="500" stroke="#fff" stroke-width="3"/>
                        <line x1="235" y1="500" x2="240" y2="550" stroke="#fff" stroke-width="2"/>
                        <circle cx="230" cy="420" r="6" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle cx="235" cy="500" r="5" fill="none" stroke="#fff" stroke-width="2"/>
                        <circle class="led-point" cx="230" cy="420" r="4" fill="#4ecdc4" data-bone="legs"/>
                        <circle class="led-point" cx="235" cy="500" r="4" fill="#4ecdc4" data-bone="legs"/>
                        <circle class="led-point" cx="240" cy="550" r="4" fill="#4ecdc4" data-bone="legs"/>
                    </g>
                </svg>
            </div>
        </div>
    </div>

    <!-- Status Panel -->
    <div class="status-panel">
        <div class="status-indicator">
            <div class="status-dot"></div>
            <span>Controller Active</span>
        </div>
        <div id="activeAnimation">Animation: Static</div>
        <div id="ledCount">LEDs: 16 Active</div>
        <div id="connectionStatus">Intel NUC: Connected</div>
    </div>

    <script>
        let currentAnimation = 'static';
        let currentColor = '#4ecdc4';
        let isAnimating = true;

        // Initialize UI
        document.addEventListener('DOMContentLoaded', function() {
            updateBrightnessDisplay();
            updateSpeedDisplay();
            applySettings();
        });

        // Color and brightness controls
        document.getElementById('colorPicker').addEventListener('change', function() {
            currentColor = this.value;
            updateLEDColors();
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

        function updateLEDColors() {
            const ledPoints = document.querySelectorAll('.led-point');
            ledPoints.forEach(led => {
                led.setAttribute('fill', currentColor);
            });
        }

        function updateLEDOpacity(opacity) {
            const ledPoints = document.querySelectorAll('.led-point');
            ledPoints.forEach(led => {
                led.style.opacity = opacity;
            });
        }

        function updateAnimationSpeed(speed) {
            const skeleton = document.querySelector('.skeleton-svg');
            const animationDuration = (11 - speed) * 0.3; // Inverse relationship
            skeleton.style.animationDuration = animationDuration + 's';
        }

        // Animation modes
        function applySettings() {
            const mode = document.getElementById('animationMode').value;
            const skeleton = document.querySelector('.skeleton-svg');
            
            // Remove existing animation classes
            skeleton.classList.remove('breathing', 'wave');
            
            // Apply new animation
            switch(mode) {
                case 'breathing':
                    skeleton.classList.add('breathing');
                    startBreathingAnimation();
                    break;
                case 'wave':
                    skeleton.classList.add('wave');
                    startWaveAnimation();
                    break;
                case 'rainbow':
                    startRainbowAnimation();
                    break;
                case 'lightning':
                    startLightningAnimation();
                    break;
                case 'heartbeat':
                    startHeartbeatAnimation();
                    break;
                default:
                    stopAllAnimations();
            }
            
            currentAnimation = mode;
            document.getElementById('activeAnimation').textContent = 'Animation: ' + mode.charAt(0).toUpperCase() + mode.slice(1);
            
            // Send to backend
            sendControlCommand({
                animation: mode,
                color: currentColor,
                brightness: document.getElementById('brightnessSlider').value,
                speed: document.getElementById('speedSlider').value,
                target_bones: Array.from(document.getElementById('targetBones').selectedOptions).map(o => o.value)
            });
        }

        // Animation functions
        function startBreathingAnimation() {
            const ledPoints = document.querySelectorAll('.led-point');
            ledPoints.forEach((led, index) => {
                setTimeout(() => {
                    led.style.animation = 'pulse 3s ease-in-out infinite';
                }, index * 100);
            });
        }

        function startWaveAnimation() {
            const ledPoints = document.querySelectorAll('.led-point');
            ledPoints.forEach((led, index) => {
                setTimeout(() => {
                    led.style.animation = 'wave 2s ease-in-out infinite';
                }, index * 150);
            });
        }

        function startRainbowAnimation() {
            const ledPoints = document.querySelectorAll('.led-point');
            let hue = 0;
            
            setInterval(() => {
                ledPoints.forEach((led, index) => {
                    const color = `hsl(${(hue + index * 20) % 360}, 100%, 60%)`;
                    led.setAttribute('fill', color);
                });
                hue = (hue + 5) % 360;
            }, 100);
        }

        function startLightningAnimation() {
            const ledPoints = document.querySelectorAll('.led-point');
            
            setInterval(() => {
                const randomLed = ledPoints[Math.floor(Math.random() * ledPoints.length)];
                randomLed.style.fill = '#ffffff';
                randomLed.style.filter = 'drop-shadow(0 0 20px #ffffff)';
                
                setTimeout(() => {
                    randomLed.style.fill = currentColor;
                    randomLed.style.filter = '';
                }, 200);
            }, 800);
        }

        function startHeartbeatAnimation() {
            const skeleton = document.querySelector('.skeleton-svg');
            let scale = 1;
            let growing = true;
            
            setInterval(() => {
                if (growing) {
                    scale += 0.02;
                    if (scale >= 1.1) growing = false;
                } else {
                    scale -= 0.02;
                    if (scale <= 1) growing = true;
                }
                skeleton.style.transform = `scale(${scale})`;
            }, 50);
        }

        function stopAllAnimations() {
            const ledPoints = document.querySelectorAll('.led-point');
            const skeleton = document.querySelector('.skeleton-svg');
            
            ledPoints.forEach(led => {
                led.style.animation = 'pulse 2s ease-in-out infinite';
            });
            skeleton.style.transform = 'scale(1)';
        }

        // Preset functions
        function presetSpooky() {
            document.getElementById('colorPicker').value = '#ff4757';
            document.getElementById('animationMode').value = 'lightning';
            document.getElementById('brightnessSlider').value = 90;
            currentColor = '#ff4757';
            applySettings();
        }

        function presetRave() {
            document.getElementById('animationMode').value = 'rainbow';
            document.getElementById('speedSlider').value = 8;
            document.getElementById('brightnessSlider').value = 100;
            applySettings();
        }

        function presetCalm() {
            document.getElementById('colorPicker').value = '#74b9ff';
            document.getElementById('animationMode').value = 'breathing';
            document.getElementById('speedSlider').value = 3;
            document.getElementById('brightnessSlider').value = 60;
            currentColor = '#74b9ff';
            applySettings();
        }

        function presetEnergy() {
            document.getElementById('colorPicker').value = '#00cec9';
            document.getElementById('animationMode').value = 'heartbeat';
            document.getElementById('speedSlider').value = 7;
            document.getElementById('brightnessSlider').value = 95;
            currentColor = '#00cec9';
            applySettings();
        }

        function powerToggle() {
            const ledPoints = document.querySelectorAll('.led-point');
            const isOn = ledPoints[0].style.opacity !== '0';
            
            ledPoints.forEach(led => {
                led.style.opacity = isOn ? '0' : '1';
            });
            
            document.getElementById('connectionStatus').textContent = 
                isOn ? 'Intel NUC: Standby' : 'Intel NUC: Connected';
        }

        // Individual LED control
        document.querySelectorAll('.led-point').forEach(led => {
            led.addEventListener('click', function() {
                const bone = this.getAttribute('data-bone');
                this.style.fill = this.style.fill === 'rgb(255, 255, 255)' ? currentColor : '#ffffff';
                
                // Mobile haptic feedback
                if (navigator.vibrate) {
                    navigator.vibrate(50);
                }
            });
        });

        // Backend communication
        function sendControlCommand(data) {
            fetch('/api/skeleton-control', {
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
        updateLEDColors();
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
        "message": "Skeleton LED controller is active.",
        "leds_active": 16,
        "current_animation": "static"
    })

@app.route('/api/skeleton-control', methods=['POST'])
def skeleton_control():
    data = request.json
    animation = data.get('animation', 'static')
    color = data.get('color', '#4ecdc4')
    brightness = data.get('brightness', 80)
    speed = data.get('speed', 5)
    target_bones = data.get('target_bones', ['all'])
    
    print(f"🦴 Skeleton Control:")
    print(f"   Animation: {animation}")
    print(f"   Color: {color}")
    print(f"   Brightness: {brightness}%")
    print(f"   Speed: {speed}")
    print(f"   Target Bones: {', '.join(target_bones)}")
    
    # Here you would implement the actual Intel NUC LED control
    # This is a placeholder for the real hardware interaction
    
    if platform.system() == "Linux":
        # Linux sysfs interface for Intel NUC LEDs
        try:
            # Example paths (actual paths may vary by NUC model)
            led_paths = [
                "/sys/class/leds/intel_nuc::power/brightness",
                "/sys/class/leds/intel_nuc::ring/brightness",
                "/sys/class/leds/intel_nuc::skull/brightness"  # Custom LED if available
            ]
            
            brightness_value = int(brightness * 255 / 100)  # Convert to 0-255 range
            
            for path in led_paths:
                if os.path.exists(path):
                    with open(path, 'w') as f:
                        f.write(str(brightness_value))
                        
        except Exception as e:
            print(f"Linux LED control error: {e}")
            
    elif platform.system() == "Windows":
        # Windows WMI or registry manipulation
        try:
            # This would require Intel NUC specific drivers/utilities
            # Placeholder for actual Windows LED control
            print("Windows LED control - would use WMI or Intel utilities")
        except Exception as e:
            print(f"Windows LED control error: {e}")
    
    return jsonify({
        "status": "success", 
        "message": f"Skeleton LEDs set to {animation} mode with {color} color",
        "animation": animation,
        "color": color,
        "brightness": brightness,
        "target_bones": target_bones
    })

@app.route('/api/preset/<preset_name>', methods=['POST'])
def apply_preset(preset_name):
    presets = {
        'spooky': {
            'animation': 'lightning',
            'color': '#ff4757',
            'brightness': 90,
            'speed': 6
        },
        'rave': {
            'animation': 'rainbow',
            'color': '#4ecdc4',
            'brightness': 100,
            'speed': 8
        },
        'calm': {
            'animation': 'breathing',
            'color': '#74b9ff',
            'brightness': 60,
            'speed': 3
        },
        'energy': {
            'animation': 'heartbeat',
            'color': '#00cec9',
            'brightness': 95,
            'speed': 7
        }
    }
    
    if preset_name in presets:
        preset = presets[preset_name]
        print(f"🎭 Applying preset: {preset_name.upper()}")
        return jsonify({"status": "success", "preset": preset_name, "settings": preset})
    else:
        return jsonify({"status": "error", "message": "Preset not found"}), 404

if __name__ == '__main__':
    print("💀 Starting Skeleton LED Controller...")
    print("🦴 Realistic skeleton animation with LED control")
    print("🌐 Web interface: http://localhost:5002")
    print("📱 Mobile access: http://your-ip:5002")
    print("⚡ Ready to control your skeleton LEDs!")
    app.run(debug=True, host='0.0.0.0', port=5002)
