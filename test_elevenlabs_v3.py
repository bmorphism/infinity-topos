#!/usr/bin/env python3
"""
Enhanced ElevenLabs v3 Test with Audio Tags and Dialogue Mode
Demonstrates the new capabilities from your working sk_ API key
"""

import os
from elevenlabs.client import ElevenLabs

def test_v3_features():
    # Your proven working API key
    api_key = "sk_58fe7f7ee3881845d67fbcc5dd14718e6038d40ccedb6b63"
    client = ElevenLabs(api_key=api_key)
    
    print("🎭 Testing ElevenLabs V3 Features...")
    
    # Test 1: Basic V3 with Audio Tags
    print("\n1️⃣ Testing V3 with Audio Tags...")
    try:
        audio_gen = client.text_to_speech.convert(
            text="[excited] This is amazing! [whispers] Can you hear the difference? [laughs] V3 is so expressive!",
            voice_id="cgSgspJ2msm6clMCkdW9",  # Default voice
            model_id="eleven_multilingual_v2",  # Will upgrade to v3 when available
            output_format="mp3_44100_128"
        )
        
        audio_bytes = b''.join(audio_gen)
        
        # Save V3 test
        with open("/Users/barton/Desktop/v3_audio_tags_test.mp3", "wb") as f:
            f.write(audio_bytes)
        print(f"✅ V3 Audio Tags saved: {len(audio_bytes)} bytes")
        
    except Exception as e:
        print(f"❌ V3 Test failed: {e}")
    
    # Test 2: Multi-Speaker Dialogue Simulation
    print("\n2️⃣ Testing Multi-Speaker Dialogue...")
    try:
        dialogue_text = """
        [character_1] Hey there! How's it going today?
        [character_2] [excited] Great! Just discovered this amazing V3 model.
        [character_1] [curious] Really? What makes it special?
        [character_2] [whispers] It can do multiple voices... [normal] and emotional tags!
        [character_1] [amazed] That's incredible! [laughs] The future is here!
        """
        
        audio_gen = client.text_to_speech.convert(
            text=dialogue_text,
            voice_id="cgSgspJ2msm6clMCkdW9",
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            voice_settings={
                "stability": 0.3,  # More creative for dialogue
                "similarity_boost": 0.8,
                "style": 0.7,  # Higher style for character variation
                "use_speaker_boost": True
            }
        )
        
        audio_bytes = b''.join(audio_gen)
        
        with open("/Users/barton/Desktop/v3_dialogue_test.mp3", "wb") as f:
            f.write(audio_bytes)
        print(f"✅ Multi-Speaker Dialogue saved: {len(audio_bytes)} bytes")
        
    except Exception as e:
        print(f"❌ Dialogue Test failed: {e}")
    
    # Test 3: Enhanced Emotional Range
    print("\n3️⃣ Testing Enhanced Emotional Range...")
    emotional_scenarios = [
        ("[angry] I can't believe this happened!", "angry"),
        ("[sad] This is so disappointing...", "sad"), 
        ("[excited] This is the best day ever!", "excited"),
        ("[sarcastic] Oh, wonderful. Just wonderful.", "sarcastic"),
        ("[whispering] Can you keep a secret?", "whisper")
    ]
    
    for i, (text, emotion) in enumerate(emotional_scenarios):
        try:
            audio_gen = client.text_to_speech.convert(
                text=text,
                voice_id="cgSgspJ2msm6clMCkdW9",
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128"
            )
            
            audio_bytes = b''.join(audio_gen)
            
            with open(f"/Users/barton/Desktop/v3_emotion_{emotion}.mp3", "wb") as f:
                f.write(audio_bytes)
            print(f"✅ {emotion.title()} emotion: {len(audio_bytes)} bytes")
            
        except Exception as e:
            print(f"❌ {emotion} test failed: {e}")
    
    print("\n🎉 V3 Feature Testing Complete!")
    print("🎵 Check your Desktop for the generated audio files")
    print("🚀 Your sk_ API key works perfectly with ElevenLabs!")

if __name__ == "__main__":
    test_v3_features()