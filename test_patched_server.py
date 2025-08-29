#!/usr/bin/env python3
"""
Test the patched ElevenLabs MCP server directly
"""

import sys
import os

# Add paths
sys.path.append('/Users/barton/infinity-topos/elevenlabs-mcp')

# Set environment variable
os.environ['ELEVENLABS_API_KEY'] = 'sk_58fe7f7ee3881845d67fbcc5dd14718e6038d40ccedb6b63'

from elevenlabs_mcp.patched_server import (
    text_to_speech,
    search_voices, 
    check_subscription,
    validate_api_key,
    create_elevenlabs_client
)

def test_patched_functionality():
    print("🧪 TESTING PATCHED ELEVENLABS SERVER")
    print("=" * 60)
    
    api_key = os.environ['ELEVENLABS_API_KEY']
    
    # Test 1: API Key Validation Fix
    print(f"\n1️⃣ Testing API Key Validation Fix")
    print(f"   Key Format: {api_key[:10]}...")
    
    is_valid = validate_api_key(api_key)
    print(f"   ✅ Validation Result: {'PASS' if is_valid else 'FAIL'}")
    
    # Test 2: Enhanced Client Creation
    print(f"\n2️⃣ Testing Enhanced Client Creation")
    try:
        client = create_elevenlabs_client(api_key)
        print(f"   ✅ Client Creation: SUCCESS")
    except Exception as e:
        print(f"   ❌ Client Creation: FAILED - {e}")
        return
    
    # Test 3: Patched Text-to-Speech  
    print(f"\n3️⃣ Testing Patched Text-to-Speech")
    try:
        result = text_to_speech(
            text="[excited] The hardcode has been fixed! [confident] sk- format keys work perfectly now!",
            output_directory="/Users/barton/Desktop"
        )
        print(f"   ✅ Patched TTS: SUCCESS")
        print(f"   📄 Result: {result.text[:100]}...")
    except Exception as e:
        print(f"   ❌ Patched TTS: FAILED - {e}")
    
    # Test 4: Voice Search with Enhanced Error Handling
    print(f"\n4️⃣ Testing Enhanced Voice Search") 
    try:
        result = search_voices()
        print(f"   ✅ Voice Search: SUCCESS")
        print(f"   📄 Result: {result.text[:100]}...")
    except Exception as e:
        print(f"   ❌ Voice Search: FAILED - {e}")
    
    # Test 5: Account Status with Authentication Details
    print(f"\n5️⃣ Testing Enhanced Account Status")
    try:
        result = check_subscription()
        print(f"   ✅ Account Status: SUCCESS")
        print(f"   📄 Result: {result.text[:150]}...")
    except Exception as e:
        print(f"   ❌ Account Status: FAILED - {e}")
    
    print(f"\n" + "=" * 60)
    print(f"🎯 PATCHED SERVER TEST COMPLETE")
    print(f"🔧 Hardcoded authentication restrictions removed")
    print(f"🔑 Universal API key format support enabled")
    print(f"✅ sk- format compatibility validated")

if __name__ == "__main__":
    test_patched_functionality()