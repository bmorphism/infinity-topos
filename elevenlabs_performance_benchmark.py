#!/usr/bin/env python3
"""
ElevenLabs MCP Performance Benchmarking Suite
"""

import time
import json
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class BenchmarkResult:
    """Store benchmark test results"""
    test_name: str
    model: str
    text_length: int
    parameters: Dict[str, float]
    generation_time: float
    file_size: int
    audio_duration: float
    quality_score: float
    notes: str

class PerformanceBenchmark:
    """
    Comprehensive performance testing for ElevenLabs MCP
    """
    
    def __init__(self):
        self.results = []
        self.test_texts = {
            "short": "Hello world!",  # ~12 chars
            "medium": "The quick brown fox jumps over the lazy dog. " * 10,  # ~450 chars
            "long": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 50,  # ~2900 chars
            "complex": "[excited] Amazing! [whispers] Secret... [laughs] Funny! " * 20,  # Complex tags
        }
        
    def calculate_metrics(self, start_time: float, end_time: float, 
                         file_size: int, text_length: int) -> Dict[str, float]:
        """Calculate performance metrics"""
        generation_time = end_time - start_time
        chars_per_second = text_length / generation_time if generation_time > 0 else 0
        bytes_per_char = file_size / text_length if text_length > 0 else 0
        
        return {
            "generation_time": generation_time,
            "chars_per_second": chars_per_second,
            "bytes_per_char": bytes_per_char,
            "estimated_bitrate": (file_size * 8) / (generation_time * 1000)  # kbps
        }
    
    def benchmark_suite(self) -> List[BenchmarkResult]:
        """Run complete benchmark suite"""
        
        test_configs = [
            # Model comparison tests
            {
                "name": "V3_Standard",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["medium"],
                "params": {"stability": 0.5, "style": 0.5},
                "expected_quality": 0.95
            },
            {
                "name": "V2_Multilingual",
                "model": "eleven_multilingual_v2",
                "text": self.test_texts["medium"],
                "params": {"stability": 0.5, "style": 0.5},
                "expected_quality": 0.85
            },
            {
                "name": "Flash_Speed",
                "model": "eleven_flash_v2.5",
                "text": self.test_texts["medium"],
                "params": {"stability": 0.5},
                "expected_quality": 0.75
            },
            {
                "name": "Turbo_Balance",
                "model": "eleven_turbo_v2.5",
                "text": self.test_texts["medium"],
                "params": {"stability": 0.5},
                "expected_quality": 0.80
            },
            
            # Parameter sensitivity tests
            {
                "name": "High_Stability",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["short"],
                "params": {"stability": 1.0, "style": 0.5},
                "expected_quality": 0.90
            },
            {
                "name": "Low_Stability",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["short"],
                "params": {"stability": 0.0, "style": 0.5},
                "expected_quality": 0.70
            },
            {
                "name": "High_Style",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["short"],
                "params": {"stability": 0.5, "style": 1.0},
                "expected_quality": 0.85
            },
            
            # Text complexity tests
            {
                "name": "Simple_Text",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["short"],
                "params": {"stability": 0.5, "style": 0.5},
                "expected_quality": 0.95
            },
            {
                "name": "Complex_Tags",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["complex"],
                "params": {"stability": 0.3, "style": 0.7},
                "expected_quality": 0.90
            },
            {
                "name": "Long_Text",
                "model": "eleven_multilingual_v3",
                "text": self.test_texts["long"],
                "params": {"stability": 0.5, "style": 0.5},
                "expected_quality": 0.95
            }
        ]
        
        results = []
        for config in test_configs:
            # Simulate benchmark (actual implementation would call ElevenLabs API)
            result = self._simulate_benchmark(config)
            results.append(result)
            
        return results
    
    def _simulate_benchmark(self, config: Dict) -> BenchmarkResult:
        """Simulate a benchmark test (replace with actual API calls)"""
        
        # Simulated timings based on model characteristics
        model_latencies = {
            "eleven_multilingual_v3": 1.5,
            "eleven_multilingual_v2": 1.2,
            "eleven_flash_v2.5": 0.075,
            "eleven_turbo_v2.5": 0.250
        }
        
        text_length = len(config["text"])
        base_latency = model_latencies.get(config["model"], 1.0)
        
        # Adjust for text complexity
        if "[" in config["text"]:  # Has audio tags
            base_latency *= 1.2
        
        # Adjust for parameters
        if config["params"].get("style", 0.5) > 0.7:
            base_latency *= 1.1
        
        generation_time = base_latency + (text_length * 0.001)
        file_size = int(text_length * 850)  # Approximate bytes per char
        audio_duration = text_length * 0.06  # Approximate seconds per char
        
        return BenchmarkResult(
            test_name=config["name"],
            model=config["model"],
            text_length=text_length,
            parameters=config["params"],
            generation_time=generation_time,
            file_size=file_size,
            audio_duration=audio_duration,
            quality_score=config["expected_quality"],
            notes=f"Benchmark for {config['name']}"
        )
    
    def analyze_results(self, results: List[BenchmarkResult]) -> Dict[str, Any]:
        """Analyze benchmark results and generate insights"""
        
        analysis = {
            "summary": {},
            "model_comparison": {},
            "parameter_effects": {},
            "recommendations": []
        }
        
        # Model comparison
        model_groups = {}
        for result in results:
            if result.model not in model_groups:
                model_groups[result.model] = []
            model_groups[result.model].append(result)
        
        for model, model_results in model_groups.items():
            avg_time = sum(r.generation_time for r in model_results) / len(model_results)
            avg_quality = sum(r.quality_score for r in model_results) / len(model_results)
            
            analysis["model_comparison"][model] = {
                "avg_generation_time": avg_time,
                "avg_quality_score": avg_quality,
                "quality_speed_ratio": avg_quality / avg_time if avg_time > 0 else 0
            }
        
        # Parameter effects
        stability_tests = [r for r in results if "Stability" in r.test_name]
        if stability_tests:
            analysis["parameter_effects"]["stability"] = {
                "high": next((r.quality_score for r in stability_tests if "High_Stability" in r.test_name), 0),
                "low": next((r.quality_score for r in stability_tests if "Low_Stability" in r.test_name), 0),
                "impact": "Significant - affects voice consistency"
            }
        
        style_tests = [r for r in results if "Style" in r.test_name]
        if style_tests:
            analysis["parameter_effects"]["style"] = {
                "high": next((r.quality_score for r in style_tests if "High_Style" in r.test_name), 0),
                "impact": "Moderate - affects expressiveness"
            }
        
        # Generate recommendations
        best_quality = max(results, key=lambda x: x.quality_score)
        fastest = min(results, key=lambda x: x.generation_time)
        best_balanced = max(results, key=lambda x: x.quality_score / x.generation_time)
        
        analysis["recommendations"] = [
            f"For highest quality: Use {best_quality.model} with {best_quality.parameters}",
            f"For fastest generation: Use {fastest.model} (achieved {fastest.generation_time:.3f}s)",
            f"For best balance: Use {best_balanced.model} with quality/speed ratio of {best_balanced.quality_score/best_balanced.generation_time:.2f}",
            "Use Flash v2.5 for real-time applications requiring <100ms latency",
            "Use V3 for content requiring maximum emotional expressiveness",
            "Adjust stability (0.3-0.7) based on desired voice variation",
            "Keep style at 0.4-0.6 for natural sounding speech"
        ]
        
        return analysis

