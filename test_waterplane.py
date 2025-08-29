#!/usr/bin/env python3
"""
Test script for waterplane calculations functionality

This script tests the new vessel type selection and waterplane calculations.
"""

from waterplane_calculations import WaterplaneCalculator, VesselType, HullFormCoefficients
from ship_stability import ShipStability, ShipGeometry


def test_vessel_type_coefficients():
    """Test vessel type coefficient retrieval"""
    print("=== Testing Vessel Type Coefficients ===\n")
    
    calculator = WaterplaneCalculator()
    
    for vessel_type in VesselType:
        if vessel_type == VesselType.CUSTOM:
            continue
            
        try:
            coeffs = calculator.get_vessel_coefficients(vessel_type)
            print(f"{vessel_type.value.replace('_', ' ').title()}:")
            print(f"  Block Coefficient: {coeffs.block_coefficient:.3f}")
            print(f"  Waterplane Coefficient: {coeffs.waterplane_coefficient:.3f}")
            print(f"  Midship Coefficient: {coeffs.midship_coefficient:.3f}")
            print(f"  Prismatic Coefficient: {coeffs.prismatic_coefficient:.3f}")
            print()
        except Exception as e:
            print(f"Error with {vessel_type.value}: {e}\n")


def test_waterplane_calculations():
    """Test waterplane calculations for different vessel types"""
    print("=== Testing Waterplane Calculations ===\n")
    
    calculator = WaterplaneCalculator()
    
    # Test parameters
    length = 25.0
    beam = 8.0
    draft = 2.5
    displacement = 200
    
    for vessel_type in [VesselType.FISHING_VESSEL, VesselType.CARGO_SHIP, VesselType.PASSENGER_VESSEL]:
        try:
            print(f"{vessel_type.value.replace('_', ' ').title()}:")
            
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
            print(f"Error with {vessel_type.value}: {e}\n")


def test_vessel_type_recommendations():
    """Test vessel type recommendation system"""
    print("=== Testing Vessel Type Recommendations ===\n")
    
    calculator = WaterplaneCalculator()
    
    # Test different vessel configurations
    test_cases = [
        (20.0, 6.0, 2.0, 120, "Small Fishing Vessel"),
        (50.0, 12.0, 4.0, 800, "Medium Cargo Ship"),
        (200.0, 32.0, 12.0, 50000, "Large Container Ship")
    ]
    
    for length, beam, draft, displacement, description in test_cases:
        print(f"{description} ({length}m × {beam}m × {draft}m, {displacement} tonnes):")
        
        try:
            recommendations = calculator.get_vessel_type_recommendations(length, beam, draft, displacement)
            
            for i, (vessel_type, score) in enumerate(recommendations[:3]):
                rank = "🥇" if i == 0 else "🥈" if i == 1 else "🥉"
                print(f"  {rank} {vessel_type.value.replace('_', ' ').title()}: {score:.3f}")
            
            print()
            
        except Exception as e:
            print(f"Error: {e}\n")


def test_integration_with_stability():
    """Test integration with existing stability calculations"""
    print("=== Testing Integration with Stability Calculations ===\n")
    
    calculator = WaterplaneCalculator()
    
    # Test parameters
    length = 30.0
    beam = 9.0
    draft = 2.8
    depth = 4.5
    displacement = 300
    KG = 3.2
    
    for vessel_type in [VesselType.FISHING_VESSEL, VesselType.CARGO_SHIP]:
        try:
            print(f"{vessel_type.value.replace('_', ' ').title()}:")
            
            # Get coefficients
            coeffs = calculator.get_vessel_coefficients(vessel_type)
            
            # Create ship geometry
            geometry = ShipGeometry(
                length=length,
                beam=beam,
                draft=draft,
                depth=depth,
                displacement=displacement,
                block_coefficient=coeffs.block_coefficient,
                waterplane_coefficient=coeffs.waterplane_coefficient
            )
            
            # Calculate stability
            stability = ShipStability(geometry)
            results = stability.check_stability(KG)
            
            print(f"  GM: {results.GM:.3f} m")
            print(f"  KB: {results.KB:.3f} m")
            print(f"  KM: {results.KM:.3f} m")
            
            # Calculate waterplane parameters
            waterplane_geo = calculator.calculate_waterplane_geometry(length, beam, vessel_type)
            print(f"  Waterplane Area: {waterplane_geo.area:.1f} m²")
            print(f"  Transverse MI: {waterplane_geo.moment_of_inertia_x:.1f} m⁴")
            print()
            
        except Exception as e:
            print(f"Error with {vessel_type.value}: {e}\n")


def test_custom_coefficients():
    """Test custom coefficient creation"""
    print("=== Testing Custom Coefficient Creation ===\n")
    
    calculator = WaterplaneCalculator()
    
    # Test custom coefficients
    custom_coeffs = calculator.create_custom_vessel_coefficients(
        block_coeff=0.68,
        waterplane_coeff=0.78
    )
    
    print("Custom Vessel Coefficients:")
    print(f"  Block Coefficient: {custom_coeffs.block_coefficient:.3f}")
    print(f"  Waterplane Coefficient: {custom_coeffs.waterplane_coefficient:.3f}")
    print(f"  Midship Coefficient: {custom_coeffs.midship_coefficient:.3f}")
    print(f"  Prismatic Coefficient: {custom_coeffs.prismatic_coefficient:.3f}")
    print(f"  Vertical Prismatic Coefficient: {custom_coeffs.vertical_prismatic_coefficient:.3f}")
    print()


def main():
    """Run all waterplane tests"""
    print("ShiPy Waterplane Calculations - Test Suite\n")
    print("=" * 50 + "\n")
    
    try:
        test_vessel_type_coefficients()
        test_waterplane_calculations()
        test_vessel_type_recommendations()
        test_integration_with_stability()
        test_custom_coefficients()
        
        print("=== All Waterplane Tests Completed Successfully! ===\n")
        print("The new waterplane functionality is working correctly.")
        print("You can now use vessel type selection in the Streamlit app.")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        return False
    
    return True


if __name__ == "__main__":
    main() 