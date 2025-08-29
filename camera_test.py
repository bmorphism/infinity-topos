#!/usr/bin/env python3
"""
Camera test script for the fortune-telling robot system.
Captures photos using OpenCV with optimized settings for macOS.
"""

import cv2
import time
import os
from datetime import datetime

class CameraCapture:
    def __init__(self, camera_id=0, resolution=(1280, 720)):
        """Initialize camera with specified resolution."""
        self.camera_id = camera_id
        self.resolution = resolution
        self.cap = None
        
    def initialize_camera(self):
        """Initialize camera with macOS-specific backend."""
        try:
            # Use AVFoundation backend for macOS
            self.cap = cv2.VideoCapture(self.camera_id, cv2.CAP_AVFOUNDATION)
            
            if not self.cap.isOpened():
                print(f"Error: Cannot open camera {self.camera_id}")
                return False
                
            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            
            # Verify resolution was set
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"Camera initialized: {actual_width}x{actual_height}")
            
            return True
            
        except Exception as e:
            print(f"Camera initialization failed: {e}")
            return False
    
    def capture_photo(self, filename=None):
        """Capture a single photo."""
        if not self.cap or not self.cap.isOpened():
            print("Error: Camera not initialized")
            return None
            
        ret, frame = self.cap.read()
        
        if not ret:
            print("Error: Failed to capture frame")
            return None
            
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fortune_photo_{timestamp}.jpg"
            
        # Ensure photos directory exists
        os.makedirs("photos", exist_ok=True)
        filepath = os.path.join("photos", filename)
        
        # Save the photo
        success = cv2.imwrite(filepath, frame)
        
        if success:
            print(f"Photo saved: {filepath}")
            return filepath, frame
        else:
            print("Error: Failed to save photo")
            return None
    
    def test_camera_feed(self, duration=10):
        """Test camera feed for specified duration."""
        if not self.initialize_camera():
            return False
            
        print(f"Testing camera feed for {duration} seconds...")
        print("Press 'q' to quit early, 'c' to capture photo")
        
        start_time = time.time()
        
        while time.time() - start_time < duration:
            ret, frame = self.cap.read()
            
            if not ret:
                print("Error: Failed to read frame")
                break
                
            # Display frame
            cv2.imshow('Fortune Robot Camera Test', frame)
            
            # Check for key press
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("User requested quit")
                break
            elif key == ord('c'):
                result = self.capture_photo()
                if result:
                    print("Photo captured!")
        
        cv2.destroyAllWindows()
        return True
    
    def close(self):
        """Clean up camera resources."""
        if self.cap:
            self.cap.release()
            cv2.destroyAllWindows()
            print("Camera released")

def main():
    """Main test function."""
    print("=== Fortune Robot Camera Test ===")
    
    camera = CameraCapture()
    
    try:
        # Initialize camera
        if not camera.initialize_camera():
            return
            
        # Test camera feed
        print("\nStarting camera test...")
        camera.test_camera_feed(duration=10)
        
        # Capture a test photo
        print("\nCapturing test photo...")
        result = camera.capture_photo("test_fortune_photo.jpg")
        
        if result:
            filepath, frame = result
            print(f"Test photo captured successfully: {filepath}")
            print(f"Image dimensions: {frame.shape}")
        
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
        
    finally:
        camera.close()
        
    print("Camera test completed")

if __name__ == "__main__":
    main()