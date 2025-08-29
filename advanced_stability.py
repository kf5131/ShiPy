"""
Advanced Ship Stability Calculations

This module extends basic stability calculations with:
- Cross-curves of stability
- Dynamic stability analysis
- Wave effects on stability
- Free surface effects
- Trim calculations
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass
from ship_stability import ShipStability, ShipGeometry, StabilityData


@dataclass
class CrossCurveData:
    """Data structure for cross-curves of stability"""
    heel_angles: List[float]
    displacement_volumes: List[float]
    righting_arms: List[List[float]]  # [displacement][angle]


@dataclass
class DynamicStabilityData:
    """Dynamic stability analysis results"""
    work_done: float  # Area under righting arm curve (Joules)
    dynamic_stability: float  # Dynamic stability factor
    max_righting_arm: float  # Maximum righting arm
    angle_of_max_arm: float  # Angle at maximum righting arm


class AdvancedStability(ShipStability):
    """Advanced stability calculations extending the base ShipStability class"""
    
    def __init__(self, geometry: ShipGeometry):
        super().__init__(geometry)
        
    def calculate_cross_curves(self, heel_angles: List[float], 
                              displacement_range: Tuple[float, float],
                              steps: int = 10) -> CrossCurveData:
        """
        Calculate cross-curves of stability
        
        Args:
            heel_angles: List of heel angles to calculate
            displacement_range: (min_displacement, max_displacement) in tonnes
            steps: Number of displacement steps to calculate
        """
        min_disp, max_disp = displacement_range
        displacements = np.linspace(min_disp, max_disp, steps)
        
        # Store original displacement
        original_displacement = self.geometry.displacement
        
        righting_arms = []
        
        for disp in displacements:
            # Update geometry with new displacement
            self.geometry.displacement = disp
            
            # Calculate righting arms for all angles
            disp_righting_arms = []
            for angle in heel_angles:
                # Assume KG scales with displacement^(1/3)
                scale_factor = (disp / original_displacement) ** (1/3)
                KG = 2.5 * scale_factor  # Base KG assumption
                
                GZ = self.calculate_righting_arm(angle, KG)
                disp_righting_arms.append(GZ)
            
            righting_arms.append(disp_righting_arms)
        
        # Restore original displacement
        self.geometry.displacement = original_displacement
        
        return CrossCurveData(
            heel_angles=heel_angles,
            displacement_volumes=displacements.tolist(),
            righting_arms=righting_arms
        )
    
    def plot_cross_curves(self, cross_curves: CrossCurveData):
        """Plot cross-curves of stability"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Plot 1: Righting arms vs displacement for different angles
        for i, angle in enumerate(cross_curves.heel_angles):
            arms = [cross_curves.righting_arms[j][i] for j in range(len(cross_curves.displacement_volumes))]
            ax1.plot(cross_curves.displacement_volumes, arms, 
                    marker='o', label=f'{angle}°')
        
        ax1.set_xlabel('Displacement (tonnes)')
        ax1.set_ylabel('Righting Arm (m)')
        ax1.set_title('Cross-Curves: Righting Arm vs Displacement')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: 3D surface plot
        X, Y = np.meshgrid(cross_curves.displacement_volumes, cross_curves.heel_angles)
        Z = np.array(cross_curves.righting_arms).T
        
        surf = ax2.contourf(X, Y, Z, levels=20, cmap='viridis')
        ax2.set_xlabel('Displacement (tonnes)')
        ax2.set_ylabel('Heel Angle (degrees)')
        ax2.set_title('Cross-Curves Surface Plot')
        
        plt.colorbar(surf, ax=ax2, label='Righting Arm (m)')
        plt.tight_layout()
        plt.show()
    
    def calculate_dynamic_stability(self, KG: float, max_angle: float = 90,
                                  step: float = 1) -> DynamicStabilityData:
        """
        Calculate dynamic stability (area under righting arm curve)
        
        Args:
            KG: Center of gravity above keel
            max_angle: Maximum heel angle to analyze
            step: Angle step size for integration
        """
        angles = np.arange(0, max_angle + step, step)
        righting_arms = []
        
        for angle in angles:
            GZ = self.calculate_righting_arm(angle, KG)
            righting_arms.append(GZ)
        
        # Convert angles to radians for integration
        angles_rad = np.radians(angles)
        
        # Calculate work done (area under curve)
        # Work = ∫ GZ * cos(angle) d(angle)
        work_done = np.trapz(np.array(righting_arms) * np.cos(angles_rad), angles_rad)
        
        # Find maximum righting arm and its angle
        max_arm_idx = np.argmax(righting_arms)
        max_righting_arm = righting_arms[max_arm_idx]
        angle_of_max_arm = angles[max_arm_idx]
        
        # Dynamic stability factor (work done / displacement)
        dynamic_stability = work_done / self.geometry.displacement
        
        return DynamicStabilityData(
            work_done=work_done,
            dynamic_stability=dynamic_stability,
            max_righting_arm=max_righting_arm,
            angle_of_max_arm=angle_of_max_arm
        )
    
    def calculate_free_surface_effect(self, tank_length: float, tank_breadth: float,
                                    tank_depth: float, liquid_density: float = 1025) -> float:
        """
        Calculate free surface effect on stability
        
        Args:
            tank_length: Length of tank (m)
            tank_breadth: Breadth of tank (m)
            tank_depth: Depth of tank (m)
            liquid_density: Density of liquid in tank (kg/m³)
        """
        # Free surface moment = ρ * L * B³ / 12
        free_surface_moment = liquid_density * tank_length * (tank_breadth ** 3) / 12
        
        # Free surface correction = Free surface moment / (ρ * V * g)
        # Where V is ship displacement volume
        V = self.calculate_volume_displacement()
        free_surface_correction = free_surface_moment / (1025 * V * self.gravity)
        
        return free_surface_correction
    
    def calculate_trim(self, KG: float, LCG: float, LCB: float) -> Tuple[float, float]:
        """
        Calculate ship trim
        
        Args:
            KG: Center of gravity above keel
            LCG: Longitudinal center of gravity from amidships
            LCB: Longitudinal center of buoyancy from amidships
            
        Returns:
            (trim_angle, trim_moment)
        """
        # Trim moment = W * (LCG - LCB)
        trim_moment = self.geometry.displacement * 1000 * self.gravity * (LCG - LCB)
        
        # Trim angle = trim_moment / (ρ * g * I_L)
        # Where I_L is longitudinal moment of inertia of waterplane
        I_L = (self.geometry.beam * (self.geometry.length ** 3)) / 12
        trim_angle = np.arctan(trim_moment / (1025 * self.gravity * I_L))
        
        return np.degrees(trim_angle), trim_moment
    
    def wave_stability_analysis(self, KG: float, wave_height: float, 
                               wave_length: float) -> Dict[str, float]:
        """
        Analyze stability in waves
        
        Args:
            KG: Center of gravity above keel
            wave_height: Wave height (m)
            wave_length: Wave length (m)
        """
        # Simplified wave effect on stability
        # Wave crest amidships reduces stability
        # Wave trough amidships increases stability
        
        # Calculate wave steepness
        wave_steepness = wave_height / wave_length
        
        # Base stability
        base_GM = self.calculate_GM(KG)
        
        # Wave effect on GM (simplified)
        # GM_reduction ≈ wave_height * wave_steepness * 0.1
        GM_reduction = wave_height * wave_steepness * 0.1
        
        # Minimum GM in waves
        min_GM = base_GM - GM_reduction
        
        # Critical wave height (when GM becomes negative)
        critical_wave_height = base_GM / (0.1 * wave_steepness) if wave_steepness > 0 else float('inf')
        
        return {
            'base_GM': base_GM,
            'wave_GM_reduction': GM_reduction,
            'min_GM_in_waves': min_GM,
            'critical_wave_height': critical_wave_height,
            'wave_steepness': wave_steepness
        }
    
    def comprehensive_stability_report(self, KG: float) -> Dict[str, any]:
        """Generate comprehensive stability analysis report"""
        
        # Basic stability
        basic_stability = self.check_stability(KG)
        
        # Dynamic stability
        dynamic_stability = self.calculate_dynamic_stability(KG)
        
        # Free surface effect (example tank)
        tank_length = self.geometry.length * 0.3
        tank_breadth = self.geometry.beam * 0.4
        tank_depth = self.geometry.depth * 0.5
        free_surface_effect = self.calculate_free_surface_effect(tank_length, tank_breadth, tank_depth)
        
        # Trim analysis (assume LCG and LCB at amidships initially)
        trim_angle, trim_moment = self.calculate_trim(KG, 0, 0)
        
        # Wave stability
        wave_analysis = self.wave_stability_analysis(KG, wave_height=2.0, wave_length=50.0)
        
        return {
            'basic_stability': basic_stability,
            'dynamic_stability': dynamic_stability,
            'free_surface_effect': free_surface_effect,
            'trim_analysis': {'angle': trim_angle, 'moment': trim_moment},
            'wave_stability': wave_analysis,
            'stability_assessment': self._assess_stability(basic_stability, dynamic_stability)
        }
    
    def _assess_stability(self, basic: StabilityData, dynamic: DynamicStabilityData) -> str:
        """Assess overall stability based on calculations"""
        
        if basic.GM < 0.1:
            return "UNSTABLE - GM too low"
        elif basic.GM < 0.3:
            return "MARGINAL - GM below recommended minimum"
        elif basic.GM > 1.0:
            return "EXCELLENT - GM well above minimum"
        else:
            return "GOOD - GM within acceptable range"


