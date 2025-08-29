"""
Advanced Waterplane Calculations for Different Vessel Types

This module provides specialized waterplane calculations for various vessel types:
- Fishing vessels
- Cargo ships
- Passenger vessels
- Tugs and workboats
- Naval vessels
- Specialized craft
"""

import numpy as np
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass
from enum import Enum


class VesselType(Enum):
    """Enumeration of vessel types with their characteristics"""
    FISHING_VESSEL = "fishing_vessel"
    CARGO_SHIP = "cargo_ship"
    PASSENGER_VESSEL = "passenger_vessel"
    TUG = "tug"
    NAVAL_VESSEL = "naval_vessel"
    SPECIALIZED = "specialized"
    CUSTOM = "custom"


@dataclass
class HullFormCoefficients:
    """Hull form coefficients for different vessel types"""
    block_coefficient: float
    waterplane_coefficient: float
    midship_coefficient: float
    prismatic_coefficient: float
    vertical_prismatic_coefficient: float
    longitudinal_center_of_buoyancy: float  # % of length from amidships
    vertical_center_of_buoyancy: float      # % of draft


@dataclass
class WaterplaneGeometry:
    """Waterplane geometry characteristics"""
    area: float
    centroid_x: float  # from amidships
    centroid_y: float  # from centerline
    moment_of_inertia_x: float  # about longitudinal axis
    moment_of_inertia_y: float  # about transverse axis
    product_of_inertia: float
    section_modulus: float


