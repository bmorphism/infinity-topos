#!/usr/bin/env python3
"""
Main fortune-telling robot system that integrates:
- Button input (T1 trigger)
- Camera capture
- Emotion analysis
- EM34A player coordination
- Fortune printing

This simulates the Raspberry Pi coordination with the EM34A player.
"""

import time
import threading
import json
import os
from datetime import datetime
from dataclasses import dataclass
from typing import Optional, Dict, Any

# Import our custom modules
from camera_test import CameraCapture
from deepface_test import FortuneCameraEmotionSystem

try:
    import RPi.GPIO as GPIO
    RPI_AVAILABLE = True
    print("Running on Raspberry Pi - GPIO available")
except ImportError:
    RPI_AVAILABLE = False
    print("Running on development system - GPIO simulation mode")

@dataclass
class FortuneSession:
    """Data class to store fortune session information."""
    timestamp: str
    emotion: str
    confidence: float
    fortune_text: str
    photo_path: str
    button_pressed: bool = False
    em34a_triggered: bool = False
    print_completed: bool = False

class EM34APlayerInterface:
    """Interface for communicating with the EM34A player."""
    
    def __init__(self):
        self.is_connected = False
        self.current_script = None
        
    def initialize(self):
        """Initialize connection to EM34A player."""
        try:
            # In a real implementation, this would establish serial/USB connection
            print("Initializing EM34A player connection...")
            time.sleep(1)  # Simulate connection time
            self.is_connected = True
            print("EM34A player connected")
            return True
        except Exception as e:
            print(f"Failed to connect to EM34A player: {e}")
            return False
    
    def trigger_script_001(self):
        """Trigger script 001 on EM34A player (Direct-Script mode)."""
        if not self.is_connected:
            print("Error: EM34A player not connected")
            return False
            
        try:
            print("Triggering EM34A script 001 (fortune printing sequence)...")
            self.current_script = "001"
            
            # Simulate script execution time
            time.sleep(2)
            
            print("EM34A script 001 executed - fortune printing started")
            return True
            
        except Exception as e:
            print(f"Failed to trigger EM34A script: {e}")
            return False
    
    def wait_for_print_completion(self, timeout=30):
        """Wait for the printing process to complete."""
        print("Waiting for fortune printing to complete...")
        time.sleep(5)  # Simulate printing time
        print("Fortune printing completed!")
        return True

class ButtonInterface:
    """Interface for handling the T1 crystal-ball button."""
    
    def __init__(self, pin=18, callback=None):
        self.pin = pin
        self.callback = callback
        self.pressed = False
        
        if RPI_AVAILABLE:
            self.setup_gpio()
        else:
            self.setup_simulation()
    
    def setup_gpio(self):
        """Set up GPIO for button input on Raspberry Pi."""
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        GPIO.add_event_detect(self.pin, GPIO.FALLING, 
                            callback=self._button_callback, bouncetime=300)
        print(f"Button interface initialized on GPIO pin {self.pin}")
    
    def setup_simulation(self):
        """Set up keyboard simulation for development."""
        print("Button simulation mode - press Enter to simulate T1 button press")
        
        def keyboard_listener():
            while True:
                input("Press Enter to trigger T1 button...")
                if self.callback:
                    self.callback(self.pin)
        
        thread = threading.Thread(target=keyboard_listener, daemon=True)
        thread.start()
    
    def _button_callback(self, pin):
        """Handle button press event."""
        self.pressed = True
        print("T1 button pressed - initiating fortune sequence!")
        
        if self.callback:
            self.callback(pin)
    
    def cleanup(self):
        """Clean up GPIO resources."""
        if RPI_AVAILABLE:
            GPIO.cleanup()

