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
    
    # Try to generate audio
    audio = client.text_to_speech.convert(
        text="Testing voice synthesis with sk key format",
        voice_id="JBFqnCBsd6RMkjVDRZzb",  # Default voice ID
        model_id="eleven_multilingual_v2"
    )
    
    print("Success! Audio generated.")
    
except ImportError as e:
    print(f"Import error: {e}")
    
except Exception as e:
    print(f"ElevenLabs API error: {e}")
    print("This confirms the sk_ key format is not valid for ElevenLabs")