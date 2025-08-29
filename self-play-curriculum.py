#!/usr/bin/env python3
"""
Self-Play Curriculum for Resource-Constrained Development
A progressive training system that optimizes development practices for limited macOS resources.
"""
import os
import json
import time
import psutil
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

class ResourceLevel(Enum):
    MINIMAL = "minimal"     # <2GB RAM, <50% CPU
    MODERATE = "moderate"   # 2-4GB RAM, 50-80% CPU  
    INTENSIVE = "intensive" # >4GB RAM, >80% CPU

class SkillLevel(Enum):
    NOVICE = "novice"
    INTERMEDIATE = "intermediate" 
    ADVANCED = "advanced"

@dataclass
class Exercise:
    name: str
    description: str
    resource_level: ResourceLevel
    skill_level: SkillLevel
    time_minutes: int
    success_criteria: List[str]
    memory_limit_mb: int
    cpu_limit_percent: int
    
@dataclass
class CurriculumState:
    current_stage: int
    completed_exercises: List[str]
    resource_budget: Dict[str, float]  # memory_mb, cpu_percent
    performance_history: List[Dict]
    adaptation_level: float  # 0.0-1.0, how well we're adapting to constraints

class ResourceCurriculum:
    def __init__(self, initial_budget: Dict[str, float]):
        self.budget = initial_budget
        self.exercises = self._init_exercises()
        self.state = CurriculumState(
            current_stage=0,
            completed_exercises=[],
            resource_budget=initial_budget,
            performance_history=[],
            adaptation_level=0.0
        )
    
    def _init_exercises(self) -> List[Exercise]:
        return [
            # Stage 1: Awareness & Monitoring
            Exercise(
                "resource-monitor",
                "Implement lightweight system monitoring that tracks memory/CPU usage",
                ResourceLevel.MINIMAL,
                SkillLevel.NOVICE,
                15,
                ["Monitor shows current usage", "Memory tracking accurate", "CPU tracking accurate"],
                100,  # 100MB limit
                10    # 10% CPU limit
            ),
            
            Exercise(
                "memory-profiler",
                "Build a simple memory profiler for your Python projects",
                ResourceLevel.MINIMAL,
                SkillLevel.NOVICE,
                20,
                ["Profiles heap usage", "Identifies memory leaks", "Reports top consumers"],
                150,
                15
            ),
            
            # Stage 2: Efficient Data Structures
            Exercise(
                "lazy-loading",
                "Implement lazy loading for your MCP server data structures",
                ResourceLevel.MODERATE,
                SkillLevel.INTERMEDIATE,
                30,
                ["Only loads data when accessed", "Reduces initial memory footprint", "Maintains performance"],
                200,
                20
            ),
            
            Exercise(
                "streaming-parser",
                "Create streaming JSON parser for large data files",
                ResourceLevel.MODERATE,
                SkillLevel.INTERMEDIATE,
                25,
                ["Parses without loading full file", "Constant memory usage", "Handles 100MB+ files"],
                300,
                25
            ),
            
            # Stage 3: Async & Concurrency
            Exercise(
                "async-optimization",
                "Optimize your Node.js MCP servers with proper async patterns",
                ResourceLevel.MODERATE,
                SkillLevel.INTERMEDIATE,
                35,
                ["Uses async/await properly", "Avoids blocking operations", "Handles backpressure"],
                400,
                30
            ),
            
            Exercise(
                "worker-pools",
                "Implement worker pools for CPU-intensive tasks",
                ResourceLevel.INTENSIVE,
                SkillLevel.ADVANCED,
                45,
                ["Distributes work across cores", "Limits concurrent workers", "Graceful degradation"],
                800,
                60
            ),
            
            # Stage 4: Caching Strategies
            Exercise(
                "intelligent-cache",
                "Build an LRU cache with memory-aware eviction",
                ResourceLevel.MODERATE,
                SkillLevel.INTERMEDIATE,
                30,
                ["Monitors system memory", "Evicts based on pressure", "Maintains hit ratio >70%"],
                250,
                20
            ),
            
            Exercise(
                "disk-cache",
                "Implement disk-based cache with compression",
                ResourceLevel.MINIMAL,
                SkillLevel.ADVANCED,
                40,
                ["Compresses cached data", "Fast disk I/O", "Graceful fallback"],
                100,
                15
            ),
            
            # Stage 5: Process Management
            Exercise(
                "resource-governor",
                "Create a resource governor that enforces limits",
                ResourceLevel.INTENSIVE,
                SkillLevel.ADVANCED,
                50,
                ["Monitors all child processes", "Enforces memory limits", "Graceful process termination"],
                500,
                40
            ),
            
            Exercise(
                "adaptive-scheduling",
                "Build adaptive scheduler based on system load",
                ResourceLevel.INTENSIVE,
                SkillLevel.ADVANCED,
                60,
                ["Adjusts task priority", "Responds to system pressure", "Maintains responsiveness"],
                600,
                50
            )
        ]
    
    def get_current_resources(self) -> Dict[str, float]:
        """Get current system resource usage"""
        memory = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=1)
        return {
            "memory_used_mb": memory.used / 1024 / 1024,
            "memory_percent": memory.percent,
            "cpu_percent": cpu,
            "available_memory_mb": memory.available / 1024 / 1024
        }
    
    def assess_capability(self) -> ResourceLevel:
        """Assess current system capability"""
        resources = self.get_current_resources()
        available_mb = resources["available_memory_mb"]
        cpu_percent = resources["cpu_percent"]
        
        if available_mb < 1000 or cpu_percent > 80:
            return ResourceLevel.MINIMAL
        elif available_mb < 2000 or cpu_percent > 60:
            return ResourceLevel.MODERATE
        else:
            return ResourceLevel.INTENSIVE
    
    def get_next_exercise(self) -> Optional[Exercise]:
        """Get next appropriate exercise based on current state and resources"""
        current_level = self.assess_capability()
        
        # Filter exercises by resource capability and not completed
        available = [
            ex for ex in self.exercises 
            if ex.name not in self.state.completed_exercises
            and self._can_run_exercise(ex, current_level)
        ]
        
        if not available:
            return None
            
        # Return earliest stage exercise we can handle
        return min(available, key=lambda x: self.exercises.index(x))
    
    def _can_run_exercise(self, exercise: Exercise, current_level: ResourceLevel) -> bool:
        """Check if we can run this exercise given current resources"""
        resources = self.get_current_resources()
        
        # Check memory constraint
        if resources["available_memory_mb"] < exercise.memory_limit_mb * 1.5:  # 50% buffer
            return False
            
        # Check CPU constraint (if already high load, avoid intensive tasks)
        if resources["cpu_percent"] > 70 and exercise.resource_level == ResourceLevel.INTENSIVE:
            return False
            
        return True
    
    def start_exercise(self, exercise: Exercise) -> Dict:
        """Start an exercise and return setup instructions"""
        start_time = time.time()
        resources_before = self.get_current_resources()
        
        setup = {
            "exercise": exercise.name,
            "description": exercise.description,
            "time_limit_minutes": exercise.time_minutes,
            "memory_limit_mb": exercise.memory_limit_mb,
            "cpu_limit_percent": exercise.cpu_limit_percent,
            "success_criteria": exercise.success_criteria,
            "resources_before": resources_before,
            "start_time": start_time,
            "instructions": self._get_exercise_instructions(exercise)
        }
        
        return setup
    
    def complete_exercise(self, exercise_name: str, success: bool, metrics: Dict) -> None:
        """Mark exercise as completed and update adaptation"""
        if exercise_name not in self.state.completed_exercises:
            self.state.completed_exercises.append(exercise_name)
        
        # Update performance history
        self.state.performance_history.append({
            "exercise": exercise_name,
            "success": success,
            "timestamp": time.time(),
            "metrics": metrics
        })
        
        # Update adaptation level
        if success:
            self.state.adaptation_level = min(1.0, self.state.adaptation_level + 0.1)
        else:
            self.state.adaptation_level = max(0.0, self.state.adaptation_level - 0.05)
    
    def _get_exercise_instructions(self, exercise: Exercise) -> List[str]:
        """Get specific implementation instructions for each exercise"""
        instructions_map = {
            "resource-monitor": [
                "Use psutil library for system metrics",
                "Create a lightweight dashboard (CLI or simple web)",
                "Update metrics every 5 seconds",
                "Stay under 100MB memory usage",
                "Use asyncio for non-blocking updates"
            ],
            "memory-profiler": [
                "Use memory_profiler or tracemalloc",
                "Profile existing MCP server startup",
                "Identify top 10 memory consumers",
                "Create visual report of memory usage over time",
                "Optimize one memory hotspot"
            ],
            "lazy-loading": [
                "Identify heavy data structures in MCP servers",
                "Implement __getattr__ or property-based lazy loading",
                "Add memory usage before/after metrics",
                "Ensure functionality remains identical",
                "Test with large datasets"
            ],
            "streaming-parser": [
                "Use ijson or similar streaming JSON library",
                "Test with your twitter-accounts.json file",
                "Process file without loading into memory",
                "Implement progress reporting",
                "Handle malformed JSON gracefully"
            ],
            "async-optimization": [
                "Audit existing Node.js MCP servers for blocking calls",
                "Replace synchronous I/O with async alternatives",
                "Add proper error handling for async operations",
                "Use Promise.all for parallel operations",
                "Monitor performance improvements"
            ],
            "worker-pools": [
                "Use Python multiprocessing or Node.js worker_threads",
                "Create pool of 2-4 worker processes",
                "Implement task queue with priority",
                "Add resource monitoring for workers",
                "Handle worker failures gracefully"
            ],
            "intelligent-cache": [
                "Implement LRU cache with configurable size",
                "Monitor system memory pressure",
                "Evict cache entries when memory is low",
                "Track cache hit/miss ratios",
                "Add cache size monitoring"
            ],
            "disk-cache": [
                "Use gzip or lz4 compression for cached data",
                "Store cache in user's temp directory",
                "Implement cache expiration policies",
                "Handle disk space constraints",
                "Async cache operations to avoid blocking"
            ],
            "resource-governor": [
                "Monitor child processes with psutil",
                "Set memory limits using resource module",
                "Implement graceful process termination",
                "Log resource violations",
                "Provide process restart capability"
            ],
            "adaptive-scheduling": [
                "Create priority queue for tasks",
                "Monitor system load continuously",
                "Adjust task scheduling based on load",
                "Implement backpressure mechanisms",
                "Provide manual override controls"
            ]
        }
        return instructions_map.get(exercise.name, ["No specific instructions available"])
    
    def get_progress_report(self) -> Dict:
        """Generate progress report"""
        total_exercises = len(self.exercises)
        completed = len(self.state.completed_exercises)
        current_resources = self.get_current_resources()
        
        return {
            "progress": f"{completed}/{total_exercises} exercises completed",
            "adaptation_level": f"{self.state.adaptation_level:.1%}",
            "current_resources": current_resources,
            "recent_performance": self.state.performance_history[-5:] if self.state.performance_history else [],
            "next_recommended": self.get_next_exercise().name if self.get_next_exercise() else "All exercises completed!"
        }
    
    def save_state(self, path: str):
        """Save curriculum state to file"""
        with open(path, 'w') as f:
            json.dump(asdict(self.state), f, indent=2)
    
    def load_state(self, path: str):
        """Load curriculum state from file"""
        if os.path.exists(path):
            with open(path, 'r') as f:
                state_dict = json.load(f)
                self.state = CurriculumState(**state_dict)