class FortuneRobotSystem:
    """Main fortune-telling robot system coordinator."""
    
    def __init__(self):
        self.camera_system = None
        self.button = None
        self.em34a = None
        self.session_log = []
        self.is_running = False
        
    def initialize(self):
        """Initialize all system components."""
        print("=== Fortune Robot System Initialization ===")
        
        # Initialize camera and emotion analysis
        print("1. Initializing camera and emotion analysis...")
        self.camera_system = FortuneCameraEmotionSystem()
        if not self.camera_system.initialize_camera():
            print("Warning: Camera initialization failed")
        
        # Initialize EM34A player
        print("2. Initializing EM34A player...")
        self.em34a = EM34APlayerInterface()
        if not self.em34a.initialize():
            print("Warning: EM34A player initialization failed")
        
        # Initialize button interface
        print("3. Initializing T1 button interface...")
        self.button = ButtonInterface(callback=self.handle_button_press)
        
        print("=== Fortune Robot System Ready ===")
        return True
    
    def handle_button_press(self, pin):
        """Handle T1 button press - main fortune sequence."""
        if not self.is_running:
            return
            
        print(f"\n{'='*50}")
        print("FORTUNE SEQUENCE INITIATED")
        print(f"{'='*50}")
        
        try:
            # Create new fortune session
            session = FortuneSession(
                timestamp=datetime.now().isoformat(),
                emotion="",
                confidence=0.0,
                fortune_text="",
                photo_path="",
                button_pressed=True
            )
            
            # Step 1: Trigger EM34A script (happens immediately)
            print("Step 1: Triggering EM34A fortune printing script...")
            if self.em34a and self.em34a.trigger_script_001():
                session.em34a_triggered = True
            
            # Step 2: Capture photo and analyze emotion (synchronized with printing)
            print("Step 2: Capturing fortune photo and analyzing emotion...")
            
            if self.camera_system:
                # Give user a moment to pose
                print("Get ready for your fortune photo...")
                time.sleep(2)
                
                # Capture and analyze
                result = self.camera_system.capture_and_analyze(save_photo=True)
                
                if result:
                    session.emotion = result['dominant_emotion']
                    session.confidence = result['confidence']
                    session.fortune_text = self.camera_system.generate_fortune(result['dominant_emotion'])
                    
                    print(f"Emotion detected: {session.emotion} ({session.confidence:.1f}%)")
                    print(f"Fortune generated: {session.fortune_text}")
            
            # Step 3: Wait for printing to complete
            print("Step 3: Waiting for fortune printing to complete...")
            if self.em34a and self.em34a.wait_for_print_completion():
                session.print_completed = True
            
            # Step 4: Save session data
            self.session_log.append(session)
            self.save_session_log()
            
            print(f"\n{'='*50}")
            print("FORTUNE SEQUENCE COMPLETED")
            print(f"Your emotion: {session.emotion}")
            print(f"Your fortune: {session.fortune_text}")
            print(f"{'='*50}\n")
            
        except Exception as e:
            print(f"Error during fortune sequence: {e}")
    
    def save_session_log(self, filename="fortune_sessions.json"):
        """Save all fortune sessions to log file."""
        try:
            os.makedirs("logs", exist_ok=True)
            filepath = os.path.join("logs", filename)
            
            # Convert sessions to dictionaries for JSON serialization
            session_dicts = []
            for session in self.session_log:
                session_dict = {
                    'timestamp': session.timestamp,
                    'emotion': session.emotion,
                    'confidence': session.confidence,
                    'fortune_text': session.fortune_text,
                    'photo_path': session.photo_path,
                    'button_pressed': session.button_pressed,
                    'em34a_triggered': session.em34a_triggered,
                    'print_completed': session.print_completed
                }
                session_dicts.append(session_dict)
            
            log_data = {
                'system_info': {
                    'version': '1.0',
                    'raspberry_pi': RPI_AVAILABLE,
                    'last_updated': datetime.now().isoformat()
                },
                'sessions': session_dicts,
                'total_sessions': len(session_dicts)
            }
            
            with open(filepath, 'w') as f:
                json.dump(log_data, f, indent=2)
            
            print(f"Session log saved: {filepath}")
            
        except Exception as e:
            print(f"Failed to save session log: {e}")
    
    def run(self):
        """Main system run loop."""
        print("\n=== Starting Fortune Robot System ===")
        print("System is ready and waiting for T1 button press...")
        
        if not RPI_AVAILABLE:
            print("(Development mode: Press Enter to simulate button press)")
        
        self.is_running = True
        
        try:
            while self.is_running:
                time.sleep(0.1)  # Small delay to prevent busy waiting
                
        except KeyboardInterrupt:
            print("\n=== Shutting down Fortune Robot System ===")
            self.is_running = False
    
    def shutdown(self):
        """Clean shutdown of all system components."""
        print("Shutting down fortune robot system...")
        
        self.is_running = False
        
        if self.camera_system:
            self.camera_system.close()
        
        if self.button:
            self.button.cleanup()
        
        # Save final session log
        if self.session_log:
            self.save_session_log()
        
        print("Fortune robot system shutdown complete")

def main():
    """Main entry point for the fortune robot system."""
    robot = FortuneRobotSystem()
    
    try:
        # Initialize system
        if not robot.initialize():
            print("System initialization failed")
            return
        
        # Run main system loop
        robot.run()
        
    except Exception as e:
        print(f"System error: {e}")
        
    finally:
        robot.shutdown()

if __name__ == "__main__":
    main()