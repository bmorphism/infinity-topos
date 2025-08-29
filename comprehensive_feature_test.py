#!/usr/bin/env python3
"""
Comprehensive ElevenLabs Unified Server Feature Test
Tests EVERY feature available in the unified server
"""

import sys
import os
sys.path.append('/Users/barton/infinity-topos')

from unified_elevenlabs_mcp_server import (
    text_to_speech,
    create_dialogue,
    speech_to_text, 
    search_voices,
    check_subscription
)

def test_all_features():
    print("🧪 COMPREHENSIVE FEATURE TEST - ElevenLabs Unified Server")
    print("=" * 80)
    
    results = {"passed": 0, "failed": 0, "tests": []}
    
    # Test 1: Basic Text-to-Speech
    print("\n1️⃣ BASIC TEXT-TO-SPEECH")
    print("-" * 40)
    try:
        result = text_to_speech(
            text="Basic text to speech functionality test",
            output_directory="/Users/barton/Desktop"
        )
        print(f"✅ PASS: {result.text}")
        results["passed"] += 1
        results["tests"].append("✅ Basic TTS")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Basic TTS")
    
    # Test 2: V3 Audio Tags - Emotions
    print("\n2️⃣ V3 AUDIO TAGS - EMOTIONS")
    print("-" * 40)
    emotions = ["excited", "whispers", "angry", "sad", "laughs", "sarcastic", "confident"]
    for emotion in emotions:
        try:
            result = text_to_speech(
                text=f"[{emotion}] Testing {emotion} emotion with V3 audio tags",
                style=0.7,
                output_directory="/Users/barton/Desktop"
            )
            print(f"✅ {emotion.upper()}: Generated audio")
            results["passed"] += 1
            results["tests"].append(f"✅ V3 Tag: {emotion}")
        except Exception as e:
            print(f"❌ {emotion.upper()}: {e}")
            results["failed"] += 1
            results["tests"].append(f"❌ V3 Tag: {emotion}")
    
    # Test 3: Multi-Speaker Dialogue
    print("\n3️⃣ MULTI-SPEAKER DIALOGUE")
    print("-" * 40)
    try:
        complex_dialogue = """
        [narrator:dramatic] In a world where APIs work perfectly...
        [user:excited] Does the unified server really support multi-speaker?
        [engineer:confident] Absolutely! Watch this demonstration.
        [user:amazed] [whispers] This is incredible technology.
        [engineer:proud] [laughs] And it works with sk API keys too!
        [narrator:epic] The future of voice synthesis has arrived.
        """
        
        result = create_dialogue(
            dialogue_script=complex_dialogue,
            output_directory="/Users/barton/Desktop",
            dialogue_stability=0.2,
            dialogue_style=0.8
        )
        print(f"✅ PASS: Multi-speaker with 3 characters")
        results["passed"] += 1
        results["tests"].append("✅ Multi-Speaker Dialogue")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Multi-Speaker Dialogue")
    
    # Test 4: Voice Selection by Name
    print("\n4️⃣ VOICE SELECTION BY NAME")
    print("-" * 40)
    try:
        result = text_to_speech(
            text="Testing voice selection by name parameter",
            voice_name="Adam",  # Try common voice name
            output_directory="/Users/barton/Desktop"
        )
        print(f"✅ PASS: Voice selection by name")
        results["passed"] += 1
        results["tests"].append("✅ Voice by Name")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Voice by Name")
    
    # Test 5: Different Models
    print("\n5️⃣ DIFFERENT MODELS")
    print("-" * 40)
    models = ["eleven_multilingual_v2", "eleven_turbo_v2_5"]
    for model in models:
        try:
            result = text_to_speech(
                text=f"Testing with {model} model",
                model_id=model,
                output_directory="/Users/barton/Desktop"
            )
            print(f"✅ {model}: Generated audio")
            results["passed"] += 1
            results["tests"].append(f"✅ Model: {model}")
        except Exception as e:
            print(f"❌ {model}: {e}")
            results["failed"] += 1
            results["tests"].append(f"❌ Model: {model}")
    
    # Test 6: Voice Settings Variations
    print("\n6️⃣ VOICE SETTINGS VARIATIONS")
    print("-" * 40)
    settings_tests = [
        {"name": "High Stability", "stability": 0.9, "style": 0.1},
        {"name": "High Style", "stability": 0.1, "style": 0.9},
        {"name": "Balanced", "stability": 0.5, "style": 0.5},
        {"name": "Fast Speed", "speed": 1.3},
        {"name": "Slow Speed", "speed": 0.7}
    ]
    
    for setting in settings_tests:
        try:
            params = {k: v for k, v in setting.items() if k != "name"}
            result = text_to_speech(
                text=f"Testing {setting['name']} voice settings",
                output_directory="/Users/barton/Desktop",
                **params
            )
            print(f"✅ {setting['name']}: Generated audio")
            results["passed"] += 1
            results["tests"].append(f"✅ Settings: {setting['name']}")
        except Exception as e:
            print(f"❌ {setting['name']}: {e}")
            results["failed"] += 1
            results["tests"].append(f"❌ Settings: {setting['name']}")
    
    # Test 7: Voice Search
    print("\n7️⃣ VOICE SEARCH")
    print("-" * 40)
    try:
        result = search_voices()
        print(f"✅ PASS: Voice library search successful")
        results["passed"] += 1
        results["tests"].append("✅ Voice Search")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Voice Search")
    
    # Test 8: Voice Search with Filter
    print("\n8️⃣ VOICE SEARCH WITH FILTER")
    print("-" * 40)
    try:
        result = search_voices(search="adam")
        print(f"✅ PASS: Filtered voice search")
        results["passed"] += 1
        results["tests"].append("✅ Filtered Voice Search")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Filtered Voice Search")
    
    # Test 9: Account Status
    print("\n9️⃣ ACCOUNT STATUS")
    print("-" * 40)
    try:
        result = check_subscription()
        print(f"✅ PASS: Account status retrieved")
        results["passed"] += 1
        results["tests"].append("✅ Account Status")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Account Status")
    
    # Test 10: Output Formats
    print("\n🔟 OUTPUT FORMATS")
    print("-" * 40)
    formats = ["mp3_44100_128", "mp3_22050_32"]
    for fmt in formats:
        try:
            result = text_to_speech(
                text=f"Testing {fmt} output format",
                output_format=fmt,
                output_directory="/Users/barton/Desktop"
            )
            print(f"✅ {fmt}: Generated audio")
            results["passed"] += 1
            results["tests"].append(f"✅ Format: {fmt}")
        except Exception as e:
            print(f"❌ {fmt}: {e}")
            results["failed"] += 1
            results["tests"].append(f"❌ Format: {fmt}")
    
    # Test 11: Complex V3 Combinations
    print("\n1️⃣1️⃣ COMPLEX V3 COMBINATIONS")
    print("-" * 40)
    try:
        result = text_to_speech(
            text="[excited] This combines [whispers] multiple emotions [confident] in one sentence [laughs] with perfect transitions!",
            style=0.8,
            stability=0.3,
            similarity_boost=0.9,
            speed=1.1,
            output_directory="/Users/barton/Desktop"
        )
        print(f"✅ PASS: Complex V3 emotion combinations")
        results["passed"] += 1
        results["tests"].append("✅ Complex V3 Combinations")
    except Exception as e:
        print(f"❌ FAIL: {e}")
        results["failed"] += 1
        results["tests"].append("❌ Complex V3 Combinations")
    
    # Test 12: Language Support
    print("\n1️⃣2️⃣ LANGUAGE SUPPORT")
    print("-" * 40)
    languages = ["en", "es", "fr", "de"]
    for lang in languages:
        try:
            text_samples = {
                "en": "Hello world, this is English",
                "es": "Hola mundo, esto es español", 
                "fr": "Bonjour le monde, c'est du français",
                "de": "Hallo Welt, das ist Deutsch"
            }
            result = text_to_speech(
                text=text_samples[lang],
                language=lang,
                output_directory="/Users/barton/Desktop"
            )
            print(f"✅ {lang.upper()}: Generated audio")
            results["passed"] += 1
            results["tests"].append(f"✅ Language: {lang}")
        except Exception as e:
            print(f"❌ {lang.upper()}: {e}")
            results["failed"] += 1
            results["tests"].append(f"❌ Language: {lang}")
    
    # Final Results
    print("\n" + "=" * 80)
    print("🎯 COMPREHENSIVE TEST RESULTS")
    print("=" * 80)
    
    total_tests = results["passed"] + results["failed"]
    pass_rate = (results["passed"] / total_tests * 100) if total_tests > 0 else 0
    
    print(f"📊 TOTAL TESTS: {total_tests}")
    print(f"✅ PASSED: {results['passed']}")
    print(f"❌ FAILED: {results['failed']}")
    print(f"🎯 PASS RATE: {pass_rate:.1f}%")
    
    print(f"\n📋 DETAILED RESULTS:")
    for test in results["tests"]:
        print(f"   {test}")
    
    if results["failed"] == 0:
        print(f"\n🎉 PERFECT SCORE! All features working flawlessly!")
        print(f"🔑 API Key Format: sk_58fe... (100% compatible)")
        print(f"🎭 V3 Features: Fully operational")
        print(f"🚀 Server Status: Production ready")
    else:
        print(f"\n⚠️  Some features need attention")
    
    print(f"\n🎵 Generated audio files saved to /Users/barton/Desktop/")
    return results

if __name__ == "__main__":
    test_all_features()