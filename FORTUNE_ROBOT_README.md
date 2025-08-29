# Fortune-Telling Robot System

An interactive fortune-telling robot that captures photos, analyzes emotions using AI, and prints personalized fortunes. This system integrates a Raspberry Pi with camera, emotion analysis, and an EM34A player for fortune printing.

## 🔮 System Overview

The Fortune Robot creates an immersive experience where:

1. **Guest presses crystal-ball button (T1)** → Initiates the fortune sequence
2. **EM34A player triggers** → Starts printing process via Direct-Script mode
3. **Camera captures photo** → Synchronized with fortune printing moment
4. **AI analyzes emotion** → Uses DeepFace to detect dominant emotion
5. **Fortune is generated** → Personalized based on detected emotion
6. **Data is logged** → For analysis and improvements

## 🧠 Technical Architecture

### Hardware Components
- **Raspberry Pi** (or development computer)
- **Camera** (Pi camera or USB webcam)
- **Crystal-ball button** wired T1 → Button → GD (ground)
- **EM34A Player** for fortune printing
- **Printer** connected to EM34A

### Software Stack
- **Python 3.7+** with virtual environment
- **OpenCV** (`opencv-python==4.12.0.88`) for camera capture
- **DeepFace** (`deepface==0.0.95`) for emotion analysis
- **TensorFlow** backend for AI processing
- **GPIO** interface for button handling (Raspberry Pi)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the fortune robot files
# Make sure all .py files are in the same directory

# Run setup script
python3 setup_fortune_robot.py
```

The setup script will:
- Create Python 3.9 virtual environment
- Install all dependencies from requirements.txt
- Create necessary directories (photos/, analysis/, logs/)
- Generate startup script

### 2. Testing Components

Test camera functionality:
```bash
# macOS/Linux
./venv/bin/python camera_test.py

# Windows
./venv/Scripts/python camera_test.py
```

Test emotion analysis:
```bash
# macOS/Linux
./venv/bin/python deepface_test.py

# Windows  
./venv/Scripts/python deepface_test.py
```

### 3. Running the Full System

```bash
# Using startup script (recommended)
./start_fortune_robot.sh

