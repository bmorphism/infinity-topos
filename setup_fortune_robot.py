#!/usr/bin/env python3
"""
Setup script for the Fortune-telling Robot system.
Handles Python environment setup and dependency installation.
"""

import subprocess
import sys
import os
import venv
from pathlib import Path

def run_command(command, description=""):
    """Run a shell command and handle errors."""
    print(f"Running: {description or command}")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        if e.stderr:
            print(f"Error details: {e.stderr}")
        return False

def create_virtual_environment():
    """Create Python 3.9 virtual environment."""
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("Virtual environment already exists")
        return True
    
    try:
        print("Creating Python virtual environment...")
        venv.create(venv_path, with_pip=True)
        print("Virtual environment created successfully")
        return True
    except Exception as e:
        print(f"Failed to create virtual environment: {e}")
        return False

def install_dependencies():
    """Install required dependencies."""
    print("Installing fortune robot dependencies...")
    
    # Determine pip path based on OS
    if sys.platform == "win32":
        pip_path = "venv/Scripts/pip"
        python_path = "venv/Scripts/python"
    else:
        pip_path = "venv/bin/pip"
        python_path = "venv/bin/python"
    
    # Upgrade pip first
    if not run_command(f"{pip_path} install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install from requirements.txt
    if not run_command(f"{pip_path} install -r requirements.txt", "Installing dependencies"):
        return False
    
    print("All dependencies installed successfully!")
    return True

def create_directories():
    """Create necessary directories."""
    dirs = ["photos", "analysis", "logs"]
    
    for dir_name in dirs:
        path = Path(dir_name)
        if not path.exists():
            path.mkdir(parents=True)
            print(f"Created directory: {dir_name}")
        else:
            print(f"Directory already exists: {dir_name}")

def test_camera():
    """Test camera functionality."""
    print("\nTesting camera functionality...")
    
    # Determine python path
    if sys.platform == "win32":
        python_path = "venv/Scripts/python"
    else:
        python_path = "venv/bin/python"
    
    print("Running camera test (will open camera window)...")
    print("Press 'q' to quit the test, 'c' to capture a test photo")
    
    return run_command(f"{python_path} camera_test.py", "Camera test")

def create_startup_script():
    """Create startup script for the fortune robot."""
    script_content = '''#!/bin/bash
# Fortune Robot Startup Script

echo "=== Fortune Robot Startup ==="
echo "Activating Python environment..."

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # macOS/Linux
    source venv/bin/activate
fi

echo "Starting Fortune Robot System..."
python fortune_robot_main.py

echo "Fortune Robot System stopped."
'''
    
    with open("start_fortune_robot.sh", "w") as f:
        f.write(script_content)
    
    # Make executable on Unix-like systems
    if sys.platform != "win32":
        os.chmod("start_fortune_robot.sh", 0o755)
    
    print("Created startup script: start_fortune_robot.sh")

def print_usage_instructions():
    """Print usage instructions for the fortune robot system."""
    instructions = '''
=== Fortune Robot Setup Complete! ===

The fortune-telling robot system has been set up successfully.

QUICK START:
1. Test the camera:
   ./venv/bin/python camera_test.py    (macOS/Linux)
   .\\venv\\Scripts\\python camera_test.py    (Windows)

2. Test emotion analysis:
   ./venv/bin/python deepface_test.py    (macOS/Linux)
   .\\venv\\Scripts\\python deepface_test.py    (Windows)

3. Run the full robot system:
   ./start_fortune_robot.sh    (macOS/Linux)
   bash start_fortune_robot.sh    (Windows)
   
   OR manually:
   ./venv/bin/python fortune_robot_main.py    (macOS/Linux)
   .\\venv\\Scripts\\python fortune_robot_main.py    (Windows)

FILES CREATED:
- requirements.txt: Python dependencies
- camera_test.py: Camera capture testing
- deepface_test.py: Emotion analysis testing  
- fortune_robot_main.py: Main robot system
- setup_fortune_robot.py: This setup script
- start_fortune_robot.sh: Startup script

DIRECTORIES CREATED:
- photos/: Captured fortune photos
- analysis/: Emotion analysis logs
- logs/: System session logs
- venv/: Python virtual environment

HARDWARE REQUIREMENTS:
- Camera (webcam or Pi camera)
- Button connected to GPIO pin 18 (Raspberry Pi)
- EM34A player connection (simulated in dev mode)

DEVELOPMENT MODE:
When running on non-Raspberry Pi systems, the robot will run in
simulation mode where you can press Enter to simulate button presses.

For Raspberry Pi deployment, install the RPi.GPIO library:
./venv/bin/pip install RPi.GPIO

SYSTEM OPERATION:
1. User presses T1 crystal-ball button
2. EM34A player triggers fortune printing script
3. Camera captures photo of user at exact moment
4. DeepFace analyzes user's emotion
5. System generates personalized fortune
6. Session data is logged for analysis

Happy fortune telling!
'''
    print(instructions)

def main():
    """Main setup function."""
    print("=== Fortune Robot System Setup ===")
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required")
        return False
    
    print(f"Using Python {sys.version}")
    
    # Create virtual environment
    if not create_virtual_environment():
        print("Setup failed: Could not create virtual environment")
        return False
    
    # Install dependencies
    if not install_dependencies():
        print("Setup failed: Could not install dependencies")
        return False
    
    # Create directories
    create_directories()
    
    # Create startup script
    create_startup_script()
    
    # Test camera (optional)
    print("\nWould you like to test the camera now? (y/N): ", end="")
    test_camera_response = input().strip().lower()
    
    if test_camera_response in ['y', 'yes']:
        test_camera()
    
    # Print usage instructions
    print_usage_instructions()
    
    print("=== Setup Complete! ===")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)