class WaterplaneCalculator:
    """Advanced waterplane calculations for different vessel types"""
    
    def __init__(self):
        self.vessel_coefficients = self._initialize_vessel_coefficients()
    
    def _initialize_vessel_coefficients(self) -> Dict[VesselType, HullFormCoefficients]:
        """Initialize standard coefficients for different vessel types"""
        return {
            VesselType.FISHING_VESSEL: HullFormCoefficients(
                block_coefficient=0.55,
                waterplane_coefficient=0.65,
                midship_coefficient=0.85,
                prismatic_coefficient=0.65,
                vertical_prismatic_coefficient=0.70,
                longitudinal_center_of_buoyancy=0.0,  # at amidships
                vertical_center_of_buoyancy=0.55
            ),
            
            VesselType.CARGO_SHIP: HullFormCoefficients(
                block_coefficient=0.75,
                waterplane_coefficient=0.85,
                midship_coefficient=0.95,
                prismatic_coefficient=0.79,
                vertical_prismatic_coefficient=0.80,
                longitudinal_center_of_buoyancy=0.0,  # at amidships
                vertical_center_of_buoyancy=0.58
            ),
            
            VesselType.PASSENGER_VESSEL: HullFormCoefficients(
                block_coefficient=0.65,
                waterplane_coefficient=0.80,
                midship_coefficient=0.90,
                prismatic_coefficient=0.72,
                vertical_prismatic_coefficient=0.75,
                longitudinal_center_of_buoyancy=0.0,  # at amidships
                vertical_center_of_buoyancy=0.56
            ),
            
            VesselType.TUG: HullFormCoefficients(
                block_coefficient=0.60,
                waterplane_coefficient=0.70,
                midship_coefficient=0.88,
                prismatic_coefficient=0.68,
                vertical_prismatic_coefficient=0.72,
                longitudinal_center_of_buoyancy=0.0,  # at amidships
                vertical_center_of_buoyancy=0.54
            ),
            
            VesselType.NAVAL_VESSEL: HullFormCoefficients(
                block_coefficient=0.50,
                waterplane_coefficient=0.75,
                midship_coefficient=0.80,
                prismatic_coefficient=0.62,
                vertical_prismatic_coefficient=0.68,
                longitudinal_center_of_buoyancy=0.0,  # at amidships
                vertical_center_of_buoyancy=0.52
            ),
            
            VesselType.SPECIALIZED: HullFormCoefficients(
                block_coefficient=0.70,
                waterplane_coefficient=0.78,
                midship_coefficient=0.92,
                prismatic_coefficient=0.76,
                vertical_prismatic_coefficient=0.78,
                longitudinal_center_of_buoyancy=0.0,  # at amidships
                vertical_center_of_buoyancy=0.57
            )
        }
    
    def get_vessel_coefficients(self, vessel_type: VesselType) -> HullFormCoefficients:
        """Get hull form coefficients for specified vessel type"""
        if vessel_type not in self.vessel_coefficients:
            raise ValueError(f"Unknown vessel type: {vessel_type}")
        return self.vessel_coefficients[vessel_type]
    
    def calculate_waterplane_area(self, length: float, beam: float, 
                                 vessel_type: VesselType) -> float:
        """Calculate waterplane area based on vessel type"""
        coeffs = self.get_vessel_coefficients(vessel_type)
        return length * beam * coeffs.waterplane_coefficient
    
    def calculate_waterplane_moments_of_inertia(self, length: float, beam: float,
                                               vessel_type: VesselType) -> Tuple[float, float]:
        """Calculate waterplane moments of inertia"""
        coeffs = self.get_vessel_coefficients(vessel_type)
        
        # Longitudinal moment of inertia (about transverse axis)
        I_L = (beam * (length ** 3)) / 12 * coeffs.waterplane_coefficient
        
        # Transverse moment of inertia (about longitudinal axis)
        I_T = (length * (beam ** 3)) / 12 * coeffs.waterplane_coefficient
        
        return I_L, I_T
    
    def calculate_waterplane_geometry(self, length: float, beam: float,
                                    vessel_type: VesselType) -> WaterplaneGeometry:
        """Calculate complete waterplane geometry"""
        coeffs = self.get_vessel_coefficients(vessel_type)
        
        # Basic calculations
        area = self.calculate_waterplane_area(length, beam, vessel_type)
        I_L, I_T = self.calculate_waterplane_moments_of_inertia(length, beam, vessel_type)
        
        # Centroid (assumed at amidships and centerline for most vessels)
        centroid_x = 0.0  # at amidships
        centroid_y = 0.0  # at centerline
        
        # Product of inertia (zero for symmetrical vessels)
        product_of_inertia = 0.0
        
        # Section modulus (minimum of I_L/y_max and I_T/x_max)
        section_modulus = min(I_L / (length/2), I_T / (beam/2))
        
        return WaterplaneGeometry(
            area=area,
            centroid_x=centroid_x,
            centroid_y=centroid_y,
            moment_of_inertia_x=I_T,
            moment_of_inertia_y=I_L,
            product_of_inertia=product_of_inertia,
            section_modulus=section_modulus
        )
    
    def calculate_hull_form_parameters(self, length: float, beam: float, draft: float,
                                     displacement: float, vessel_type: VesselType) -> Dict[str, float]:
        """Calculate comprehensive hull form parameters"""
        coeffs = self.get_vessel_coefficients(vessel_type)
        
        # Volume displacement
        volume = displacement * 1000 / 1025  # m³ (seawater density)
        
        # Hull form parameters
        midship_area = beam * draft * coeffs.midship_coefficient
        prismatic_coefficient = volume / (midship_area * length)
        
        # Longitudinal center of buoyancy
        LCB = coeffs.longitudinal_center_of_buoyancy * length / 100
        
        # Vertical center of buoyancy
        KB = draft * coeffs.vertical_center_of_buoyancy
        
        # Metacentric radius calculations
        waterplane_geometry = self.calculate_waterplane_geometry(length, beam, vessel_type)
        BM_T = waterplane_geometry.moment_of_inertia_x / volume  # Transverse
        BM_L = waterplane_geometry.moment_of_inertia_y / volume  # Longitudinal
        
        return {
            'volume_displacement': volume,
            'midship_area': midship_area,
            'prismatic_coefficient': prismatic_coefficient,
            'longitudinal_center_of_buoyancy': LCB,
            'vertical_center_of_buoyancy': KB,
            'metacentric_radius_transverse': BM_T,
            'metacentric_radius_longitudinal': BM_L,
            'waterplane_area': waterplane_geometry.area,
            'waterplane_moment_of_inertia_transverse': waterplane_geometry.moment_of_inertia_x,
            'waterplane_moment_of_inertia_longitudinal': waterplane_geometry.moment_of_inertia_y
        }
    
    def estimate_coefficients_from_parameters(self, length: float, beam: float, 
                                           draft: float, displacement: float) -> HullFormCoefficients:
        """Estimate hull form coefficients from basic parameters"""
        
        # Calculate volume displacement
        volume = displacement * 1000 / 1025
        
        # Estimate block coefficient
        block_coeff = volume / (length * beam * draft)
        
        # Estimate waterplane coefficient based on block coefficient
        if block_coeff < 0.5:
            waterplane_coeff = 0.6 + (0.5 - block_coeff) * 0.3
        elif block_coeff < 0.7:
            waterplane_coeff = 0.7 + (0.7 - block_coeff) * 0.2
        else:
            waterplane_coeff = 0.8 + (0.9 - block_coeff) * 0.2
        
        # Estimate other coefficients
        midship_coeff = 0.85 + (0.95 - 0.85) * (block_coeff - 0.5) / 0.4
        prismatic_coeff = block_coeff / midship_coeff
        vertical_prismatic_coeff = 0.55 + (0.8 - 0.55) * (block_coeff - 0.5) / 0.4
        
        return HullFormCoefficients(
            block_coefficient=max(0.3, min(0.9, block_coeff)),
            waterplane_coefficient=max(0.5, min(0.95, waterplane_coeff)),
            midship_coefficient=max(0.7, min(0.98, midship_coeff)),
            prismatic_coefficient=max(0.5, min(0.9, prismatic_coeff)),
            vertical_prismatic_coefficient=max(0.5, min(0.85, vertical_prismatic_coeff)),
            longitudinal_center_of_buoyancy=0.0,
            vertical_center_of_buoyancy=0.55 + (0.6 - 0.55) * (block_coeff - 0.5) / 0.4
        )
    
    def get_vessel_type_recommendations(self, length: float, beam: float, 
                                      draft: float, displacement: float) -> List[Tuple[VesselType, float]]:
        """Get vessel type recommendations based on parameters"""
        estimated_coeffs = self.estimate_coefficients_from_parameters(length, beam, draft, displacement)
        
        recommendations = []
        
        for vessel_type, standard_coeffs in self.vessel_coefficients.items():
            # Calculate similarity score based on block coefficient
            block_diff = abs(estimated_coeffs.block_coefficient - standard_coeffs.block_coefficient)
            waterplane_diff = abs(estimated_coeffs.waterplane_coefficient - standard_coeffs.waterplane_coefficient)
            
            # Combined similarity score (lower is better)
            similarity_score = block_diff * 0.7 + waterplane_diff * 0.3
            
            recommendations.append((vessel_type, similarity_score))
        
        # Sort by similarity (best matches first)
        recommendations.sort(key=lambda x: x[1])
        
        return recommendations
    
    def create_custom_vessel_coefficients(self, block_coeff: float, waterplane_coeff: float,
                                       midship_coeff: float = None, prismatic_coeff: float = None) -> HullFormCoefficients:
        """Create custom vessel coefficients"""
        
        # Estimate missing coefficients if not provided
        if midship_coeff is None:
            midship_coeff = 0.85 + (0.95 - 0.85) * (block_coeff - 0.5) / 0.4
        
        if prismatic_coeff is None:
            prismatic_coeff = block_coeff / midship_coeff
        
        vertical_prismatic_coeff = 0.55 + (0.8 - 0.55) * (block_coeff - 0.5) / 0.4
        
        return HullFormCoefficients(
            block_coefficient=block_coeff,
            waterplane_coefficient=waterplane_coeff,
            midship_coefficient=midship_coeff,
            prismatic_coefficient=prismatic_coeff,
            vertical_prismatic_coefficient=vertical_prismatic_coeff,
            longitudinal_center_of_buoyancy=0.0,
            vertical_center_of_buoyancy=0.55 + (0.6 - 0.55) * (block_coeff - 0.5) / 0.4
        )


