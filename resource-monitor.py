#!/usr/bin/env python3
"""
Lightweight Resource Monitor - First Exercise
Stay under 100MB memory, 10% CPU usage
"""
import asyncio
import psutil
import time
import os
from datetime import datetime
from collections import deque
from typing import Dict, List

class LightweightMonitor:
    def __init__(self, history_size: int = 12):  # 1 minute of history at 5s intervals
        self.history_size = history_size
        self.memory_history = deque(maxlen=history_size)
        self.cpu_history = deque(maxlen=history_size)
        self.start_time = time.time()
        self.update_count = 0
        
    def get_current_metrics(self) -> Dict:
        """Get current system metrics efficiently"""
        # Get memory info
        mem = psutil.virtual_memory()
        
        # Get CPU (non-blocking, use cached value)
        cpu_percent = psutil.cpu_percent()
        
        # Get our own process memory usage
        process = psutil.Process()
        own_memory_mb = process.memory_info().rss / 1024 / 1024
        
        metrics = {
            'timestamp': time.time(),
            'memory_percent': mem.percent,
            'memory_used_gb': mem.used / (1024**3),
            'memory_available_gb': mem.available / (1024**3),
            'cpu_percent': cpu_percent,
            'own_memory_mb': own_memory_mb,
            'uptime_seconds': time.time() - self.start_time
        }
        
        return metrics
    
    def update_history(self, metrics: Dict):
        """Update historical data"""
        self.memory_history.append(metrics['memory_percent'])
        self.cpu_history.append(metrics['cpu_percent'])
        self.update_count += 1
    
    def format_bar(self, value: float, width: int = 20) -> str:
        """Create a simple ASCII progress bar"""
        filled = int(value * width / 100)
        bar = '█' * filled + '░' * (width - filled)
        return f"{bar} {value:5.1f}%"
    
    def format_trend(self, history: deque) -> str:
        """Show trend with simple arrows"""
        if len(history) < 2:
            return "→"
        
        recent = sum(list(history)[-3:]) / min(3, len(history))
        older = sum(list(history)[:-3]) / max(1, len(history) - 3)
        
        if recent > older + 2:
            return "↗"
        elif recent < older - 2:
            return "↘" 
        else:
            return "→"
    
    def display_metrics(self, metrics: Dict):
        """Display metrics in a compact format"""
        # Clear screen efficiently
        os.system('clear' if os.name == 'posix' else 'cls')
        
        # Header
        print("🖥️  Lightweight Resource Monitor")
        print("=" * 50)
        print(f"⏱️  Runtime: {metrics['uptime_seconds']:.0f}s | Updates: {self.update_count}")
        print(f"📊 Own Memory: {metrics['own_memory_mb']:.1f} MB")
        print()
        
        # Memory section
        mem_trend = self.format_trend(self.memory_history)
        mem_bar = self.format_bar(metrics['memory_percent'])
        print(f"💾 Memory {mem_trend}")
        print(f"   {mem_bar}")
        print(f"   Used: {metrics['memory_used_gb']:.1f}GB | Available: {metrics['memory_available_gb']:.1f}GB")
        print()
        
        # CPU section
        cpu_trend = self.format_trend(self.cpu_history)
        cpu_bar = self.format_bar(metrics['cpu_percent'])
        print(f"🔥 CPU {cpu_trend}")
        print(f"   {cpu_bar}")
        print()
        
        # Mini history graph (last 12 data points)
        if len(self.memory_history) > 1:
            print("📈 History (Memory %, CPU %):")
            mem_points = list(self.memory_history)[-12:]
            cpu_points = list(self.cpu_history)[-12:]
            
            # Simple sparkline-like display
            mem_line = ""
            cpu_line = ""
            for i in range(len(mem_points)):
                mem_char = "█" if mem_points[i] > 70 else "▓" if mem_points[i] > 50 else "░"
                cpu_char = "█" if cpu_points[i] > 70 else "▓" if cpu_points[i] > 50 else "░"
                mem_line += mem_char
                cpu_line += cpu_char
            
            print(f"   MEM: {mem_line}")
            print(f"   CPU: {cpu_line}")
        
        print()
        print("Press Ctrl+C to stop...")
        
        # Performance check
        if metrics['own_memory_mb'] > 100:
            print("⚠️  WARNING: Monitor using >100MB memory!")
        
        if metrics['cpu_percent'] > 20:  # If our monitoring is causing high CPU
            print("⚠️  WARNING: System CPU high - monitor may be contributing!")
    
    async def run(self):
        """Main monitoring loop"""
        print("Starting lightweight resource monitor...")
        print("Target: <100MB memory, <10% CPU impact")
        print()
        
        try:
            while True:
                # Get metrics
                metrics = self.get_current_metrics()
                
                # Update history
                self.update_history(metrics)
                
                # Display
                self.display_metrics(metrics)
                
                # Wait 5 seconds
                await asyncio.sleep(5)
                
        except KeyboardInterrupt:
            print("\n🛑 Monitor stopped")
            
            # Final report
            final_metrics = self.get_current_metrics()
            print(f"\n📊 Final Report:")
            print(f"   Runtime: {final_metrics['uptime_seconds']:.0f} seconds")
            print(f"   Updates: {self.update_count}")
            print(f"   Peak Memory: {final_metrics['own_memory_mb']:.1f} MB")
            print(f"   Memory Target: {'✅ PASS' if final_metrics['own_memory_mb'] <= 100 else '❌ FAIL'}")
            print(f"   Efficiency: {'✅ PASS' if final_metrics['own_memory_mb'] <= 50 else '⚠️  OK' if final_metrics['own_memory_mb'] <= 100 else '❌ FAIL'}")

def main():
    """Entry point"""
    monitor = LightweightMonitor()
    
    # Run the async monitor
    try:
        asyncio.run(monitor.run())
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()