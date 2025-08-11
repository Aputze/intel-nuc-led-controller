#!/usr/bin/env python3
"""
Intel NUC LED Controller
Web-based application to control skeleton LEDs on Intel NUC

Supports:
- Power LED control
- Ring LED control 
- Color patterns
- Brightness control
- Custom effects
"""

from flask import Flask, render_template_string, request, jsonify
import subprocess
import os
import time
import threading
from enum import Enum

app = Flask(__name__)

class LEDState(Enum):
    OFF = "off"
    ON = "on"
    BLINK_FAST = "blink_fast"
    BLINK_MEDIUM = "blink_medium"
    BLINK_SLOW = "blink_slow"
    FADE = "fade"
    BREATHE = "breathe"

class LEDColor(Enum):
    BLUE = "blue"
    AMBER = "amber"
    GREEN = "green"
    RED = "red"
    WHITE = "white"
    CYAN = "cyan"
    PINK = "pink"
    YELLOW = "yellow"

class NUCLEDController:
    def __init__(self):
        self.power_led_state = LEDState.ON
        self.ring_led_state = LEDState.OFF
        self.power_led_color = LEDColor.BLUE
        self.ring_led_color = LEDColor.BLUE
        self.brightness = 100
        self.custom_pattern_running = False
        
    def set_power_led(self, state: LEDState, color: LEDColor = None):
        """Control the power LED"""
        try:
            if color:
                self.power_led_color = color
            self.power_led_state = state
            
            # Intel NUC LED control via sysfs (Linux) or WMI (Windows)
            if os.name == 'posix':  # Linux
                self._set_linux_led('power', state, color or self.power_led_color)
            else:  # Windows
                self._set_windows_led('power', state, color or self.power_led_color)
                
            return True
        except Exception as e:
            print(f"Error setting power LED: {e}")
            return False
    
    def set_ring_led(self, state: LEDState, color: LEDColor = None):
        """Control the ring LED"""
        try:
            if color:
                self.ring_led_color = color
            self.ring_led_state = state
            
            if os.name == 'posix':  # Linux
                self._set_linux_led('ring', state, color or self.ring_led_color)
            else:  # Windows
                self._set_windows_led('ring', state, color or self.ring_led_color)
                
            return True
        except Exception as e:
            print(f"Error setting ring LED: {e}")
            return False
    
    def _set_linux_led(self, led_type, state, color):
        """Set LED using Linux sysfs interface"""
        try:
            # Common paths for Intel NUC LEDs
            base_path = f"/sys/class/leds/nuc::{led_type}::{color.value}"
            
            if os.path.exists(f"{base_path}/brightness"):
                # Set brightness
                brightness_val = self.brightness if state != LEDState.OFF else 0
                with open(f"{base_path}/brightness", 'w') as f:
                    f.write(str(brightness_val))
                
                # Set pattern
                if os.path.exists(f"{base_path}/trigger"):
                    trigger = self._get_linux_trigger(state)
                    with open(f"{base_path}/trigger", 'w') as f:
                        f.write(trigger)
            else:
                # Fallback: try intel_nuc_led driver
                self._use_intel_nuc_led_driver(led_type, state, color)
                
        except Exception as e:
            print(f"Linux LED control error: {e}")
    
    def _set_windows_led(self, led_type, state, color):
        """Set LED using Windows WMI interface"""
        try:
            # Use PowerShell WMI commands for Intel NUC LED control
            powershell_cmd = f"""
            $namespace = "root\\Intel_NUC"
            $class = "Intel_NUC_LED"
            $led = Get-WmiObject -Namespace $namespace -Class $class -Filter "LEDType='{led_type}'"
            if ($led) {{
                $led.SetLEDState('{state.value}', '{color.value}', {self.brightness})
            }}
            """
            
            result = subprocess.run([
                "powershell", "-Command", powershell_cmd
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                # Fallback: try direct registry manipulation
                self._use_windows_registry(led_type, state, color)
                
        except Exception as e:
            print(f"Windows LED control error: {e}")
    
    def _use_intel_nuc_led_driver(self, led_type, state, color):
        """Use the intel_nuc_led kernel module"""
        try:
            # Map our enums to driver values
            driver_state = {
                LEDState.OFF: 0,
                LEDState.ON: 1,
                LEDState.BLINK_FAST: 2,
                LEDState.BLINK_MEDIUM: 3,
                LEDState.BLINK_SLOW: 4,
                LEDState.FADE: 5,
                LEDState.BREATHE: 6
            }
            
            driver_color = {
                LEDColor.BLUE: 0,
                LEDColor.AMBER: 1,
                LEDColor.GREEN: 2,
                LEDColor.RED: 3,
                LEDColor.WHITE: 4,
                LEDColor.CYAN: 5,
                LEDColor.PINK: 6,
                LEDColor.YELLOW: 7
            }
            
            # Use the driver interface
            cmd = f"echo '{driver_state[state]} {driver_color[color]} {self.brightness}' > /proc/acpi/intel_nuc_led/{led_type}"
            subprocess.run(cmd, shell=True, check=True)
            
        except Exception as e:
            print(f"Intel NUC LED driver error: {e}")
    
    def _use_windows_registry(self, led_type, state, color):
        """Fallback: Windows registry manipulation"""
        try:
            # This is a simplified approach - actual implementation would depend on NUC model
            reg_key = f"HKEY_LOCAL_MACHINE\\HARDWARE\\ACPI\\DSDT\\INUC\\LED\\{led_type.upper()}"
            
            # Set color
            subprocess.run([
                "reg", "add", reg_key, "/v", "Color", "/t", "REG_DWORD", 
                "/d", str(list(LEDColor).index(color)), "/f"
            ], capture_output=True)
            
            # Set state
            subprocess.run([
                "reg", "add", reg_key, "/v", "State", "/t", "REG_DWORD",
                "/d", str(list(LEDState).index(state)), "/f"
            ], capture_output=True)
            
        except Exception as e:
            print(f"Registry LED control error: {e}")
    
    def _get_linux_trigger(self, state):
        """Map LED state to Linux trigger"""
        trigger_map = {
            LEDState.OFF: "none",
            LEDState.ON: "none",
            LEDState.BLINK_FAST: "timer",
            LEDState.BLINK_MEDIUM: "timer", 
            LEDState.BLINK_SLOW: "timer",
            LEDState.FADE: "heartbeat",
            LEDState.BREATHE: "breathing"
        }
        return trigger_map.get(state, "none")
    
    def start_custom_pattern(self, pattern_name):
        """Start a custom LED pattern"""
        self.custom_pattern_running = True
        thread = threading.Thread(target=self._run_custom_pattern, args=(pattern_name,))
        thread.daemon = True
        thread.start()
    
    def stop_custom_pattern(self):
        """Stop custom pattern"""
        self.custom_pattern_running = False
    
    def _run_custom_pattern(self, pattern_name):
        """Run custom LED patterns"""
        patterns = {
            "police": self._police_pattern,
            "rainbow": self._rainbow_pattern,
            "pulse": self._pulse_pattern,
            "disco": self._disco_pattern,
            "breathing": self._breathing_pattern
        }
        
        if pattern_name in patterns:
            patterns[pattern_name]()
    
    def _police_pattern(self):
        """Police siren pattern"""
        while self.custom_pattern_running:
            self.set_power_led(LEDState.ON, LEDColor.RED)
            self.set_ring_led(LEDState.OFF)
            time.sleep(0.3)
            self.set_power_led(LEDState.OFF)
            self.set_ring_led(LEDState.ON, LEDColor.BLUE)
            time.sleep(0.3)
    
    def _rainbow_pattern(self):
        """Rainbow cycle pattern"""
        colors = [LEDColor.RED, LEDColor.AMBER, LEDColor.YELLOW, 
                 LEDColor.GREEN, LEDColor.CYAN, LEDColor.BLUE, LEDColor.PINK]
        
        while self.custom_pattern_running:
            for color in colors:
                if not self.custom_pattern_running:
                    break
                self.set_power_led(LEDState.ON, color)
                self.set_ring_led(LEDState.ON, color)
                time.sleep(0.5)
    
    def _pulse_pattern(self):
        """Pulsing pattern"""
        while self.custom_pattern_running:
            self.set_power_led(LEDState.BREATHE, LEDColor.BLUE)
            self.set_ring_led(LEDState.BREATHE, LEDColor.BLUE)
            time.sleep(2)
    
    def _disco_pattern(self):
        """Disco pattern"""
        colors = list(LEDColor)
        while self.custom_pattern_running:
            import random
            power_color = random.choice(colors)
            ring_color = random.choice(colors)
            self.set_power_led(LEDState.BLINK_FAST, power_color)
            self.set_ring_led(LEDState.BLINK_FAST, ring_color)
            time.sleep(0.2)
    
    def _breathing_pattern(self):
        """Breathing pattern"""
        while self.custom_pattern_running:
            self.set_power_led(LEDState.BREATHE, LEDColor.WHITE)
            self.set_ring_led(LEDState.BREATHE, LEDColor.WHITE)
            time.sleep(3)

# Global controller instance
led_controller = NUCLEDController()

# HTML Template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🖥️ Intel NUC LED Controller</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: white;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 30px;
            backdrop-filter: blur(10px);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        }
        
        h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5rem;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }
        
        .led-section {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 25px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        .led-section h2 {
            margin-bottom: 20px;
            color: #fff;
            font-size: 1.5rem;
        }
        
        .control-group {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
            align-items: center;
            flex-wrap: wrap;
        }
        
        .control-group label {
            font-weight: 600;
            min-width: 80px;
        }
        
        select, input[type="range"], button {
            padding: 10px 15px;
            border: none;
            border-radius: 8px;
            background: rgba(255, 255, 255, 0.2);
            color: white;
            font-size: 14px;
            backdrop-filter: blur(5px);
            border: 1px solid rgba(255, 255, 255, 0.3);
        }
        
        select option {
            background: #333;
            color: white;
        }
        
        button {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: 600;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(79, 70, 229, 0.4);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button.danger {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        }
        
        button.success {
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        }
        
        .pattern-buttons {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
            gap: 10px;
            margin-top: 20px;
        }
        
        .brightness-container {
            display: flex;
            align-items: center;
            gap: 15px;
            width: 100%;
        }
        
        .brightness-container input[type="range"] {
            flex: 1;
        }
        
        .brightness-value {
            min-width: 40px;
            text-align: center;
            font-weight: bold;
        }
        
        .status {
            background: rgba(16, 185, 129, 0.2);
            border: 1px solid rgba(16, 185, 129, 0.4);
            padding: 15px;
            border-radius: 10px;
            margin-top: 20px;
            text-align: center;
        }
        
        .preview {
            width: 60px;
            height: 60px;
            border-radius: 50%;
            border: 3px solid white;
            margin: 0 auto 20px;
            transition: all 0.3s ease;
            box-shadow: 0 0 20px rgba(255, 255, 255, 0.3);
        }
        
        .preview.blue { background: #3b82f6; }
        .preview.amber { background: #f59e0b; }
        .preview.green { background: #10b981; }
        .preview.red { background: #ef4444; }
        .preview.white { background: #ffffff; }
        .preview.cyan { background: #06b6d4; }
        .preview.pink { background: #ec4899; }
        .preview.yellow { background: #eab308; }
        
        @media (max-width: 768px) {
            .container {
                padding: 20px;
                margin: 10px;
            }
            
            .control-group {
                flex-direction: column;
                align-items: stretch;
            }
            
            .pattern-buttons {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🖥️ Intel NUC LED Controller</h1>
        
        <!-- Power LED Section -->
        <div class="led-section">
            <h2>💡 Power LED</h2>
            <div class="preview blue" id="power-preview"></div>
            
            <div class="control-group">
                <label>State:</label>
                <select id="power-state">
                    <option value="off">Off</option>
                    <option value="on" selected>On</option>
                    <option value="blink_fast">Blink Fast</option>
                    <option value="blink_medium">Blink Medium</option>
                    <option value="blink_slow">Blink Slow</option>
                    <option value="fade">Fade</option>
                    <option value="breathe">Breathe</option>
                </select>
                
                <label>Color:</label>
                <select id="power-color">
                    <option value="blue" selected>Blue</option>
                    <option value="amber">Amber</option>
                    <option value="green">Green</option>
                    <option value="red">Red</option>
                    <option value="white">White</option>
                    <option value="cyan">Cyan</option>
                    <option value="pink">Pink</option>
                    <option value="yellow">Yellow</option>
                </select>
                
                <button onclick="setPowerLED()">Apply</button>
            </div>
        </div>
        
        <!-- Ring LED Section -->
        <div class="led-section">
            <h2>⭕ Ring LED</h2>
            <div class="preview blue" id="ring-preview"></div>
            
            <div class="control-group">
                <label>State:</label>
                <select id="ring-state">
                    <option value="off" selected>Off</option>
                    <option value="on">On</option>
                    <option value="blink_fast">Blink Fast</option>
                    <option value="blink_medium">Blink Medium</option>
                    <option value="blink_slow">Blink Slow</option>
                    <option value="fade">Fade</option>
                    <option value="breathe">Breathe</option>
                </select>
                
                <label>Color:</label>
                <select id="ring-color">
                    <option value="blue" selected>Blue</option>
                    <option value="amber">Amber</option>
                    <option value="green">Green</option>
                    <option value="red">Red</option>
                    <option value="white">White</option>
                    <option value="cyan">Cyan</option>
                    <option value="pink">Pink</option>
                    <option value="yellow">Yellow</option>
                </select>
                
                <button onclick="setRingLED()">Apply</button>
            </div>
        </div>
        
        <!-- Brightness Control -->
        <div class="led-section">
            <h2>🔆 Brightness Control</h2>
            <div class="brightness-container">
                <label>Brightness:</label>
                <input type="range" id="brightness" min="0" max="100" value="100" 
                       oninput="updateBrightness(this.value)">
                <span class="brightness-value" id="brightness-value">100%</span>
            </div>
        </div>
        
        <!-- Custom Patterns -->
        <div class="led-section">
            <h2>🎨 Custom Patterns</h2>
            <div class="pattern-buttons">
                <button onclick="startPattern('police')">🚨 Police</button>
                <button onclick="startPattern('rainbow')">🌈 Rainbow</button>
                <button onclick="startPattern('pulse')">💓 Pulse</button>
                <button onclick="startPattern('disco')">🕺 Disco</button>
                <button onclick="startPattern('breathing')">😴 Breathing</button>
                <button class="danger" onclick="stopPattern()">⏹️ Stop</button>
            </div>
        </div>
        
        <!-- Quick Controls -->
        <div class="led-section">
            <h2>⚡ Quick Controls</h2>
            <div class="pattern-buttons">
                <button class="success" onclick="allOn()">🔛 All On</button>
                <button class="danger" onclick="allOff()">⭕ All Off</button>
                <button onclick="testSequence()">🧪 Test</button>
                <button onclick="resetToDefault()">🔄 Reset</button>
            </div>
        </div>
        
        <div class="status" id="status">
            Ready to control your Intel NUC LEDs!
        </div>
    </div>

    <script>
        function updatePreview(element, color) {
            element.className = `preview ${color}`;
        }
        
        function updateStatus(message, isError = false) {
            const status = document.getElementById('status');
            status.textContent = message;
            status.style.background = isError ? 
                'rgba(239, 68, 68, 0.2)' : 
                'rgba(16, 185, 129, 0.2)';
            status.style.borderColor = isError ? 
                'rgba(239, 68, 68, 0.4)' : 
                'rgba(16, 185, 129, 0.4)';
        }
        
        function setPowerLED() {
            const state = document.getElementById('power-state').value;
            const color = document.getElementById('power-color').value;
            
            fetch('/api/power-led', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ state, color })
            })
            .then(response => response.json())
            .then(data => {
                updateStatus(data.message, !data.success);
                if (data.success) {
                    updatePreview(document.getElementById('power-preview'), color);
                }
            })
            .catch(error => updateStatus(`Error: ${error.message}`, true));
        }
        
        function setRingLED() {
            const state = document.getElementById('ring-state').value;
            const color = document.getElementById('ring-color').value;
            
            fetch('/api/ring-led', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ state, color })
            })
            .then(response => response.json())
            .then(data => {
                updateStatus(data.message, !data.success);
                if (data.success) {
                    updatePreview(document.getElementById('ring-preview'), color);
                }
            })
            .catch(error => updateStatus(`Error: ${error.message}`, true));
        }
        
        function updateBrightness(value) {
            document.getElementById('brightness-value').textContent = value + '%';
            
            fetch('/api/brightness', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ brightness: parseInt(value) })
            })
            .then(response => response.json())
            .then(data => updateStatus(data.message, !data.success))
            .catch(error => updateStatus(`Error: ${error.message}`, true));
        }
        
        function startPattern(pattern) {
            fetch('/api/pattern/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ pattern })
            })
            .then(response => response.json())
            .then(data => updateStatus(data.message, !data.success))
            .catch(error => updateStatus(`Error: ${error.message}`, true));
        }
        
        function stopPattern() {
            fetch('/api/pattern/stop', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => updateStatus(data.message, !data.success))
            .catch(error => updateStatus(`Error: ${error.message}`, true));
        }
        
        function allOn() {
            document.getElementById('power-state').value = 'on';
            document.getElementById('ring-state').value = 'on';
            setPowerLED();
            setTimeout(setRingLED, 100);
        }
        
        function allOff() {
            document.getElementById('power-state').value = 'off';
            document.getElementById('ring-state').value = 'off';
            setPowerLED();
            setTimeout(setRingLED, 100);
        }
        
        function testSequence() {
            updateStatus('Running test sequence...');
            fetch('/api/test', { method: 'POST' })
            .then(response => response.json())
            .then(data => updateStatus(data.message, !data.success))
            .catch(error => updateStatus(`Error: ${error.message}`, true));
        }
        
        function resetToDefault() {
            document.getElementById('power-state').value = 'on';
            document.getElementById('power-color').value = 'blue';
            document.getElementById('ring-state').value = 'off';
            document.getElementById('ring-color').value = 'blue';
            document.getElementById('brightness').value = 100;
            updateBrightness(100);
            setPowerLED();
            setTimeout(setRingLED, 100);
        }
        
        // Update previews on color change
        document.getElementById('power-color').addEventListener('change', function() {
            updatePreview(document.getElementById('power-preview'), this.value);
        });
        
        document.getElementById('ring-color').addEventListener('change', function() {
            updatePreview(document.getElementById('ring-preview'), this.value);
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Main LED controller interface"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/power-led', methods=['POST'])
def set_power_led_api():
    """API endpoint for power LED control"""
    try:
        data = request.get_json()
        state = LEDState(data['state'])
        color = LEDColor(data['color'])
        
        success = led_controller.set_power_led(state, color)
        
        return jsonify({
            'success': success,
            'message': f'Power LED set to {state.value} {color.value}' if success else 'Failed to set power LED'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/ring-led', methods=['POST'])
def set_ring_led_api():
    """API endpoint for ring LED control"""
    try:
        data = request.get_json()
        state = LEDState(data['state'])
        color = LEDColor(data['color'])
        
        success = led_controller.set_ring_led(state, color)
        
        return jsonify({
            'success': success,
            'message': f'Ring LED set to {state.value} {color.value}' if success else 'Failed to set ring LED'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/brightness', methods=['POST'])
def set_brightness_api():
    """API endpoint for brightness control"""
    try:
        data = request.get_json()
        brightness = data['brightness']
        
        led_controller.brightness = max(0, min(100, brightness))
        
        return jsonify({
            'success': True,
            'message': f'Brightness set to {led_controller.brightness}%'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/pattern/start', methods=['POST'])
def start_pattern_api():
    """API endpoint to start custom patterns"""
    try:
        data = request.get_json()
        pattern = data['pattern']
        
        led_controller.start_custom_pattern(pattern)
        
        return jsonify({
            'success': True,
            'message': f'Started {pattern} pattern'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/pattern/stop', methods=['POST'])
def stop_pattern_api():
    """API endpoint to stop custom patterns"""
    try:
        led_controller.stop_custom_pattern()
        
        return jsonify({
            'success': True,
            'message': 'Pattern stopped'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/test', methods=['POST'])
def test_sequence_api():
    """API endpoint for test sequence"""
    try:
        def run_test():
            # Test sequence
            colors = [LEDColor.RED, LEDColor.GREEN, LEDColor.BLUE, LEDColor.WHITE]
            for color in colors:
                led_controller.set_power_led(LEDState.ON, color)
                led_controller.set_ring_led(LEDState.ON, color)
                time.sleep(0.5)
            
            # Reset to default
            led_controller.set_power_led(LEDState.ON, LEDColor.BLUE)
            led_controller.set_ring_led(LEDState.OFF, LEDColor.BLUE)
        
        # Run test in background
        thread = threading.Thread(target=run_test)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Test sequence started'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 400

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current LED status"""
    return jsonify({
        'power_led': {
            'state': led_controller.power_led_state.value,
            'color': led_controller.power_led_color.value
        },
        'ring_led': {
            'state': led_controller.ring_led_state.value,
            'color': led_controller.ring_led_color.value
        },
        'brightness': led_controller.brightness,
        'custom_pattern_running': led_controller.custom_pattern_running
    })

if __name__ == '__main__':
    print("🖥️ Starting Intel NUC LED Controller...")
    print("🌐 Web interface: http://localhost:5002")
    print("📱 Mobile access: http://172.16.0.65:5002")
    print("⚡ Ready to control your NUC LEDs!")
    
    app.run(debug=True, host="0.0.0.0", port=5002)
