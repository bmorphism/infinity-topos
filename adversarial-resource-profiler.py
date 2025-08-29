#!/usr/bin/env python3
"""
Adversarial Resource Profiler: Open Game Theory for System Resources
Multi-agent resource competition framework for macOS resource optimization.
"""
import psutil
import time
import threading
import random
import json
import os
from typing import Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from concurrent.futures import ThreadPoolExecutor
import asyncio

class PlayerType(Enum):
    COOPERATIVE = "cooperative"      # Shares resources fairly
    COMPETITIVE = "competitive"      # Maximizes own allocation
    ADVERSARIAL = "adversarial"      # Actively degrades others
    ADAPTIVE = "adaptive"           # Changes strategy based on environment

class ResourceType(Enum):
    MEMORY = "memory"
    CPU = "cpu"
    DISK_IO = "disk_io"
    NETWORK = "network"

@dataclass
class ResourceState:
    total_available: float
    allocated: Dict[str, float]  # player_id -> allocation
    contested: float             # resources being fought over
    efficiency: float           # overall system efficiency (0-1)

@dataclass
class Player:
    id: str
    player_type: PlayerType
    current_allocation: Dict[ResourceType, float]
    strategy_params: Dict[str, float]
    performance_history: List[float]
    
class ResourceGame:
    def __init__(self, memory_limit_mb: int = 8192):
        self.memory_limit = memory_limit_mb
        self.players: Dict[str, Player] = {}
        self.resource_states: Dict[ResourceType, ResourceState] = {}
        self.game_history: List[Dict] = []
        self.running = False
        self.round_number = 0
        
        # Initialize resource states
        self._init_resource_states()
        
    def _init_resource_states(self):
        """Initialize resource state tracking"""
        # Get current system resources
        memory = psutil.virtual_memory()
        cpu_count = psutil.cpu_count()
        
        self.resource_states = {
            ResourceType.MEMORY: ResourceState(
                total_available=memory.total / 1024 / 1024,  # MB
                allocated={},
                contested=0.0,
                efficiency=1.0
            ),
            ResourceType.CPU: ResourceState(
                total_available=cpu_count * 100,  # 100% per core
                allocated={},
                contested=0.0,
                efficiency=1.0
            ),
            ResourceType.DISK_IO: ResourceState(
                total_available=100.0,  # Normalized to 100%
                allocated={},
                contested=0.0,
                efficiency=1.0
            ),
            ResourceType.NETWORK: ResourceState(
                total_available=100.0,  # Normalized to 100%
                allocated={},
                contested=0.0,
                efficiency=1.0
            )
        }
        
    def add_player(self, player_id: str, player_type: PlayerType, 
                   strategy_params: Optional[Dict] = None) -> Player:
        """Add a new player to the resource game"""
        if strategy_params is None:
            strategy_params = self._default_strategy_params(player_type)
            
        player = Player(
            id=player_id,
            player_type=player_type,
            current_allocation={rt: 0.0 for rt in ResourceType},
            strategy_params=strategy_params,
            performance_history=[]
        )
        
        self.players[player_id] = player
        return player
        
    def _default_strategy_params(self, player_type: PlayerType) -> Dict[str, float]:
        """Default strategy parameters for different player types"""
        defaults = {
            PlayerType.COOPERATIVE: {
                "sharing_factor": 0.8,
                "aggression": 0.1,
                "adaptation_rate": 0.3
            },
            PlayerType.COMPETITIVE: {
                "sharing_factor": 0.2,
                "aggression": 0.7,
                "adaptation_rate": 0.5
            },
            PlayerType.ADVERSARIAL: {
                "sharing_factor": 0.0,
                "aggression": 0.9,
                "adaptation_rate": 0.2
            },
            PlayerType.ADAPTIVE: {
                "sharing_factor": 0.5,
                "aggression": 0.4,
                "adaptation_rate": 0.8
            }
        }
        return defaults.get(player_type, defaults[PlayerType.COOPERATIVE])
        
    def _compute_player_strategy(self, player: Player, resource_type: ResourceType) -> float:
        """Compute how much resource a player should request"""
        state = self.resource_states[resource_type]
        available = state.total_available - sum(state.allocated.values())
        
        if player.player_type == PlayerType.COOPERATIVE:
            # Fair share approach
            fair_share = available / max(1, len(self.players))
            return fair_share * (1 + random.uniform(-0.1, 0.1))
            
        elif player.player_type == PlayerType.COMPETITIVE:
            # Try to get more than fair share
            fair_share = available / max(1, len(self.players))
            aggression = player.strategy_params["aggression"]
            return fair_share * (1 + aggression + random.uniform(-0.2, 0.3))
            
        elif player.player_type == PlayerType.ADVERSARIAL:
            # Try to monopolize or waste resources
            return available * random.uniform(0.5, 1.2)
            
        elif player.player_type == PlayerType.ADAPTIVE:
            # Adapt based on current system efficiency
            system_efficiency = sum(rs.efficiency for rs in self.resource_states.values()) / len(self.resource_states)
            if system_efficiency < 0.5:
                # System struggling, be cooperative
                fair_share = available / max(1, len(self.players))
                return fair_share * 0.8
            else:
                # System healthy, be more competitive
                fair_share = available / max(1, len(self.players))
                return fair_share * 1.3
                
        return 0.0
        
    def _allocate_resources(self) -> Dict[str, Dict[ResourceType, float]]:
        """Allocate resources based on player strategies and conflicts"""
        allocations = {}
        
        for resource_type in ResourceType:
            state = self.resource_states[resource_type]
            
            # Get all player requests
            requests = {}
            for player_id, player in self.players.items():
                request = self._compute_player_strategy(player, resource_type)
                requests[player_id] = request
                
            # Resolve conflicts using proportional allocation
            total_requested = sum(requests.values())
            available = state.total_available
            
            if total_requested <= available:
                # No conflict, everyone gets what they want
                for player_id, request in requests.items():
                    if player_id not in allocations:
                        allocations[player_id] = {}
                    allocations[player_id][resource_type] = request
                    
                state.contested = 0.0
                state.efficiency = 1.0
                
            else:
                # Conflict! Proportional allocation
                ratio = available / total_requested
                contested_amount = total_requested - available
                
                for player_id, request in requests.items():
                    allocated = request * ratio
                    if player_id not in allocations:
                        allocations[player_id] = {}
                    allocations[player_id][resource_type] = allocated
                    
                state.contested = contested_amount
                state.efficiency = ratio  # Efficiency decreases with oversubscription
                
            # Update state
            state.allocated = {pid: allocations[pid][resource_type] for pid in allocations}
            
        return allocations
        
    def _measure_system_performance(self) -> Dict[str, float]:
        """Measure actual system performance metrics"""
        # Get real system metrics
        memory = psutil.virtual_memory()
        cpu_percent = psutil.cpu_percent(interval=1)
        
        # Calculate performance metrics
        memory_pressure = memory.percent / 100.0
        cpu_pressure = cpu_percent / 100.0
        
        # Overall system efficiency
        efficiency = 1.0 - max(memory_pressure - 0.7, 0) - max(cpu_pressure - 0.8, 0)
        efficiency = max(0.0, min(1.0, efficiency))
        
        return {
            "memory_pressure": memory_pressure,
            "cpu_pressure": cpu_pressure,
            "system_efficiency": efficiency,
            "memory_available_mb": memory.available / 1024 / 1024,
            "cpu_available_percent": 100.0 - cpu_percent
        }
        
    def simulate_round(self) -> Dict:
        """Simulate one round of the resource game"""
        self.round_number += 1
        
        # Allocate resources based on strategies
        allocations = self._allocate_resources()
        
        # Measure actual system performance
        performance = self._measure_system_performance()
        
        # Update player performance histories
        for player_id, player in self.players.items():
            player_allocation = allocations.get(player_id, {})
            total_allocation = sum(player_allocation.values())
            
            # Performance score based on allocation vs system efficiency
            perf_score = (total_allocation / 1000.0) * performance["system_efficiency"]
            player.performance_history.append(perf_score)
            
            # Keep only recent history
            if len(player.performance_history) > 100:
                player.performance_history = player.performance_history[-50:]
        
        # Record round results
        round_result = {
            "round": self.round_number,
            "allocations": allocations,
            "performance": performance,
            "resource_states": {rt.value: asdict(rs) for rt, rs in self.resource_states.items()},
            "timestamp": time.time()
        }
        
        self.game_history.append(round_result)
        return round_result
        
    def start_adversarial_simulation(self, duration_seconds: int = 60, round_interval: float = 2.0):
        """Start adversarial resource competition simulation"""
        print(f"🎮 Starting adversarial resource game for {duration_seconds}s")
        print(f"👥 Players: {len(self.players)}")
        
        self.running = True
        start_time = time.time()
        
        try:
            while self.running and (time.time() - start_time) < duration_seconds:
                round_result = self.simulate_round()
                self._print_round_summary(round_result)
                time.sleep(round_interval)
                
        except KeyboardInterrupt:
            print("\n⏹️  Game stopped by user")
        finally:
            self.running = False
            
    def _print_round_summary(self, round_result: Dict):
        """Print a summary of the current round"""
        perf = round_result["performance"]
        round_num = round_result["round"]
        
        print(f"\n🎯 Round {round_num}")
        print(f"💾 Memory Pressure: {perf['memory_pressure']:.1%}")
        print(f"🔥 CPU Pressure: {perf['cpu_pressure']:.1%}")
        print(f"⚡ System Efficiency: {perf['system_efficiency']:.1%}")
        
        # Show top performers
        player_scores = {}
        for player_id, player in self.players.items():
            if player.performance_history:
                avg_score = sum(player.performance_history[-5:]) / min(5, len(player.performance_history))
                player_scores[player_id] = avg_score
                
        if player_scores:
            top_player = max(player_scores.items(), key=lambda x: x[1])
            print(f"🏆 Top Performer: {top_player[0]} ({top_player[1]:.3f})")
            
    def generate_final_report(self):
        """Generate comprehensive game analysis report"""
        if not self.game_history:
            print("❌ No game data to analyze")
            return
            
        print("\n" + "="*80)
        print("🎮 ADVERSARIAL RESOURCE GAME ANALYSIS")
        print("="*80)
        
        # Overall statistics
        final_performance = self.game_history[-1]["performance"]
        initial_performance = self.game_history[0]["performance"] 
        
        print(f"🎯 Total Rounds: {len(self.game_history)}")
        print(f"📊 Final System Efficiency: {final_performance['system_efficiency']:.1%}")
        print(f"📈 Efficiency Change: {final_performance['system_efficiency'] - initial_performance['system_efficiency']:.1%}")
        
        # Player analysis
        print(f"\n👥 PLAYER ANALYSIS:")
        for player_id, player in self.players.items():
            if player.performance_history:
                avg_performance = sum(player.performance_history) / len(player.performance_history)
                recent_performance = sum(player.performance_history[-10:]) / min(10, len(player.performance_history))
                
                print(f"🎭 {player_id} ({player.player_type.value})")
                print(f"   📊 Average Performance: {avg_performance:.3f}")
                print(f"   📈 Recent Performance: {recent_performance:.3f}")
                print(f"   🎯 Strategy: aggression={player.strategy_params.get('aggression', 0):.1f}")
                
        # Resource contention analysis
        print(f"\n⚔️  RESOURCE CONTENTION:")
        for resource_type in ResourceType:
            states = [round_data["resource_states"][resource_type.value] 
                     for round_data in self.game_history]
            avg_contested = sum(state["contested"] for state in states) / len(states)
            avg_efficiency = sum(state["efficiency"] for state in states) / len(states)
            
            print(f"🔹 {resource_type.value.upper()}")
            print(f"   ⚔️  Avg Contested: {avg_contested:.1f}")
            print(f"   ⚡ Avg Efficiency: {avg_efficiency:.1%}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Adversarial Resource Profiler")
    parser.add_argument("--duration", type=int, default=60, help="Simulation duration in seconds")
    parser.add_argument("--players", type=int, default=4, help="Number of players")
    parser.add_argument("--memory-limit", type=int, default=8192, help="System memory limit in MB")
    
    args = parser.parse_args()
    
    # Create game instance
    game = ResourceGame(args.memory_limit)
    
    # Add players with different strategies
    player_types = [PlayerType.COOPERATIVE, PlayerType.COMPETITIVE, 
                   PlayerType.ADVERSARIAL, PlayerType.ADAPTIVE]
    
    for i in range(args.players):
        player_type = player_types[i % len(player_types)]
        player_id = f"{player_type.value}_{i//len(player_types) + 1}"
        game.add_player(player_id, player_type)
        
    # Start simulation
    game.start_adversarial_simulation(args.duration)
    
    # Generate final report
    game.generate_final_report()

if __name__ == "__main__":
    main()