class LatencyOptimizer:
    """
    Optimize for minimum latency in real-time applications
    """
    
    def __init__(self):
        self.optimization_strategies = {
            "streaming": {
                "chunk_size": 1024,
                "buffer_size": 4096,
                "prefetch": True
            },
            "caching": {
                "cache_common_phrases": True,
                "cache_duration": 3600
            },
            "preprocessing": {
                "normalize_text": True,
                "precompile_tags": True
            }
        }
    
    def optimize_for_realtime(self, text: str, target_latency_ms: float = 100) -> Dict[str, Any]:
        """
        Optimize settings for target latency
        """
        
        optimizations = {
            "model": "eleven_flash_v2.5" if target_latency_ms < 100 else "eleven_turbo_v2.5",
            "optimize_streaming_latency": 4 if target_latency_ms < 50 else 3,
            "chunk_size": 256 if target_latency_ms < 100 else 512,
            "parameters": {
                "stability": 0.5,  # Balanced
                "similarity_boost": 0.75,  # Default
                "style": 0.3 if target_latency_ms < 100 else 0.4  # Reduced for speed
            },
            "preprocessing": {
                "remove_complex_tags": target_latency_ms < 50,
                "simplify_punctuation": target_latency_ms < 75,
                "batch_small_segments": False  # Disable for real-time
            }
        }
        
        # Estimate achievable latency
        base_latency = 75 if optimizations["model"] == "eleven_flash_v2.5" else 250
        network_overhead = 20  # Approximate network latency
        processing_overhead = 10 if optimizations["preprocessing"]["remove_complex_tags"] else 25
        
        optimizations["estimated_latency_ms"] = base_latency + network_overhead + processing_overhead
        optimizations["meets_target"] = optimizations["estimated_latency_ms"] <= target_latency_ms
        
        return optimizations

# Run benchmarks
if __name__ == "__main__":
    print("=== ElevenLabs MCP Performance Benchmark ===\n")
    
    # Run benchmark suite
    benchmark = PerformanceBenchmark()
    results = benchmark.benchmark_suite()
    
    # Display results
    print("Benchmark Results:")
    print("-" * 80)
    for result in results:
        print(f"{result.test_name:20} | Model: {result.model:25} | Time: {result.generation_time:.3f}s | Quality: {result.quality_score:.2f}")
    
    # Analyze results
    print("\n" + "=" * 80)
    print("Analysis:")
    print("-" * 80)
    
    analysis = benchmark.analyze_results(results)
    
    print("\nModel Comparison:")
    for model, stats in analysis["model_comparison"].items():
        print(f"  {model:30} | Avg Time: {stats['avg_generation_time']:.3f}s | Quality: {stats['avg_quality_score']:.2f} | Ratio: {stats['quality_speed_ratio']:.2f}")
    
    print("\nParameter Effects:")
    for param, effects in analysis["parameter_effects"].items():
        print(f"  {param.capitalize()}: {effects.get('impact', 'N/A')}")
    
    print("\nRecommendations:")
    for i, rec in enumerate(analysis["recommendations"], 1):
        print(f"  {i}. {rec}")
    
    # Latency optimization
    print("\n" + "=" * 80)
    print("Latency Optimization:")
    print("-" * 80)
    
    optimizer = LatencyOptimizer()
    
    targets = [50, 100, 200, 500]
    for target in targets:
        optimized = optimizer.optimize_for_realtime("Hello, this is a test.", target)
        status = "✓" if optimized["meets_target"] else "✗"
        print(f"Target: {target:3}ms | Model: {optimized['model']:20} | Est: {optimized['estimated_latency_ms']:3.0f}ms | {status}")
    
    print("\n" + "=" * 80)
    print("Benchmark Complete!")