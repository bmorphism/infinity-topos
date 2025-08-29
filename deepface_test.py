#!/usr/bin/env python3
"""
DeepFace emotion analysis test script for the fortune-telling robot.
Analyzes emotions from camera feed and captured photos.
"""

import cv2
import numpy as np
from deepface import DeepFace
import time
import os
from datetime import datetime
import json

class EmotionAnalyzer:
    def __init__(self):
        """Initialize emotion analyzer with DeepFace."""
        self.emotions = []
        self.dominant_emotions = []
        
    def analyze_image(self, image_path=None, image_array=None):
        """
        Analyze emotions in an image using DeepFace.
        
        Args:
            image_path: Path to image file
            image_array: NumPy array of image data
            
        Returns:
            dict: Emotion analysis results
        """
        try:
            if image_path:
                # Analyze from file path
                result = DeepFace.analyze(
                    img_path=image_path,
                    actions=['emotion'],
                    enforce_detection=False,
                    silent=True
                )
            elif image_array is not None:
                # Analyze from image array
                result = DeepFace.analyze(
                    img_path=image_array,
                    actions=['emotion'],
                    enforce_detection=False,
                    silent=True
                )
            else:
                raise ValueError("Either image_path or image_array must be provided")
            
            # Extract emotion data (handle both single face and multiple faces)
            if isinstance(result, list):
                emotion_data = result[0]['emotion']
                dominant_emotion = result[0]['dominant_emotion']
            else:
                emotion_data = result['emotion']
                dominant_emotion = result['dominant_emotion']
            
            # Store results
            analysis = {
                'timestamp': datetime.now().isoformat(),
                'emotions': emotion_data,
                'dominant_emotion': dominant_emotion,
                'confidence': emotion_data[dominant_emotion]
            }
            
            self.emotions.append(analysis)
            self.dominant_emotions.append(dominant_emotion)
            
            return analysis
            
        except Exception as e:
            print(f"Emotion analysis failed: {e}")
            return None
    
    def analyze_video_frame(self, frame):
        """Analyze emotion in a single video frame."""
        return self.analyze_image(image_array=frame)
    
    def get_emotion_summary(self):
        """Get summary of analyzed emotions."""
        if not self.dominant_emotions:
            return None
            
        # Count occurrences of each emotion
        emotion_counts = {}
        for emotion in self.dominant_emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # Find most common emotion
        most_common_emotion = max(emotion_counts, key=emotion_counts.get)
        
        return {
            'total_analyses': len(self.dominant_emotions),
            'emotion_counts': emotion_counts,
            'most_common_emotion': most_common_emotion,
            'confidence': emotion_counts[most_common_emotion] / len(self.dominant_emotions)
        }
    
    def save_analysis_log(self, filename="emotion_analysis.json"):
        """Save emotion analysis results to JSON file."""
        try:
            os.makedirs("analysis", exist_ok=True)
            filepath = os.path.join("analysis", filename)
            
            data = {
                'session_timestamp': datetime.now().isoformat(),
                'analyses': self.emotions,
                'summary': self.get_emotion_summary()
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
                
            print(f"Analysis log saved: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Failed to save analysis log: {e}")
            return None

class FortuneCameraEmotionSystem:
    def __init__(self, camera_id=0):
        """Initialize combined camera and emotion analysis system."""
        self.camera_id = camera_id
        self.cap = None
        self.analyzer = EmotionAnalyzer()
        
    def initialize_camera(self):
        """Initialize camera with macOS-specific settings."""
        try:
            self.cap = cv2.VideoCapture(self.camera_id, cv2.CAP_AVFOUNDATION)
            
            if not self.cap.isOpened():
                print(f"Error: Cannot open camera {self.camera_id}")
                return False
                
            # Set resolution to 1280x720 as specified
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            
            print("Camera initialized for emotion analysis")
            return True
            
        except Exception as e:
            print(f"Camera initialization failed: {e}")
            return False
    
    def capture_and_analyze(self, save_photo=True):
        """Capture photo and analyze emotions."""
        if not self.cap or not self.cap.isOpened():
            print("Error: Camera not initialized")
            return None
            
        ret, frame = self.cap.read()
        
        if not ret:
            print("Error: Failed to capture frame")
            return None
        
        print("Analyzing emotions in captured frame...")
        
        # Analyze emotions
        emotion_result = self.analyzer.analyze_video_frame(frame)
        
        if emotion_result:
            print(f"Dominant emotion: {emotion_result['dominant_emotion']}")
            print(f"Confidence: {emotion_result['confidence']:.2f}%")
            print("All emotions:", emotion_result['emotions'])
            
            # Save photo if requested
            if save_photo:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"fortune_emotion_{emotion_result['dominant_emotion']}_{timestamp}.jpg"
                os.makedirs("photos", exist_ok=True)
                filepath = os.path.join("photos", filename)
                cv2.imwrite(filepath, frame)
                print(f"Emotion photo saved: {filepath}")
        
        return emotion_result
    
    def live_emotion_analysis(self, duration=30):
        """Run live emotion analysis for specified duration."""
        if not self.initialize_camera():
            return False
        
        print(f"Starting live emotion analysis for {duration} seconds...")
        print("Press 'q' to quit, 'c' to capture and analyze, 's' to save log")
        
        start_time = time.time()
        
        while time.time() - start_time < duration:
            ret, frame = self.cap.read()
            
            if not ret:
                print("Error: Failed to read frame")
                break
            
            # Display frame
            cv2.imshow('Fortune Robot - Live Emotion Analysis', frame)
            
            # Check for key press
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("User requested quit")
                break
            elif key == ord('c'):
                result = self.capture_and_analyze()
                if result:
                    # Overlay emotion on display
                    emotion_text = f"Emotion: {result['dominant_emotion']} ({result['confidence']:.1f}%)"
                    cv2.putText(frame, emotion_text, (10, 30), 
                              cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    cv2.imshow('Fortune Robot - Live Emotion Analysis', frame)
                    cv2.waitKey(2000)  # Show result for 2 seconds
            elif key == ord('s'):
                self.analyzer.save_analysis_log()
        
        cv2.destroyAllWindows()
        return True
    
    def fortune_capture_sequence(self):
        """Execute the fortune-telling capture sequence."""
        print("=== Fortune Telling Emotion Capture ===")
        
        if not self.initialize_camera():
            return None
        
        print("Get ready for your fortune photo...")
        time.sleep(3)
        
        print("Capturing fortune photo in 3...")
        time.sleep(1)
        print("2...")
        time.sleep(1)
        print("1...")
        time.sleep(1)
        print("*CAPTURE*")
        
        # Capture and analyze the fortune moment
        result = self.capture_and_analyze(save_photo=True)
        
        if result:
            print("\n=== FORTUNE READING ===")
            print(f"Your dominant emotion: {result['dominant_emotion'].upper()}")
            print(f"Emotional confidence: {result['confidence']:.1f}%")
            
            # Generate fortune based on emotion
            fortune = self.generate_fortune(result['dominant_emotion'])
            print(f"Your fortune: {fortune}")
            
            return {
                'emotion': result['dominant_emotion'],
                'confidence': result['confidence'],
                'fortune': fortune,
                'timestamp': result['timestamp']
            }
        
        return None
    
    def generate_fortune(self, emotion):
        """Generate fortune based on detected emotion."""
        fortunes = {
            'happy': "Joy surrounds you! Great opportunities await in your near future.",
            'sad': "This melancholy shall pass. Brighter days are coming your way.",
            'angry': "Channel this passion into positive change. Your strength will overcome obstacles.",
            'fear': "Courage grows from facing what frightens us. You are braver than you know.",
            'surprise': "Unexpected delights are heading your way. Stay open to new possibilities.",
            'disgust': "Trust your instincts. They guide you away from what doesn't serve you.",
            'neutral': "Balance is your superpower. Your calm nature will bring you wisdom."
        }
        
        return fortunes.get(emotion, "The universe has mysterious plans for you. Trust the journey.")
    
    def close(self):
        """Clean up resources."""
        if self.cap:
            self.cap.release()
            cv2.destroyAllWindows()
            print("Camera released")

def main():
    """Main test function for emotion analysis."""
    print("=== Fortune Robot DeepFace Emotion Analysis Test ===")
    
    system = FortuneCameraEmotionSystem()
    
    try:
        # Run fortune capture sequence
        print("\n1. Testing fortune capture sequence...")
        result = system.fortune_capture_sequence()
        
        if result:
            print(f"\nFortune session completed!")
            print(f"Detected emotion: {result['emotion']}")
            print(f"Fortune: {result['fortune']}")
        
        # Optional: Run live analysis
        print("\n2. Starting live emotion analysis (optional)...")
        print("Press Enter to continue or 'n' to skip...")
        user_input = input().strip().lower()
        
        if user_input != 'n':
            system.live_emotion_analysis(duration=20)
        
        # Save analysis log
        system.analyzer.save_analysis_log()
        
        # Print summary
        summary = system.analyzer.get_emotion_summary()
        if summary:
            print("\n=== Session Summary ===")
            print(f"Total analyses: {summary['total_analyses']}")
            print(f"Most common emotion: {summary['most_common_emotion']}")
            print("Emotion breakdown:", summary['emotion_counts'])
        
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
        
    except Exception as e:
        print(f"Error during emotion analysis: {e}")
        
    finally:
        system.close()
        
    print("Emotion analysis test completed")

if __name__ == "__main__":
    main()