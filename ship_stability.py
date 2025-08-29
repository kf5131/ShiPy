"""
Custom Ship Stability Calculations Module

This module provides fundamental ship stability calculations including:
- Metacentric height (GM)
- Center of gravity (KG)
- Buoyancy calculations
- Stability curves
- Righting arm calculations
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, List, Optional
from dataclasses import dataclass


@dataclass
class ShipGeometry:
    """Ship geometric properties for stability calculations"""
    length: float  # Length overall (m)
    beam: float    # Beam (m)
    draft: float   # Draft (m)
    depth: float   # Depth (m)
    displacement: float  # Displacement (tonnes)
    block_coefficient: float  # Block coefficient
    waterplane_coefficient: float  # Waterplane coefficient


@dataclass
class StabilityData:
    """Stability calculation results"""
    GM: float  # Metacentric height (m)
    KG: float  # Center of gravity above keel (m)
    KB: float  # Center of buoyancy above keel (m)
    KM: float  # Metacenter above keel (m)
    righting_arm: float  # Righting arm at current angle (m)


class ShipStability:
    """Main class for ship stability calculations"""
    
    def __init__(self, geometry: ShipGeometry):
        self.geometry = geometry
        self.gravity = 9.81  # m/s²
        
    def calculate_volume_displacement(self) -> float:
        """Calculate underwater volume from displacement"""
        # Volume = Displacement / (density * gravity)
        # Seawater density ≈ 1025 kg/m³
        seawater_density = 1025  # kg/m³
        volume = self.geometry.displacement * 1000 / seawater_density  # m³
        return volume
    
    def calculate_waterplane_area(self) -> float:
        """Calculate waterplane area"""
        area = (self.geometry.length * self.geometry.beam * 
                self.geometry.waterplane_coefficient)
        return area
    
    def calculate_KB(self) -> float:
        """Calculate center of buoyancy above keel"""
        # Simplified calculation - KB ≈ draft/2 for box-shaped vessels
        # More accurate: KB = draft * (0.5 + 0.1 * block_coefficient)
        KB = self.geometry.draft * (0.5 + 0.1 * self.geometry.block_coefficient)
        return KB
    
    def calculate_BM(self) -> float:
        """Calculate distance from center of buoyancy to metacenter"""
        # BM = I / V where I is moment of inertia, V is volume
        # For rectangular waterplane: I = L * B³ / 12
        I = (self.geometry.length * self.geometry.beam**3) / 12
        V = self.calculate_volume_displacement()
        BM = I / V
        return BM
    
    def calculate_KM(self, KG: float) -> float:
        """Calculate metacenter height above keel"""
        KB = self.calculate_KB()
        BM = self.calculate_BM()
        KM = KB + BM
        return KM
    
    def calculate_GM(self, KG: float) -> float:
        """Calculate metacentric height"""
        KM = self.calculate_KM(KG)
        GM = KM - KG
        return GM
    
    def calculate_righting_arm(self, heel_angle: float, KG: float) -> float:
        """Calculate righting arm at given heel angle (degrees)"""
        # Convert to radians
        angle_rad = np.radians(heel_angle)
        
        # Simplified righting arm calculation
        # GZ = GM * sin(angle) - GG' * cos(angle)
        # Where GG' is the shift in center of gravity
        
        GM = self.calculate_GM(KG)
        GZ = GM * np.sin(angle_rad)
        
        # For small angles (< 15°), GZ ≈ GM * sin(angle)
        # For larger angles, need more complex calculations
        
        return GZ
    
    def generate_stability_curve(self, KG: float, max_angle: float = 90, 
                                step: float = 5) -> Tuple[List[float], List[float]]:
        """Generate stability curve (righting arm vs heel angle)"""
        angles = np.arange(0, max_angle + step, step)
        righting_arms = []
        
        for angle in angles:
            GZ = self.calculate_righting_arm(angle, KG)
            righting_arms.append(GZ)
            
        return angles.tolist(), righting_arms
    
    def plot_stability_curve(self, KG: float, max_angle: float = 90):
        """Plot the stability curve"""
        angles, righting_arms = self.generate_stability_curve(KG, max_angle)
        
        plt.figure(figsize=(10, 6))
        plt.plot(angles, righting_arms, 'b-', linewidth=2, label='Righting Arm')
        plt.axhline(y=0, color='k', linestyle='-', alpha=0.3)
        plt.axvline(x=0, color='k', linestyle='-', alpha=0.3)
        plt.xlabel('Heel Angle (degrees)')
        plt.ylabel('Righting Arm (m)')
        plt.title('Ship Stability Curve')
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.show()
    
    def check_stability(self, KG: float) -> StabilityData:
        """Perform complete stability check and return results"""
        KB = self.calculate_KB()
        BM = self.calculate_BM()
        KM = self.calculate_KM(KG)
        GM = self.calculate_GM(KG)
        
        # Calculate righting arm at 15 degrees (common stability check)
        righting_arm = self.calculate_righting_arm(15, KG)
        
        return StabilityData(
            GM=GM,
            KG=KG,
            KB=KB,
            KM=KM,
            righting_arm=righting_arm
        )

    def estimate_waterplane_coefficient(self, ship_type: str = "fishing") -> float:
        """Estimate waterplane coefficient based on ship type and dimensions"""
        L_B_ratio = self.geometry.length / self.geometry.beam
        
        if ship_type == "fishing":
            return 0.65 + 0.05 * (L_B_ratio - 3.0)
        elif ship_type == "merchant":
            return 0.7 + 0.1 * (L_B_ratio - 3.5)
        elif ship_type == "high_speed":
            return 0.6 + 0.05 * (L_B_ratio - 4.0)
        else:
            return 0.7  # Default value


def example_usage():
    """Example of how to use the ShipStability class"""
    
    # Define ship geometry (example: small fishing vessel)
    geometry = ShipGeometry(
        length=20.0,      # 20m
        beam=6.0,         # 6m
        draft=2.0,        # 2m
        depth=3.0,        # 3m
        displacement=120,  # 120 tonnes
        block_coefficient=0.6,
        waterplane_coefficient=0.7
    )
    
    # Create stability calculator
    stability = ShipStability(geometry)
    
    # Assume KG = 2.5m above keel
    KG = 2.5
    
    # Calculate stability
    results = stability.check_stability(KG)
    
    print("Ship Stability Analysis Results:")
    print(f"Metacentric Height (GM): {results.GM:.3f} m")
    print(f"Center of Gravity (KG): {results.KG:.3f} m")
    print(f"Center of Buoyancy (KB): {results.KB:.3f} m")
    print(f"Metacenter Height (KM): {results.KM:.3f} m")
    print(f"Righting Arm at 15°: {results.righting_arm:.3f} m")
    
    # Plot stability curve
    stability.plot_stability_curve(KG)
    
    return results


if __name__ == "__main__":
    example_usage() 