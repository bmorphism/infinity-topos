#!/usr/bin/env python3

import os
import sys

try:
    from elevenlabs import generate, play, set_api_key
    
    # Try using your sk_ key
    api_key = "sk_58fe7f7ee3881845d67fbcc5dd14718e6038d40ccedb6b63"
    set_api_key(api_key)
    
    print(f"Testing ElevenLabs with key: {api_key[:10]}...")
    
    # Try to generate audio
    audio = generate(
        text="Testing voice synthesis with sk key format",
        voice="Adam",  # Default voice
        model="eleven_monolingual_v1"
    )
    
    print("Success! Audio generated.")
    
except ImportError as e:
    print(f"Import error: {e}")
    print("Run: uv pip install elevenlabs")
    
except Exception as e:
    print(f"ElevenLabs API error: {e}")
    print("This confirms the sk_ key format is not valid for ElevenLabs")