def example_usage():
    """Example of waterplane calculations for different vessel types"""
    
    calculator = WaterplaneCalculator()
    
    # Example vessel parameters
    length = 30.0  # m
    beam = 8.0     # m
    draft = 3.0    # m
    displacement = 300  # tonnes
    
    print("=== Waterplane Calculations Example ===\n")
    
    # Test different vessel types
    for vessel_type in VesselType:
        if vessel_type == VesselType.CUSTOM:
            continue
            
        print(f"Vessel Type: {vessel_type.value.replace('_', ' ').title()}")
        
        try:
            # Get coefficients
            coeffs = calculator.get_vessel_coefficients(vessel_type)
            print(f"  Block Coefficient (Cb): {coeffs.block_coefficient:.3f}")
            print(f"  Waterplane Coefficient (Cw): {coeffs.waterplane_coefficient:.3f}")
            
            # Calculate waterplane geometry
            waterplane_geo = calculator.calculate_waterplane_geometry(length, beam, vessel_type)
            print(f"  Waterplane Area: {waterplane_geo.area:.1f} m²")
            print(f"  Transverse MI: {waterplane_geo.moment_of_inertia_x:.1f} m⁴")
            print(f"  Longitudinal MI: {waterplane_geo.moment_of_inertia_y:.1f} m⁴")
            
            # Calculate hull form parameters
            hull_params = calculator.calculate_hull_form_parameters(length, beam, draft, displacement, vessel_type)
            print(f"  Volume Displacement: {hull_params['volume_displacement']:.1f} m³")
            print(f"  KB: {hull_params['vertical_center_of_buoyancy']:.2f} m")
            print(f"  BM (Transverse): {hull_params['metacentric_radius_transverse']:.2f} m")
            print()
            
        except Exception as e:
            print(f"  Error: {e}\n")
    
    # Get vessel type recommendations
    print("=== Vessel Type Recommendations ===")
    recommendations = calculator.get_vessel_type_recommendations(length, beam, draft, displacement)
    
    for vessel_type, score in recommendations[:3]:  # Top 3 recommendations
        print(f"{vessel_type.value.replace('_', ' ').title()}: Similarity Score {score:.3f}")


if __name__ == "__main__":
    example_usage() 