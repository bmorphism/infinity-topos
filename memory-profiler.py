#!/usr/bin/env python3
"""
Memory Profiler for MCP Servers
Lightweight memory profiling tool for resource-constrained development.
"""
import tracemalloc
import psutil
import time
import os
import sys
import subprocess
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict

@dataclass
class MemorySnapshot:
    timestamp: float
    total_mb: float
    heap_mb: float
    rss_mb: float
    top_consumers: List[Tuple[str, float]]

class LightweightMemoryProfiler:
    def __init__(self, memory_limit_mb: int = 150):
        self.memory_limit = memory_limit_mb
        self.snapshots: List[MemorySnapshot] = []
        self.process = psutil.Process()
        self.baseline_memory = 0
        
    def start_profiling(self):
        """Start memory profiling with tracemalloc"""
        tracemalloc.start()
        self.baseline_memory = self.process.memory_info().rss / 1024 / 1024
        print(f"🔍 Memory profiling started (baseline: {self.baseline_memory:.1f}MB)")
        
    def take_snapshot(self) -> MemorySnapshot:
        """Take a memory snapshot"""
        # Get current memory info
        memory_info = self.process.memory_info()
        rss_mb = memory_info.rss / 1024 / 1024
        
        # Get tracemalloc snapshot if available
        heap_mb = 0
        top_consumers = []
        
        if tracemalloc.is_tracing():
            snapshot = tracemalloc.take_snapshot()
            heap_mb = sum(stat.size for stat in snapshot.statistics('lineno')) / 1024 / 1024
            
            # Get top 10 memory consumers
            top_stats = snapshot.statistics('lineno')[:10]
            top_consumers = [
                (f"{stat.traceback.format()[-1]}", stat.size / 1024 / 1024)
                for stat in top_stats
            ]
        
        return MemorySnapshot(
            timestamp=time.time(),
            total_mb=rss_mb,
            heap_mb=heap_mb,
            rss_mb=rss_mb,
            top_consumers=top_consumers
        )
    
    def profile_script(self, script_path: str, duration: int = 30) -> List[MemorySnapshot]:
        """Profile a Python script for specified duration"""
        print(f"📊 Profiling {script_path} for {duration} seconds...")
        
        # Check if script exists
        if not os.path.exists(script_path):
            print(f"❌ Script not found: {script_path}")
            return []
            
        self.start_profiling()
        snapshots = []
        
        try:
            # Start the script in background if it's an MCP server
            process = None
            if "server.py" in script_path:
                try:
                    process = subprocess.Popen([
                        sys.executable, script_path
                    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    time.sleep(2)  # Let it initialize
                except Exception as e:
                    print(f"⚠️  Could not start server, profiling current process: {e}")
            
            # Take snapshots every 3 seconds
            start_time = time.time()
            while time.time() - start_time < duration:
                snapshot = self.take_snapshot()
                snapshots.append(snapshot)
                
                # Check memory limit
                if snapshot.total_mb > self.memory_limit:
                    print(f"⚠️  Memory limit exceeded: {snapshot.total_mb:.1f}MB > {self.memory_limit}MB")
                
                print(f"📈 Memory: {snapshot.total_mb:.1f}MB (heap: {snapshot.heap_mb:.1f}MB)")
                time.sleep(3)
                
            if process:
                process.terminate()
                process.wait(timeout=5)
                
        except KeyboardInterrupt:
            print("\n⏹️  Profiling stopped by user")
        finally:
            tracemalloc.stop()
            
        return snapshots
    
    def analyze_snapshots(self, snapshots: List[MemorySnapshot]) -> Dict:
        """Analyze memory snapshots for insights"""
        if not snapshots:
            return {}
            
        max_memory = max(s.total_mb for s in snapshots)
        min_memory = min(s.total_mb for s in snapshots)
        avg_memory = sum(s.total_mb for s in snapshots) / len(snapshots)
        
        # Detect potential leaks (steady growth)
        memory_growth = snapshots[-1].total_mb - snapshots[0].total_mb
        leak_detected = memory_growth > 10  # >10MB growth considered potential leak
        
        # Aggregate top consumers
        consumer_totals = defaultdict(float)
        for snapshot in snapshots:
            for consumer, size_mb in snapshot.top_consumers:
                consumer_totals[consumer] += size_mb
                
        top_overall = sorted(consumer_totals.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'max_memory_mb': max_memory,
            'min_memory_mb': min_memory,
            'avg_memory_mb': avg_memory,
            'memory_growth_mb': memory_growth,
            'leak_detected': leak_detected,
            'top_consumers': top_overall,
            'baseline_mb': self.baseline_memory
        }
    
    def generate_report(self, snapshots: List[MemorySnapshot], analysis: Dict):
        """Generate a visual memory report"""
        print("\n" + "="*60)
        print("📊 MEMORY PROFILE REPORT")
        print("="*60)
        
        if not snapshots:
            print("❌ No data collected")
            return
            
        print(f"🏁 Baseline Memory: {analysis['baseline_mb']:.1f}MB")
        print(f"📊 Peak Memory: {analysis['max_memory_mb']:.1f}MB")
        print(f"📉 Min Memory: {analysis['min_memory_mb']:.1f}MB")
        print(f"📈 Average Memory: {analysis['avg_memory_mb']:.1f}MB")
        print(f"🔺 Memory Growth: {analysis['memory_growth_mb']:.1f}MB")
        
        if analysis['leak_detected']:
            print("🚨 POTENTIAL MEMORY LEAK DETECTED")
        else:
            print("✅ No significant memory leaks detected")
            
        print(f"💾 Memory Limit: {self.memory_limit}MB")
        efficiency = 100 * (1 - analysis['max_memory_mb'] / self.memory_limit)
        print(f"⚡ Efficiency: {efficiency:.1f}% under limit")
        
        print("\n🔥 TOP MEMORY CONSUMERS:")
        for i, (consumer, total_mb) in enumerate(analysis['top_consumers'][:5], 1):
            bar_length = int(20 * total_mb / analysis['max_memory_mb'])
            bar = "█" * bar_length + "░" * (20 - bar_length)
            print(f"{i:2d}. [{bar}] {total_mb:.1f}MB - {consumer[:50]}")
            
        # Simple ASCII chart of memory over time
        print("\n📈 MEMORY USAGE OVER TIME:")
        chart_width = 50
        for i, snapshot in enumerate(snapshots[::max(1, len(snapshots)//20)]):  # Sample points
            filled = int(chart_width * snapshot.total_mb / analysis['max_memory_mb'])
            bar = "█" * filled + "░" * (chart_width - filled)
            elapsed = snapshot.timestamp - snapshots[0].timestamp
            print(f"{elapsed:4.0f}s [{bar}] {snapshot.total_mb:.1f}MB")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Lightweight Memory Profiler for MCP Servers")
    parser.add_argument("--script", help="Python script to profile")
    parser.add_argument("--duration", type=int, default=30, help="Profiling duration in seconds")
    parser.add_argument("--limit", type=int, default=150, help="Memory limit in MB")
    parser.add_argument("--list-servers", action="store_true", help="List available MCP servers")
    
    args = parser.parse_args()
    
    profiler = LightweightMemoryProfiler(args.limit)
    
    if args.list_servers:
        print("🔍 Available MCP servers to profile:")
        servers = [
            "/Users/barton/infinity-topos/palantir-mcp-py/src/palantir_mcp_py/server.py",
            "/Users/barton/infinity-topos/apple-notes-mcp/src/apple_notes_mcp/server.py",
            "/Users/barton/infinity-topos/topos-mcp/src/topos_mcp/server.py",
            "/Users/barton/infinity-topos/prime-mcp-server/src/prime_mcp_server/server.py"
        ]
        for i, server in enumerate(servers, 1):
            if os.path.exists(server):
                print(f"{i}. {server}")
        return
        
    if args.script:
        snapshots = profiler.profile_script(args.script, args.duration)
        analysis = profiler.analyze_snapshots(snapshots)
        profiler.generate_report(snapshots, analysis)
    else:
        # Profile a quick test
        print("🧪 Running quick self-test...")
        snapshots = profiler.profile_script(__file__, 10)
        analysis = profiler.analyze_snapshots(snapshots) 
        profiler.generate_report(snapshots, analysis)

if __name__ == "__main__":
    main()