def main():
    """CLI interface for the self-play curriculum"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Resource-Constrained Development Curriculum")
    parser.add_argument("--state-file", default="curriculum_state.json", help="State file path")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Status command
    subparsers.add_parser("status", help="Show current status and next exercise")
    
    # Start command
    start_parser = subparsers.add_parser("start", help="Start next exercise")
    start_parser.add_argument("--exercise", help="Specific exercise to start")
    
    # Complete command  
    complete_parser = subparsers.add_parser("complete", help="Mark exercise as completed")
    complete_parser.add_argument("exercise", help="Exercise name")
    complete_parser.add_argument("--success", action="store_true", help="Exercise was successful")
    complete_parser.add_argument("--metrics", help="JSON metrics from exercise")
    
    # Reset command
    subparsers.add_parser("reset", help="Reset curriculum state")
    
    args = parser.parse_args()
    
    # Initialize curriculum with current system constraints
    initial_budget = {
        "memory_mb": 1500,  # Conservative for 8GB system
        "cpu_percent": 30   # Leave headroom for system
    }
    
    curriculum = ResourceCurriculum(initial_budget)
    curriculum.load_state(args.state_file)
    
    if args.command == "status":
        report = curriculum.get_progress_report()
        print(f"📊 Curriculum Progress: {report['progress']}")
        print(f"🎯 Adaptation Level: {report['adaptation_level']}")
        print(f"💻 Current Resources: {report['current_resources']['memory_percent']:.1f}% memory, {report['current_resources']['cpu_percent']:.1f}% CPU")
        print(f"➡️  Next Recommended: {report['next_recommended']}")
        
    elif args.command == "start":
        if args.exercise:
            # Find specific exercise
            exercise = next((ex for ex in curriculum.exercises if ex.name == args.exercise), None)
            if not exercise:
                print(f"❌ Exercise '{args.exercise}' not found")
                return
        else:
            exercise = curriculum.get_next_exercise()
            
        if not exercise:
            print("🎉 No more exercises available! Curriculum complete.")
            return
            
        setup = curriculum.start_exercise(exercise)
        print(f"🚀 Starting: {setup['exercise']}")
        print(f"📝 Description: {setup['description']}")
        print(f"⏱️  Time Limit: {setup['time_limit_minutes']} minutes")
        print(f"💾 Memory Limit: {setup['memory_limit_mb']} MB")
        print(f"🔥 CPU Limit: {setup['cpu_limit_percent']}%")
        print("\n✅ Success Criteria:")
        for criteria in setup['success_criteria']:
            print(f"  • {criteria}")
        print("\n📋 Instructions:")
        for instruction in setup['instructions']:
            print(f"  • {instruction}")
            
    elif args.command == "complete":
        metrics = json.loads(args.metrics) if args.metrics else {}
        curriculum.complete_exercise(args.exercise, args.success, metrics)
        curriculum.save_state(args.state_file)
        print(f"✅ Marked '{args.exercise}' as {'completed' if args.success else 'attempted'}")
        
    elif args.command == "reset":
        curriculum.state = CurriculumState(
            current_stage=0,
            completed_exercises=[],
            resource_budget=initial_budget,
            performance_history=[],
            adaptation_level=0.0
        )
        curriculum.save_state(args.state_file)
        print("🔄 Curriculum state reset")
    
    # Always save state
    curriculum.save_state(args.state_file)

if __name__ == "__main__":
    main()