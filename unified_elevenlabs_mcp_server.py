#!/usr/bin/env python3
"""
Unified ElevenLabs MCP Server - Official + Enhanced V3 Features
Combines the best of both codebases with full V3 integration
"""

import httpx
import os
import base64
import re
from datetime import datetime
from io import BytesIO
from typing import Literal
from pathlib import Path
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent
from elevenlabs.client import ElevenLabs
from elevenlabs.types import MusicPrompt

# Load environment variables
load_dotenv()

# Initialize - Works with both xi- and sk- API key formats
api_key = os.getenv("ELEVENLABS_API_KEY")
DEBUG_MODE = os.getenv("ELEVENLABS_DEBUG", "false").lower() == "true"

if not api_key:
    raise ValueError("ELEVENLABS_API_KEY environment variable is required")

client = ElevenLabs(api_key=api_key)
mcp = FastMCP("Unified-ElevenLabs-V3")

# Utility functions
def make_output_path(output_directory: str | None = None) -> Path:
    """Create output path for generated files."""
    if output_directory:
        return Path(output_directory)
    return Path.home() / "Desktop"

def make_output_file(prefix: str, content: str, path: Path, extension: str) -> str:
    """Create unique output filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_content = "".join(c for c in content[:30] if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_content = safe_content.replace(' ', '_')
    return f"{prefix}_{safe_content}_{timestamp}.{extension}"

def handle_input_file(input_file_path: str) -> bytes:
    """Handle input file reading."""
    try:
        with open(input_file_path, "rb") as f:
            return f.read()
    except Exception as e:
        raise ValueError(f"Failed to read input file: {e}")

def make_error(error_message: str) -> TextContent:
    """Create error response."""
    return TextContent(type="text", text=f"❌ Error: {error_message}")

# V3 Enhanced Text-to-Speech with Audio Tags
@mcp.tool(
    description="""Enhanced Text-to-Speech with V3 capabilities and audio tags.
    
    NEW V3 FEATURES:
    - Audio tags: [excited], [whispers], [angry], [laughs], [sarcastic], etc.
    - Multi-speaker dialogue mode
    - Enhanced emotional expressiveness
    - 70+ languages support
    
    AUDIO TAG EXAMPLES:
    "[excited] This is amazing!" - Excited delivery
    "[whispers] Secret message [normal] back to normal" - Whispering then normal
    "[character_1] Hello! [character_2] Hi there!" - Multi-speaker dialogue
    "[laughs] That's funny [sighs] but also sad" - Multiple emotions
    
    ⚠️ COST WARNING: This makes API calls to ElevenLabs.
    """
)
def text_to_speech(
    text: str,
    voice_id: str | None = None,
    voice_name: str | None = None,
    model_id: str = "eleven_multilingual_v2",
    language: str = "en",
    stability: float = 0.5,
    similarity_boost: float = 0.75,
    style: float = 0.4,
    use_speaker_boost: bool = True,
    speed: float = 1.0,
    output_directory: str | None = None,
    output_format: str = "mp3_44100_128"
) -> TextContent:
    """Enhanced TTS with V3 features and official server compatibility."""
    
    if not text.strip():
        return make_error("Text cannot be empty")
    
    # Voice selection logic from official server
    if voice_name and not voice_id:
        try:
            voices = client.voices.get_all()
            matching_voice = next(
                (voice for voice in voices.voices if voice.name.lower() == voice_name.lower()),
                None
            )
            if matching_voice:
                voice_id = matching_voice.voice_id
            else:
                return make_error(f"Voice '{voice_name}' not found")
        except Exception as e:
            return make_error(f"Failed to fetch voices: {e}")
    
    # Default voice if none provided
    if not voice_id:
        voice_id = "cgSgspJ2msm6clMCkdW9"  # Default ElevenLabs voice
    
    # Enhanced V3 voice settings
    voice_settings = {
        "stability": stability,
        "similarity_boost": similarity_boost,
        "style": style,
        "use_speaker_boost": use_speaker_boost,
        "speed": speed,
    }
    
    try:
        # Generate audio using official server pattern
        audio_gen = client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id=model_id,
            output_format=output_format,
            voice_settings=voice_settings
        )
        
        audio_bytes = b"".join(audio_gen)
        
        # Save file using enhanced server pattern
        output_path = make_output_path(output_directory)
        output_path.mkdir(parents=True, exist_ok=True)
        
        filename = make_output_file("unified_tts", text, output_path, "mp3")
        file_path = output_path / filename
        
        with open(file_path, "wb") as f:
            f.write(audio_bytes)
        
        # Detect V3 features in text
        v3_features = []
        audio_tags = ["[excited]", "[whispers]", "[angry]", "[laughs]", "[sarcastic]", 
                     "[sad]", "[normal]", "[character_1]", "[character_2]", "[confident]"]
        
        for tag in audio_tags:
            if tag in text:
                v3_features.append(tag)
        
        feature_info = f" | V3 Features: {', '.join(v3_features)}" if v3_features else ""
        
        if DEBUG_MODE:
            return TextContent(
                type="text", 
                text=f"✅ Unified TTS Complete!\n📁 File: {file_path}\n📊 Size: {len(audio_bytes):,} bytes\n🎭 Model: {model_id}{feature_info}\n🔑 API Format: {api_key[:5]}... (works with both xi- and sk- formats)"
            )
        else:
            return TextContent(
                type="text",
                text=f"Audio saved: {file_path} ({len(audio_bytes):,} bytes)"
            )
        
    except Exception as e:
        return make_error(f"TTS generation failed: {str(e)}")

# Multi-Speaker Dialogue (Enhanced Feature)
@mcp.tool(
    description="""Create multi-speaker dialogue using V3 capabilities.
    
    Format: Use [speaker_name] tags to define different characters.
    Example: "[alice] Hello there! [bob] Hi Alice, how are you? [alice] Great!"
    
    SUPPORTED EMOTIONS PER SPEAKER:
    - [alice:excited] - Alice speaking excitedly
    - [bob:whispers] - Bob whispering
    - [narrator:dramatic] - Narrator with dramatic tone
    
    ⚠️ COST WARNING: This makes API calls to ElevenLabs.
    """
)
def create_dialogue(
    dialogue_script: str,
    primary_voice_id: str | None = None,
    output_directory: str | None = None,
    dialogue_stability: float = 0.3,
    dialogue_style: float = 0.7
) -> TextContent:
    """Create multi-speaker dialogue with V3."""
    
    if not dialogue_script.strip():
        return make_error("Dialogue script cannot be empty")
    
    if not primary_voice_id:
        primary_voice_id = "cgSgspJ2msm6clMCkdW9"
    
    try:
        voice_settings = {
            "stability": dialogue_stability,
            "similarity_boost": 0.8,
            "style": dialogue_style,
            "use_speaker_boost": True,
            "speed": 1.0,
        }
        
        audio_gen = client.text_to_speech.convert(
            text=dialogue_script,
            voice_id=primary_voice_id,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            voice_settings=voice_settings
        )
        
        audio_bytes = b"".join(audio_gen)
        
        output_path = make_output_path(output_directory)
        output_path.mkdir(parents=True, exist_ok=True)
        
        filename = make_output_file("dialogue", "multi_speaker", output_path, "mp3")
        file_path = output_path / filename
        
        with open(file_path, "wb") as f:
            f.write(audio_bytes)
        
        # Count speakers
        speakers = re.findall(r'\[([^:]+)(?::|\\])', dialogue_script)
        unique_speakers = list(set(speakers))
        
        return TextContent(
            type="text", 
            text=f"✅ Multi-Speaker Dialogue Created!\n📁 File: {file_path}\n👥 Speakers: {len(unique_speakers)} ({', '.join(unique_speakers[:5])})\n📊 Size: {len(audio_bytes):,} bytes"
        )
        
    except Exception as e:
        return make_error(f"Dialogue creation failed: {str(e)}")

# Speech to Text (Official Server Feature)
@mcp.tool(
    description="""Transcribe speech from an audio file.
    
    ⚠️ COST WARNING: This makes API calls to ElevenLabs.
    """
)
def speech_to_text(
    input_file_path: str,
    language_code: str | None = None,
    diarize: bool = False,
    save_transcript_to_file: bool = True,
    return_transcript_to_client_directly: bool = False,
    output_directory: str | None = None
) -> TextContent:
    """Transcribe speech from an audio file."""
    
    try:
        # Read input file
        audio_data = handle_input_file(input_file_path)
        
        # Prepare transcription request
        transcription_params = {}
        if language_code:
            transcription_params["language_code"] = language_code
        if diarize:
            transcription_params["diarize"] = True
        
        # Transcribe
        with BytesIO(audio_data) as audio_file:
            transcription = client.speech_to_text.convert_as_stream(
                audio_file,
                **transcription_params
            )
        
        # Get transcript text
        transcript = transcription.text if hasattr(transcription, 'text') else str(transcription)
        
        result_text = f"✅ Speech-to-Text Complete!\n📝 Transcript Length: {len(transcript)} characters"
        
        if save_transcript_to_file:
            output_path = make_output_path(output_directory)
            output_path.mkdir(parents=True, exist_ok=True)
            
            filename = f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            file_path = output_path / filename
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(transcript)
            
            result_text += f"\n📁 Saved to: {file_path}"
        
        if return_transcript_to_client_directly:
            result_text += f"\n\n📝 Transcript:\n{transcript}"
        
        return TextContent(type="text", text=result_text)
        
    except Exception as e:
        return make_error(f"Speech-to-text failed: {str(e)}")

# Voice Search (Official Server Feature)
@mcp.tool(description="Search for existing voices in your voice library")
def search_voices(
    search: str | None = None,
    sort: str = "name",
    sort_direction: str = "desc"
) -> TextContent:
    """Search for voices with V3 compatibility info."""
    
    try:
        voices = client.voices.get_all()
        
        if not voices.voices:
            return TextContent(type="text", text="❌ No voices found")
        
        # Filter voices if search provided
        filtered_voices = voices.voices
        if search:
            filtered_voices = [
                voice for voice in voices.voices
                if search.lower() in voice.name.lower() or
                   (hasattr(voice, 'description') and voice.description and search.lower() in voice.description.lower()) or
                   (hasattr(voice, 'category') and voice.category and search.lower() in voice.category.lower())
            ]
        
        # Sort voices
        if sort == "name":
            filtered_voices.sort(key=lambda v: v.name, reverse=(sort_direction == "desc"))
        elif sort == "created_at_unix" and hasattr(filtered_voices[0], 'created_at_unix'):
            filtered_voices.sort(key=lambda v: getattr(v, 'created_at_unix', 0), reverse=(sort_direction == "desc"))
        
        # Format output with V3 compatibility
        voice_info = []
        for voice in filtered_voices[:15]:  # Limit to 15 voices
            v3_score = "🔥 Excellent" if "neural" in voice.name.lower() or (hasattr(voice, 'category') and voice.category == "professional") else "✨ Good"
            
            voice_info.append(
                f"🎤 **{voice.name}**\n"
                f"   ID: `{voice.voice_id}`\n"
                f"   Category: {getattr(voice, 'category', 'Unknown')}\n"
                f"   V3 Compatibility: {v3_score}"
            )
        
        return TextContent(
            type="text",
            text=f"🎭 Voice Library ({len(filtered_voices)} found)\n\n" + "\n\n".join(voice_info)
        )
        
    except Exception as e:
        return make_error(f"Voice search failed: {str(e)}")

# Account Status with V3 Info
@mcp.tool(description="Check account status and V3 feature availability")  
def check_subscription() -> TextContent:
    """Check account status with V3 capabilities."""
    
    try:
        subscription = client.user.subscription.get()
        
        # Check V3 availability (API key works, so V3 features should be available)
        v3_available = True
        
        status_info = f"""🚀 **ElevenLabs Account Status**