# Or manually
./venv/bin/python fortune_robot_main.py
```

## 📁 Project Structure

```
fortune-robot/
├── camera_test.py              # Camera capture testing
├── deepface_test.py           # Emotion analysis testing
├── fortune_robot_main.py      # Main robot system coordinator
├── setup_fortune_robot.py     # Setup and installation script
├── requirements.txt           # Python dependencies
├── start_fortune_robot.sh     # System startup script
├── FORTUNE_ROBOT_README.md    # This documentation
├── photos/                    # Captured fortune photos
├── analysis/                  # Emotion analysis logs  
├── logs/                      # System session logs
└── venv/                      # Python virtual environment
```

## 🎛️ System Components

### Camera System (`camera_test.py`)
- Initializes camera with 1280x720 resolution
- Uses `CAP_AVFOUNDATION` backend for macOS compatibility
- Captures photos with timestamp naming
- Includes live camera testing functionality

### Emotion Analysis (`deepface_test.py`)
- Integrates DeepFace library for emotion detection
- Analyzes 7 basic emotions: happy, sad, angry, fear, surprise, disgust, neutral
- Provides confidence scores for emotion detection
- Generates personalized fortunes based on detected emotions
- Saves analysis data in JSON format

### Main Robot System (`fortune_robot_main.py`)
- Coordinates all system components
- Handles T1 button input (GPIO or keyboard simulation)
- Manages EM34A player communication
- Orchestrates the complete fortune sequence
- Logs all session data for analysis

### Hardware Interfaces

#### Button Interface
- **Raspberry Pi**: Uses GPIO pin 18 with pull-up resistor
- **Development**: Keyboard simulation (press Enter)
- Handles T1 button press with debouncing

#### EM34A Player Interface  
- Triggers script 001 in Direct-Script mode
- Simulates serial/USB communication
- Coordinates printing timing with photo capture

## 🔧 Configuration Options

### Camera Settings
```python
# In camera_test.py or fortune_robot_main.py
resolution = (1280, 720)  # Camera resolution
camera_id = 0             # Camera device ID
backend = cv2.CAP_AVFOUNDATION  # macOS backend
```

### GPIO Configuration
```python
# In fortune_robot_main.py
button_pin = 18  # GPIO pin for T1 button
```

### Emotion Analysis
```python
# Available emotions in deepface_test.py
emotions = ['happy', 'sad', 'angry', 'fear', 'surprise', 'disgust', 'neutral']
```

## 📊 Data Logging

### Session Logs (`logs/fortune_sessions.json`)
Each fortune session records:
- Timestamp of interaction
- Detected emotion and confidence
- Generated fortune text
- Photo file path
- System status (button pressed, EM34A triggered, print completed)

### Emotion Analysis Logs (`analysis/emotion_analysis.json`)
Detailed emotion analysis data:
- Per-frame emotion breakdowns
- Confidence scores for all emotions
- Session summaries and statistics

## 🎨 Fortune Generation

Fortunes are generated based on detected emotions:

- **Happy**: "Joy surrounds you! Great opportunities await in your near future."
- **Sad**: "This melancholy shall pass. Brighter days are coming your way."
- **Angry**: "Channel this passion into positive change. Your strength will overcome obstacles."
- **Fear**: "Courage grows from facing what frightens us. You are braver than you know."
- **Surprise**: "Unexpected delights are heading your way. Stay open to new possibilities."
- **Disgust**: "Trust your instincts. They guide you away from what doesn't serve you."
- **Neutral**: "Balance is your superpower. Your calm nature will bring you wisdom."

## 🔍 Development & Debugging

### Running in Development Mode
When not on Raspberry Pi:
- GPIO simulation using keyboard input
- EM34A player simulation
- All other functionality works normally

### Debug Output
The system provides detailed console output for:
- Component initialization status
- Button press detection
- Camera capture results
- Emotion analysis results
- EM34A communication
- Session logging

### Testing Individual Components

Camera only:
```bash
./venv/bin/python -c "from camera_test import CameraCapture; c = CameraCapture(); c.test_camera_feed()"
```

Emotion analysis only:
```bash
./venv/bin/python -c "from deepface_test import EmotionAnalyzer; a = EmotionAnalyzer(); print('DeepFace loaded successfully')"
```

## 🚨 Troubleshooting

### Common Issues

**Camera not detected:**
- Check camera permissions on macOS
- Try different camera_id values (0, 1, 2...)
- Verify camera is not being used by another application

**DeepFace installation issues:**
- Ensure TensorFlow is properly installed
- Try upgrading pip: `./venv/bin/pip install --upgrade pip`
- Install with: `./venv/bin/pip install deepface==0.0.95`

**GPIO errors on non-Pi systems:**
- This is expected - system runs in simulation mode
- For Raspberry Pi: `./venv/bin/pip install RPi.GPIO`

**Permission errors:**
- Make startup script executable: `chmod +x start_fortune_robot.sh`
- Check camera/microphone permissions in system settings

## 🎯 Deployment Notes

### Raspberry Pi Setup
1. Install Raspberry Pi OS
2. Enable camera interface: `sudo raspi-config`
3. Install Python dependencies: `python3 setup_fortune_robot.py`
4. Connect T1 button to GPIO pin 18 and ground
5. Set up EM34A player connection (USB/Serial)

### Production Considerations
- Add error handling for hardware disconnections
- Implement proper EM34A serial communication
- Add network logging/monitoring capabilities
- Consider adding backup camera sources
- Implement system health checks

## 🎪 Usage in Interactive Installations

This system is designed for:
- **Art installations** and interactive exhibits
- **Burning Man** style temporary installations  
- **Maker spaces** and tech demos
- **Educational** AI/robotics demonstrations
- **Entertainment** venues and events

The modular design allows easy customization of:
- Fortune content and generation logic
- Emotion analysis parameters
- Hardware interfaces and connections
- Data logging and analytics
- Visual/audio feedback systems

## 📝 License & Credits

This fortune-telling robot system was developed for interactive art installations and educational purposes. The system integrates several open-source technologies:

- **OpenCV** for computer vision
- **DeepFace** for emotion analysis
- **TensorFlow** for AI backend
- **Raspberry Pi GPIO** for hardware interface

Feel free to modify and adapt for your own creative projects!

---

*"The best fortunes are those we create through understanding ourselves and others. May this robot bring joy, insight, and a touch of magic to all who interact with it."* ✨