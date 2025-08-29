#!/usr/bin/env python3
"""
Bose-Einstein Condensate Voice Metrics
Mapping quantum mechanical properties to audio synthesis parameters
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import math

class BECPhase(Enum):
    """Phases of matter in BEC transition"""
    THERMAL = "thermal"  # Above critical temperature
    CRITICAL = "critical"  # At transition point
    CONDENSED = "condensed"  # Below critical temperature
    SUPERFLUID = "superfluid"  # Quantum coherent state
    VORTEX = "vortex"  # Rotating condensate with quantized vortices

@dataclass
class BECVoiceMetrics:
    """
    Voice metrics derived from Bose-Einstein condensate properties
    """
    
    # Quantum Properties
    coherence_length: float  # ξ = ℏ/√(2m*n*g) - maps to voice stability
    healing_length: float  # Distance over which perturbations heal
    condensate_fraction: float  # N₀/N - percentage in ground state
    temperature_ratio: float  # T/Tc - relative to critical temperature
    chemical_potential: float  # μ - energy cost to add particle
    
    # Wave Function Properties
    order_parameter: complex  # Ψ = √n * e^(iφ) - amplitude and phase
    phase_coherence: float  # Long-range order strength
    density_fluctuations: float  # δn/n - local density variations
    
    # Collective Excitations
    phonon_velocity: float  # Speed of sound in condensate
    roton_gap: float  # Energy gap for roton excitations
    breathing_mode: float  # Collective oscillation frequency
    
    # Topological Features
    vortex_density: int  # Number of quantized vortices
    vortex_circulation: float  # Quantized angular momentum
    soliton_velocity: float  # Dark/bright soliton propagation
    
    def to_voice_parameters(self) -> Dict[str, float]:
        """
        Map BEC metrics to ElevenLabs voice synthesis parameters
        """
        return {
            # Coherence maps to voice stability (0-1)
            "stability": self._map_coherence_to_stability(),
            
            # Temperature ratio maps to emotional intensity/style
            "style": self._map_temperature_to_style(),
            
            # Condensate fraction maps to voice clarity/similarity
            "similarity_boost": self._map_condensate_fraction(),
            
            # Phonon velocity maps to speech speed
            "speed": self._map_phonon_to_speed(),
            
            # Phase coherence maps to voice consistency
            "voice_coherence": self.phase_coherence,
            
            # Density fluctuations map to voice texture
            "texture_variation": self.density_fluctuations
        }
    
    def _map_coherence_to_stability(self) -> float:
        """Map coherence length to voice stability (0-1)"""
        # Longer coherence = more stable voice
        # Normalize coherence length (in units of healing length)
        normalized = min(self.coherence_length / self.healing_length, 2.0)
        return normalized / 2.0  # Map to 0-1 range
    
    def _map_temperature_to_style(self) -> float:
        """Map temperature ratio to voice style/expressiveness"""
        # T/Tc < 1: condensed (more controlled)
        # T/Tc > 1: thermal (more expressive)
        if self.temperature_ratio < 0.5:
            return 0.2  # Very controlled, minimal expression
        elif self.temperature_ratio < 1.0:
            return 0.4 + 0.3 * (1.0 - self.temperature_ratio)
        else:
            # Above critical temperature - more expressive
            return min(0.7 + 0.3 * (self.temperature_ratio - 1.0), 1.0)
    
    def _map_condensate_fraction(self) -> float:
        """Map condensate fraction to voice similarity/clarity"""
        # Higher fraction = clearer, more defined voice
        return 0.5 + 0.5 * self.condensate_fraction
    
    def _map_phonon_to_speed(self) -> float:
        """Map phonon velocity to speech speed"""
        # Normalize phonon velocity (typical range 0.1-10 mm/s in real BEC)
        # Map to ElevenLabs speed range (0.7-1.2)
        normalized_velocity = self.phonon_velocity / 5.0  # Assuming 5 mm/s as median
        return np.clip(0.7 + 0.5 * normalized_velocity, 0.7, 1.2)

class BECVoiceSynthesizer:
    """
    Synthesize voice characteristics based on BEC quantum states
    """
    
    def __init__(self):
        self.hbar = 1.054571817e-34  # Reduced Planck constant
        self.kb = 1.380649e-23  # Boltzmann constant
        
    def generate_bec_voice_script(self, phase: BECPhase) -> str:
        """
        Generate voice synthesis script based on BEC phase
        """
        scripts = {
            BECPhase.THERMAL: self._thermal_voice(),
            BECPhase.CRITICAL: self._critical_voice(),
            BECPhase.CONDENSED: self._condensed_voice(),
            BECPhase.SUPERFLUID: self._superfluid_voice(),
            BECPhase.VORTEX: self._vortex_voice()
        }
        return scripts[phase]
    
    def _thermal_voice(self) -> str:
        """Above critical temperature - chaotic, energetic"""
        return """
        [excited] The atoms dance chaotically! [fast] Thermal motion dominates everything!
        [confused] No coherence... [scattered] just random collisions everywhere!
        [energetic] Maxwell-Boltzmann statistics rule this domain!
        [chaotic] Temperature exceeds the critical point!
        """
    
    def _critical_voice(self) -> str:
        """At phase transition - fluctuating, uncertain"""
        return """
        [mysterious] We approach the critical temperature... [pause]
        [whispers] Something profound is about to happen... [fluctuating]
        [uncertain] The system hovers between order and chaos...
        [dramatic] Lambda point approaching! [pause]
        [transforming] Watch as quantum mechanics takes over...
        """
    
    def _condensed_voice(self) -> str:
        """Below Tc - coherent, unified"""
        return """
        [calm] All atoms sing in perfect harmony... [synchronized]
        [clear] A single quantum wavefunction emerges... [coherent]
        [unified] Macroscopic quantum coherence achieved!
        [peaceful] The ground state dominates... [stable]
        [whispers] We have reached the fifth state of matter...
        """
    
    def _superfluid_voice(self) -> str:
        """Superfluid state - flowing, frictionless"""
        return """
        [flowing] Viscosity vanishes completely... [smooth]
        [ethereal] The condensate flows without resistance...
        [continuous] Perpetual motion becomes reality! [amazed]
        [whispers] Quantum mechanics on a macroscopic scale...
        [fluid] Watch it climb the walls, defying gravity itself!
        """
    
    def _vortex_voice(self) -> str:
        """Rotating BEC - swirling, quantized"""
        return """
        [swirling] Quantized vortices appear! [rotating]
        [dramatic] Angular momentum in discrete units!
        [spinning] The condensate rotates as one... [synchronized]
        [intense] Vortex lattices form perfect arrays!
        [whispers] Circulation quantized in units of h/m...
        """

class QuantumVoiceMapper:
    """
    Map quantum mechanical observables to voice characteristics
    """
    
    def __init__(self):
        self.voice_dimensions = {
            "coherence": "stability",
            "entanglement": "harmony",
            "superposition": "layering",
            "tunneling": "transitions",
            "decoherence": "degradation"
        }
    
    def map_wavefunction_to_voice(self, psi: np.ndarray) -> Dict[str, float]:
        """
        Map quantum wavefunction to voice parameters
        
        |Ψ⟩ = Σᵢ αᵢ|i⟩ where Σᵢ|αᵢ|² = 1
        """
        # Calculate wavefunction properties
        amplitude = np.abs(psi)
        phase = np.angle(psi)
        
        # Coherence from phase correlation
        phase_coherence = 1.0 - np.std(phase) / np.pi
        
        # Purity from amplitude distribution
        purity = np.sum(amplitude**4) / (np.sum(amplitude**2)**2)
        
        # Entanglement entropy
        entropy = -np.sum(amplitude**2 * np.log(amplitude**2 + 1e-10))
        
        return {
            "stability": phase_coherence,
            "style": 0.3 + 0.4 * (1 - purity),  # Less pure = more expressive
            "similarity_boost": purity,
            "emotional_complexity": min(entropy / 2.0, 1.0)
        }
    
    def generate_quantum_voice_tags(self, state: str) -> List[str]:
        """
        Generate audio tags based on quantum state
        """
        tags = {
            "ground": ["calm", "stable", "peaceful"],
            "excited": ["energetic", "vibrating", "oscillating"],
            "superposition": ["layered", "uncertain", "fluctuating"],
            "entangled": ["synchronized", "connected", "harmonious"],
            "decoherent": ["dissolving", "scattering", "fading"]
        }
        return tags.get(state, ["neutral"])

class BECSonification:
    """
    Sonification of BEC dynamics
    """
    
    def __init__(self):
        self.sample_rate = 44100  # Hz
        self.base_frequency = 440  # A4
        
    def density_to_pitch(self, density: float, max_density: float) -> float:
        """
        Map condensate density to pitch
        Higher density = lower pitch (like organ pipes)
        """
        # Use inverse relationship - denser condensate = lower frequency
        density_ratio = density / max_density
        # Map to musical range (2 octaves around A4)
        return self.base_frequency * (2 ** (1 - 2 * density_ratio))
    
    def coherence_to_timbre(self, coherence: float) -> Dict[str, float]:
        """
        Map phase coherence to timbre/harmonics
        High coherence = pure tone, low coherence = rich harmonics
        """
        return {
            "fundamental": 1.0,
            "2nd_harmonic": (1 - coherence) * 0.5,
            "3rd_harmonic": (1 - coherence) * 0.3,
            "4th_harmonic": (1 - coherence) * 0.2,
            "noise": (1 - coherence) * 0.1
        }
    
    def vortex_to_rhythm(self, vortex_count: int) -> Dict[str, any]:
        """
        Map vortex structures to rhythmic patterns
        """
        if vortex_count == 0:
            return {"pattern": "sustained", "tempo": 60}
        elif vortex_count < 5:
            return {"pattern": "pulsing", "tempo": 60 + vortex_count * 20}
        else:
            return {"pattern": "turbulent", "tempo": 160}
    
    def generate_bec_soundscape(self, metrics: BECVoiceMetrics) -> str:
        """
        Generate a description of BEC soundscape
        """
        pitch = self.density_to_pitch(
            metrics.condensate_fraction, 
            1.0
        )
        
        timbre = self.coherence_to_timbre(metrics.phase_coherence)
        rhythm = self.vortex_to_rhythm(metrics.vortex_density)
        
        return f"""
        Fundamental frequency: {pitch:.1f} Hz
        Timbre complexity: {1 - metrics.phase_coherence:.2%} harmonic content
        Rhythmic pattern: {rhythm['pattern']} at {rhythm['tempo']} BPM
        Spatial modulation: {metrics.vortex_circulation:.2f} Hz rotation
        Amplitude envelope: {metrics.breathing_mode:.2f} Hz breathing
        """

# Example usage
if __name__ == "__main__":
    # Create BEC metrics for different phases
    phases = {
        "thermal": BECVoiceMetrics(
            coherence_length=0.1,
            healing_length=1.0,
            condensate_fraction=0.0,
            temperature_ratio=1.5,
            chemical_potential=2.0,
            order_parameter=complex(0.1, 0.1),
            phase_coherence=0.1,
            density_fluctuations=0.8,
            phonon_velocity=0.5,
            roton_gap=0.0,
            breathing_mode=10.0,
            vortex_density=0,
            vortex_circulation=0.0,
            soliton_velocity=0.0
        ),
        "condensed": BECVoiceMetrics(
            coherence_length=10.0,
            healing_length=1.0,
            condensate_fraction=0.95,
            temperature_ratio=0.3,
            chemical_potential=0.5,
            order_parameter=complex(0.95, 0.05),
            phase_coherence=0.9,
            density_fluctuations=0.1,
            phonon_velocity=5.0,
            roton_gap=1.0,
            breathing_mode=1.0,
            vortex_density=0,
            vortex_circulation=0.0,
            soliton_velocity=2.0
        )
    }
    
    synthesizer = BECVoiceSynthesizer()
    sonifier = BECSonification()
    
    for phase_name, metrics in phases.items():
        print(f"\n=== {phase_name.upper()} PHASE ===")
        print("\nVoice Parameters:")
        voice_params = metrics.to_voice_parameters()
        for param, value in voice_params.items():
            print(f"  {param}: {value:.3f}")
        
        print("\nSoundscape:")
        print(sonifier.generate_bec_soundscape(metrics))