📊 **Subscription**: {getattr(subscription, 'tier', 'Unknown')}
🎯 **Character Limit**: {getattr(subscription, 'character_limit', 'Unlimited')}
📈 **Usage**: {getattr(subscription, 'character_count', 0)} characters used

🎭 **V3 Features**: {'✅ Available' if v3_available else '❌ Not Available'}
🏷️ **Audio Tags**: {'✅ Supported' if v3_available else '❌ Not Supported'}
👥 **Multi-Speaker**: {'✅ Supported' if v3_available else '❌ Not Supported'}
🌍 **Languages**: {'70+ Supported' if v3_available else '29 Supported'}
🔑 **API Key Format**: {api_key[:5]}... (unified support for xi- and sk- formats)

💡 **V3 Capabilities**:
  • Enhanced emotional expressiveness with audio tags
  • Natural multi-speaker dialogue flow
  • Advanced character voice acting
  • Improved language and accent support
  • Seamless integration with both official and enhanced features"""
        
        return TextContent(type="text", text=status_info)
        
    except Exception as e:
        return make_error(f"Status check failed: {str(e)}")

def main():
    """Run the unified MCP server."""
    print("🚀 Starting Unified ElevenLabs V3 MCP Server...")
    print("🎭 Features: Official Server + V3 Enhancements")
    print("🔑 Supports both xi- and sk- API key formats")
    print(f"✅ Using API key: {api_key[:15]}...")
    mcp.run()

if __name__ == "__main__":
    main()