def advanced_example():
    """Example of advanced stability calculations"""
    
    # Define ship geometry
    geometry = ShipGeometry(
        length=50.0,      # 50m
        beam=12.0,        # 12m
        draft=4.0,        # 4m
        depth=6.0,        # 6m
        displacement=800,  # 800 tonnes
        block_coefficient=0.65,
        waterplane_coefficient=0.75
    )
    
    # Create advanced stability calculator
    advanced_stability = AdvancedStability(geometry)
    
    # Assume KG = 4.0m above keel
    KG = 4.0
    
    # Generate comprehensive report
    report = advanced_stability.comprehensive_stability_report(KG)
    
    print("=== ADVANCED SHIP STABILITY ANALYSIS ===\n")
    
    print("Basic Stability:")
    basic = report['basic_stability']
    print(f"  GM: {basic.GM:.3f} m")
    print(f"  KG: {basic.KG:.3f} m")
    print(f"  KM: {basic.KM:.3f} m")
    
    print("\nDynamic Stability:")
    dynamic = report['dynamic_stability']
    print(f"  Work Done: {dynamic.work_done:.1f} J")
    print(f"  Dynamic Stability Factor: {dynamic.dynamic_stability:.3f}")
    print(f"  Max Righting Arm: {dynamic.max_righting_arm:.3f} m at {dynamic.angle_of_max_arm:.1f}°")
    
    print(f"\nFree Surface Effect: {report['free_surface_effect']:.4f} m")
    print(f"Trim Angle: {report['trim_analysis']['angle']:.2f}°")
    
    print("\nWave Stability:")
    wave = report['wave_stability']
    print(f"  Base GM: {wave['base_GM']:.3f} m")
    print(f"  Min GM in Waves: {wave['min_GM_in_waves']:.3f} m")
    print(f"  Critical Wave Height: {wave['critical_wave_height']:.1f} m")
    
    print(f"\nOverall Assessment: {report['stability_assessment']}")
    
    # Generate cross-curves
    heel_angles = [0, 15, 30, 45, 60, 75, 90]
    cross_curves = advanced_stability.calculate_cross_curves(
        heel_angles, (600, 1000), steps=8
    )
    
    # Plot cross-curves
    advanced_stability.plot_cross_curves(cross_curves)
    
    return report


if __name__ == "__main__":
    advanced_example() 