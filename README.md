# 🖥️ Intel NUC LED Controller

A beautiful web-based application to control the skeleton LEDs on your Intel NUC. Control power and ring LEDs with custom colors, patterns, and effects!

## ✨ Features

🎨 **Full LED Control** - Power and Ring LED management  
🌈 **8 Colors** - Blue, Amber, Green, Red, White, Cyan, Pink, Yellow  
⚡ **7 States** - Off, On, Blink (Fast/Medium/Slow), Fade, Breathe  
🎭 **Custom Patterns** - Police, Rainbow, Pulse, Disco, Breathing  
🔆 **Brightness Control** - 0-100% brightness adjustment  
📱 **Mobile Optimized** - Works perfectly on phones and tablets  
🚀 **Real-time Control** - Instant LED response  

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install flask
```

### 2. Run the Controller
```bash
cd intel-nuc-led-controller
python nuc_led_controller.py
```

### 3. Access the Web Interface
- **Desktop**: http://localhost:5002
- **Mobile**: http://172.16.0.65:5002

## 🖥️ Compatible Intel NUC Models

This controller supports Intel NUCs with skeleton LEDs:
- **NUC6i7KYK** (Skull Canyon)
- **NUC7i7DNKE** (Dawson Canyon)
- **NUC8i7HVK** (Hades Canyon)
- **NUC9i9QNX** (Ghost Canyon)
- **NUC10i7FNH** (Frost Canyon)
- **NUC11PAHi7** (Panther Canyon)
- **NUC12WSHi7** (Wall Street Canyon)

## 🔧 LED Control Methods

The app uses multiple control methods for maximum compatibility:

### Linux:
- **sysfs interface** - `/sys/class/leds/nuc::{type}::{color}/`
- **intel_nuc_led driver** - `/proc/acpi/intel_nuc_led/`
- **Direct hardware access**

### Windows:
- **WMI interface** - Intel NUC WMI provider
- **Registry manipulation** - ACPI DSDT entries
- **PowerShell commands**

## 🎨 Available Controls

### **Power LED:**
- 🔴 Red power indicator
- 🔵 Blue status light
- 🟢 Green activity light
- ⚪ White system light

### **Ring LED:**
- ⭕ Full ring illumination
- 🌈 Multi-color effects
- 💫 Breathing patterns
- ⚡ Blinking modes

### **Custom Patterns:**
- 🚨 **Police** - Red/Blue alternating
- 🌈 **Rainbow** - Color cycling
- 💓 **Pulse** - Heartbeat effect
- 🕺 **Disco** - Random flashing
- 😴 **Breathing** - Smooth fade in/out

## 📱 Mobile Interface

The web interface is fully responsive:
- Touch-friendly controls
- Swipe gestures
- Full-screen mode
- Landscape/portrait support

## ⚙️ Configuration

### Custom Patterns
You can add your own patterns by modifying the `_run_custom_pattern` method:

```python
def _my_custom_pattern(self):
    while self.custom_pattern_running:
        # Your custom LED logic here
        self.set_power_led(LEDState.ON, LEDColor.BLUE)
        time.sleep(1)
        self.set_power_led(LEDState.OFF)
        time.sleep(1)
```

### LED Mapping
Different NUC models may have different LED configurations. Update the LED paths in the controller methods if needed.

## 🔍 Troubleshooting

### Linux Issues:
```bash
# Check if NUC LED driver is loaded
lsmod | grep nuc

# Check LED sysfs entries
ls /sys/class/leds/

# Set permissions (if needed)
sudo chmod 666 /sys/class/leds/nuc:*/brightness
```

### Windows Issues:
```powershell
# Check WMI namespace
Get-WmiObject -Namespace "root\Intel_NUC" -List

# Run as Administrator
# Enable LED control in BIOS if needed
```

### General:
1. **Check BIOS settings** - LED control must be enabled
2. **Update drivers** - Install latest Intel NUC utilities
3. **Check permissions** - Run as Administrator/root if needed
4. **Verify model** - Ensure your NUC has controllable LEDs

## 🛠️ Technical Details

### API Endpoints:
- `POST /api/power-led` - Control power LED
- `POST /api/ring-led` - Control ring LED  
- `POST /api/brightness` - Set brightness
- `POST /api/pattern/start` - Start custom pattern
- `POST /api/pattern/stop` - Stop pattern
- `GET /api/status` - Get current status

### LED States:
- `off` - LED turned off
- `on` - Solid color
- `blink_fast` - Fast blinking (0.2s)
- `blink_medium` - Medium blinking (0.5s) 
- `blink_slow` - Slow blinking (1s)
- `fade` - Fading effect
- `breathe` - Breathing effect

## 🎯 Use Cases

🖥️ **System Status** - Visual feedback for system states  
🎮 **Gaming** - Immersive lighting effects  
🏠 **Smart Home** - Integration with home automation  
📊 **Monitoring** - CPU/GPU temperature indication  
🎪 **Entertainment** - Party mode lighting  
⚠️ **Alerts** - Visual notifications  

## 🔒 Security

- Web interface runs on localhost by default
- No external dependencies for core functionality
- Direct hardware access (no network required)
- Optional authentication can be added

---

**Your Intel NUC LEDs are now under your complete control!** 🚀

Enjoy your customizable LED experience! ✨
