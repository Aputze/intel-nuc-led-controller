# 💀 Skeleton LED Controller

A **realistic skeleton-themed** web interface for controlling Intel NUC LED lights! Transform your Intel NUC into a spooky, interactive skeleton with realistic bone structure, smooth animations, and incredible visual effects.

## 🦴 Features

### Realistic Skeleton Animation
- 💀 **Anatomically Correct Skeleton** - Detailed skull, spine, ribs, arms, and legs
- 🎨 **Interactive LED Points** - Click individual bones to control specific LEDs
- 🦴 **Bone-Specific Control** - Target skull, spine, ribs, arms, or legs separately
- ⚡ **16 LED Points** - Strategic placement on major bone joints

### Advanced Animation Modes
- 😴 **Breathing** - Gentle pulsing like a living skeleton
- 🌊 **Wave** - Flowing animation across the bone structure
- 🌈 **Rainbow Cycle** - Smooth color transitions through the spectrum
- ⚡ **Lightning** - Random dramatic flashes
- ❤️ **Heartbeat** - Rhythmic pulsing animation
- 🎭 **Static** - Solid color control

### Smart Controls
- 🎨 **Full Color Control** - RGB color picker with real-time preview
- 💡 **Brightness Control** - Smooth brightness adjustment (0-100%)
- ⚡ **Animation Speed** - Control the tempo of all animations
- 📱 **Mobile Optimized** - Touch-friendly interface for phones and tablets
- 🌐 **Web Interface** - Access from any device on your network

### Preset Modes
- 👻 **Spooky** - Red lightning effects for Halloween vibes
- 🎉 **Rave** - Rainbow cycling at high speed
- 😌 **Calm** - Gentle blue breathing animation
- ⚡ **Energy** - Cyan heartbeat for an energetic feel

## 🚀 Quick Start

### 1. Easy Launch (Recommended)
```batch
# Double-click the batch file
start_skeleton_leds.bat
```

### 2. Manual Launch
```bash
cd intel-nuc-led-controller
python skeleton_led_controller.py
```

### 3. Access the Skeleton Interface
- **Desktop**: http://localhost:5002
- **Mobile**: http://your-network-ip:5002

## 🎮 How to Use

### Basic Controls
1. **Choose Color** - Use the color picker to select LED color
2. **Set Brightness** - Adjust the brightness slider (0-100%)
3. **Select Animation** - Pick from 6 different animation modes
4. **Control Speed** - Fine-tune animation timing
5. **Target Bones** - Select which bones to animate

### Interactive Skeleton
- **Click LED Points** - Individual bone control
- **Hover Effects** - Visual feedback on bone selection
- **Mobile Touch** - Full touch support for phones/tablets

### Preset Modes
- Click preset buttons for instant themed configurations
- Each preset optimizes color, animation, and speed together

## 🦴 Skeleton Anatomy

The realistic skeleton includes:

### Upper Body
- **Skull** - Eye sockets, jaw, cranium detail
- **Spine** - 4 vertebrae sections with realistic curves
- **Ribs** - 6 rib pairs with anatomical positioning
- **Arms** - Shoulder, elbow, wrist joints

### Lower Body
- **Pelvis** - Hip bone structure
- **Legs** - Hip, knee, ankle joints
- **Feet** - Terminal points for full body coverage

Each bone section has strategically placed LED points that correspond to actual Intel NUC LED hardware.

## 🖥️ Compatible Intel NUC Models

This skeleton controller works with Intel NUCs that have controllable LEDs:
- **NUC6i7KYK** (Skull Canyon) - Perfect for skeleton theme!
- **NUC7i7DNKE** (Dawson Canyon)
- **NUC8i7HVK** (Hades Canyon)
- **NUC9i9QNX** (Ghost Canyon) - Another perfect match!
- **NUC10i7FNH** (Frost Canyon)
- **NUC11PAHi7** (Panther Canyon)
- **NUC12WSHi7** (Wall Street Canyon)

