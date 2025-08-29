#!/usr/bin/env python3
"""
Comprehensive ElevenLabs MCP Interaction Explorer
Demonstrates perturbative and non-perturbative exploration patterns
"""

import json
from typing import Dict, List, Any

class ElevenLabsMCPExplorer:
    """
    Explorer class for systematic testing of ElevenLabs MCP capabilities
    """
    
    # V3 Audio Tags Available
    AUDIO_TAGS = {
        "emotions": ["excited", "sad", "angry", "happy", "surprised", "fearful", "disgusted"],
        "delivery": ["whispers", "shouts", "sarcastic", "dramatic", "thoughtful", "confused"],
        "actions": ["laughs", "sighs", "giggles", "cries", "gasps", "screams"],
        "pacing": ["fast", "slow", "normal"],
        "emphasis": ["emphasis", "strong", "mild"]
    }
    
    # Parameter Constraints (discovered through testing)
    PARAMETER_LIMITS = {
        "speed": {"min": 0.7, "max": 1.2, "default": 1.0},
        "stability": {"min": 0.0, "max": 1.0, "default": 0.5},
        "similarity_boost": {"min": 0.0, "max": 1.0, "default": 0.75},
        "style": {"min": 0.0, "max": 1.0, "default": 0.4}
    }
    
    def generate_perturbative_tests(self) -> List[Dict[str, Any]]:
        """
        Generate small, incremental test cases for systematic exploration
        """
        tests = []
        
        # Test 1: Single emotion variations
        for emotion in self.AUDIO_TAGS["emotions"]:
            tests.append({
                "name": f"emotion_{emotion}",
                "text": f"[{emotion}] Testing the {emotion} emotional state in V3.",
                "params": {"style": 0.6}
            })
        
        # Test 2: Parameter sweeps
        for speed in [0.7, 0.9, 1.0, 1.1, 1.2]:
            tests.append({
                "name": f"speed_{speed}",
                "text": "Testing speed variation for natural speech rhythm.",
                "params": {"speed": speed}
            })
        
        # Test 3: Emotion transitions
        tests.append({
            "name": "emotion_transition",
            "text": "[happy] Life is wonderful! [sad] But sometimes challenging. [excited] Yet full of possibilities!",
            "params": {"stability": 0.3}
        })
        
        return tests
    
    def generate_non_perturbative_tests(self) -> List[Dict[str, Any]]:
        """
        Generate comprehensive, system-wide test scenarios
        """
        scenarios = []
        
        # Scenario 1: Complex multi-speaker narrative
        scenarios.append({
            "name": "complex_dialogue",
            "type": "dialogue",
            "script": """
                [narrator:dramatic] In a world where AI voices came alive...
                [hero:excited] I've discovered something incredible!
                [villain:sarcastic] Oh really? Do tell...
                [hero:whispers] The MCP server... it's more powerful than we thought.
                [villain:laughs] You fool! I've known all along!
                [sidekick:confused] Wait, what's happening here?
                [narrator:thoughtful] And so, the truth began to unfold...
            """,
            "params": {
                "dialogue_stability": 0.3,
                "dialogue_style": 0.8
            }
        })
        
        # Scenario 2: Emotional journey
        scenarios.append({
            "name": "emotional_journey",
            "type": "tts",
            "text": """
                [normal] Let me take you on an emotional journey.
                [excited] First, the thrill of discovery!
                [curious] Then, the questions that arise...
                [confused] The moments of uncertainty.
                [thoughtful] The deep contemplation.
                [dramatic] The sudden realization!
                [happy] And finally, the joy of understanding.
                [sighs] What a journey it has been.
            """,
            "params": {
                "style": 0.7,
                "stability": 0.4
            }
        })
        
        # Scenario 3: Technical demonstration
        scenarios.append({
            "name": "technical_demo",
            "type": "tts",
            "text": """
                [professional] Welcome to the ElevenLabs MCP technical demonstration.
                [emphasis] Key features include:
                [normal] Advanced emotional expression,
                [fast] Rapid speech delivery when needed,
                [slow] Or deliberate, measured pacing.
                [whispers] Subtle delivery modes,
                [shouts] AND DRAMATIC EMPHASIS!
                [laughs] Plus natural human expressions.
                [professional] All seamlessly integrated through the MCP protocol.
            """,
            "params": {
                "similarity_boost": 0.8,
                "use_speaker_boost": True
            }
        })
        
        return scenarios
    
    def analyze_mcp_interactions(self) -> Dict[str, Any]:
        """
        Analyze MCP server interaction patterns and capabilities
        """
        analysis = {
            "discovered_features": {
                "v3_capabilities": [
                    "Multi-modal emotional expression",
                    "Dynamic speaker switching",
                    "Real-time audio tag processing",
                    "Context-aware voice modulation"
                ],
                "parameter_interactions": [
                    "Style affects emotional expression intensity",
                    "Stability controls voice consistency",
                    "Speed limited to 0.7-1.2 range",
                    "Similarity boost enhances voice character"
                ],
                "mcp_integration": [
                    "Unified server supports both xi- and sk- API keys",
                    "Enhanced error handling with patched authentication",
                    "Streaming capabilities for real-time synthesis",
                    "Batch processing for dialogue generation"
                ]
            },
            "optimization_patterns": {
                "performance": [
                    "Cache voice selections for repeated use",
                    "Batch multiple TTS requests when possible",
                    "Use appropriate model based on complexity"
                ],
                "quality": [
                    "Balance stability and expressiveness",
                    "Match voice to content type",
                    "Use audio tags sparingly for impact"
                ]
            },
            "edge_cases": {
                "parameter_limits": "Speed values outside 0.7-1.2 cause errors",
                "tag_conflicts": "Some emotion tags may conflict",
                "voice_compatibility": "Not all voices support all V3 features equally"
            }
        }
        
        return analysis
    
    def generate_integration_examples(self) -> List[str]:
        """
        Generate practical integration examples
        """
        examples = [
            # Example 1: Podcast generator
            """
# Automated Podcast Generator
podcast_script = '''
[host:excited] Welcome to Tech Talk!
[host:normal] Today we're exploring AI voice synthesis.
[guest:thoughtful] It's fascinating how far we've come.
[host:curious] Tell us more about the technical details.
[guest:professional] Well, the V3 features enable...
'''
""",
            # Example 2: Interactive storytelling
            """
# Interactive Story Narration
def narrate_scene(emotion, text):
    return f"[{emotion}] {text}"

story_beats = [
    ("mysterious", "The door creaked open slowly..."),
    ("fearful", "A shadow moved in the darkness."),
    ("relieved", "It was just the cat."),
    ("laughs", "How silly to be so scared!")
]
""",
            # Example 3: Educational content
            """
# Educational Content Delivery
lesson = '''
[teacher:clear] Today's lesson: MCP Server Architecture
[emphasis] Pay attention to these key points:
[normal] First, the protocol design...
[slow] Take time to understand this concept.
[excited] This is where it gets interesting!
[thoughtful] Consider the implications...
'''
"""
        ]
        
        return examples

# Initialize explorer
explorer = ElevenLabsMCPExplorer()

# Generate test suites
perturbative_tests = explorer.generate_perturbative_tests()
non_perturbative_tests = explorer.generate_non_perturbative_tests()
analysis = explorer.analyze_mcp_interactions()
examples = explorer.generate_integration_examples()

# Output results
print("=== ElevenLabs MCP Exploration Results ===\n")
print(f"Perturbative Tests Generated: {len(perturbative_tests)}")
print(f"Non-Perturbative Scenarios: {len(non_perturbative_tests)}")
print(f"\nKey Discoveries:")
for category, items in analysis["discovered_features"].items():
    print(f"\n{category.replace('_', ' ').title()}:")
    for item in items:
        print(f"  • {item}")

print("\n=== Integration Examples ===")
for i, example in enumerate(examples, 1):
    print(f"\nExample {i}:")
    print(example)