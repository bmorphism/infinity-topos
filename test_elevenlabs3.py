#!/usr/bin/env python3

import os
import sys

try:
    from elevenlabs.client import ElevenLabs
    
    # Try using your sk_ key
    api_key = "sk_58fe7f7ee3881845d67fbcc5dd14718e6038d40ccedb6b63"
    
    print(f"Testing ElevenLabs with key: {api_key[:10]}...")
    
    # Create client
    client = ElevenLabs(api_key=api_key)
    
    # Try to get voices (this requires actual API call)
    print("Getting voices...")
    voices = client.voices.get_all()
    
    print(f"Found {len(voices.voices)} voices:")
    for voice in voices.voices[:3]:  # Show first 3
        print(f"  - {voice.name} ({voice.voice_id})")
    
    # Try to generate audio
    print("Generating audio...")
    audio = client.text_to_speech.convert(
        text="Testing voice synthesis with sk key format",
        voice_id=voices.voices[0].voice_id,  # Use first available voice
        model_id="eleven_multilingual_v2"
    )
    
    print(f"Success! Audio generated: {len(audio)} bytes")
    
    # Save to file
    with open("/Users/barton/Desktop/test_audio.mp3", "wb") as f:
        f.write(audio)
    print("Audio saved to Desktop/test_audio.mp3")
    
except Exception as e:
    print(f"ElevenLabs API error: {e}")
    print("Error type:", type(e).__name__)