## 🎨 Animation Details

### Breathing Animation
- Mimics natural breathing rhythm
- Smooth fade in/out on all bone LEDs
- Adjustable speed for different moods

### Wave Animation
- Sequential activation across bone structure
- Flows from skull to feet
- Creates mesmerizing skeleton "walking" effect

### Rainbow Cycle
- Smooth color transitions through full spectrum
- Each bone point cycles through different hues
- Perfect for party/rave environments

### Lightning Animation
- Random dramatic flashes on individual bones
- Simulates electrical skeleton activity
- Great for spooky/Halloween themes

### Heartbeat Animation
- Rhythmic pulsing centered on chest area
- Mimics actual heartbeat rhythm
- Scaling effect on entire skeleton

## 📱 Mobile Experience

The skeleton interface is fully optimized for mobile:
- **Responsive Design** - Adapts to any screen size
- **Touch Controls** - Finger-friendly LED point selection
- **Haptic Feedback** - Vibration on supported devices
- **Portrait/Landscape** - Works in both orientations
- **PWA Support** - Add to home screen capability

## 🔧 Technical Implementation

### Frontend
- Pure HTML5/CSS3/JavaScript
- SVG-based skeleton graphics
- CSS animations and transitions
- Responsive design principles

### Backend
- Flask web framework
- RESTful API endpoints
- Real-time LED control
- Multi-platform hardware support

### Hardware Control
- **Linux**: sysfs interface (`/sys/class/leds/`)
- **Windows**: WMI interface and registry
- Direct Intel NUC LED driver communication

## 🎯 Use Cases

🎃 **Halloween Decorations** - Spooky skeleton lighting  
🎮 **Gaming Setup** - Immersive skeleton companion  
🏠 **Smart Home** - Unique ambient lighting  
🎪 **Entertainment** - Party skeleton effects  
📊 **System Monitoring** - Visual status via skeleton  
🖥️ **Desk Setup** - Cool conversation starter  

## 🔧 API Endpoints

### Main Control
- `POST /api/skeleton-control` - Full skeleton control
- `GET /api/status` - Get current status
- `POST /api/preset/<name>` - Apply preset configurations

### Control Parameters
```json
{
  "animation": "breathing|wave|rainbow|lightning|heartbeat|static",
  "color": "#hexcolor",
  "brightness": 0-100,
  "speed": 1-10,
  "target_bones": ["skull", "spine", "ribs", "arms", "legs", "all"]
}
```

## 🔍 Troubleshooting

### Common Issues
1. **LEDs not responding** - Check Intel NUC LED drivers
2. **Animation lag** - Reduce speed or brightness
3. **Mobile display issues** - Use latest browser
4. **Connection problems** - Verify IP address and port

### LED Driver Setup
```bash
# Linux
sudo modprobe intel_nuc_led
ls /sys/class/leds/

# Windows
# Enable LED control in BIOS
# Install Intel NUC utilities
```

## 🌟 Advanced Features

### Custom Animations
Modify `skeleton_led_controller.py` to add your own animations:
```python
def custom_skeleton_animation():
    # Your custom animation logic here
    pass
```

### Bone Mapping
Each skeleton bone corresponds to specific LED hardware:
- Skull → Power LED
- Spine → Ring LED segments
- Limbs → Additional LED zones (if available)

## 🎊 Future Enhancements

- 🎵 **Music Sync** - Beat-responsive animations
- 🌡️ **Temperature** - Color changes based on system heat
- 🔊 **Sound Effects** - Skeleton sound integration
- 🎨 **Custom Bones** - User-defined skeleton parts
- 📸 **Screenshots** - Capture skeleton configurations
- ⏰ **Scheduling** - Time-based animation changes

---

**Transform your Intel NUC into a living, breathing skeleton!** 💀⚡

Enjoy your spooky LED experience! 🦴✨
