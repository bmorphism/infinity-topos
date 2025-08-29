#!/usr/bin/env python3

import os
import sys

try:
    from elevenlabs.client import ElevenLabs
    
    # Your WORKING sk_ key!
    api_key = "sk_58fe7f7ee3881845d67fbcc5dd14718e6038d40ccedb6b63"
    
    print(f"Using working ElevenLabs key: {api_key[:15]}...")
    
    # Create client
    client = ElevenLabs(api_key=api_key)
    
    # Get voices
    voices = client.voices.get_all()
    print(f"✅ Found {len(voices.voices)} voices")
    
    # Generate audio
    print("🎵 Generating audio...")
    audio_generator = client.text_to_speech.convert(
        text="Success! The sk key format is working with ElevenLabs. This proves the MCP configuration was wrong, not the key.",
        voice_id=voices.voices[0].voice_id,
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128"
    )
    
    # Convert generator to bytes
    audio_bytes = b''.join(audio_generator)
    
    print(f"✅ Audio generated: {len(audio_bytes)} bytes")
    
    # Save to file
    output_path = "/Users/barton/Desktop/working_sk_key_audio.mp3"
    with open(output_path, "wb") as f:
        f.write(audio_bytes)
    print(f"🎵 Audio saved to: {output_path}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("Error type:", type(e).__name__)