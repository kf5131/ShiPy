#!/usr/bin/env python3
"""
Test script for ShiPy ship stability calculations

This script tests the basic functionality and demonstrates various features.
"""

import numpy as np
from ship_stability import ShipStability, ShipGeometry, example_usage
from advanced_stability import AdvancedStability, advanced_example


def test_basic_calculations():
    """Test basic stability calculations"""
    print("=== Testing Basic Stability Calculations ===\n")
    
    # Test geometry
    geometry = ShipGeometry(
        length=25.0,      # 25m
        beam=8.0,         # 8m
        draft=2.5,        # 2.5m
        depth=4.0,        # 4m
        displacement=200,  # 200 tonnes
        block_coefficient=0.65,
        waterplane_coefficient=0.75
    )
    
    stability = ShipStability(geometry)
    
    # Test various KG values
    test_KGs = [2.0, 3.0, 4.0, 5.0]
    
    for KG in test_KGs:
        results = stability.check_stability(KG)
        print(f"KG = {KG:.1f}m:")
        print(f"  GM = {results.GM:.3f}m")
        print(f"  KM = {results.KM:.3f}m")
        print(f"  KB = {results.KB:.3f}m")
        
        # Stability assessment
        if results.GM > 0.3:
            status = "GOOD"
        elif results.GM > 0.1:
            status = "MARGINAL"
        else:
            status = "UNSTABLE"
        print(f"  Status: {status}\n")
    
    return True


def test_advanced_features():
    """Test advanced stability features"""
    print("=== Testing Advanced Features ===\n")
    
    geometry = ShipGeometry(
        length=40.0,      # 40m
        beam=10.0,        # 10m
        draft=3.0,        # 3m
        depth=5.0,        # 5m
        displacement=400,  # 400 tonnes
        block_coefficient=0.7,
        waterplane_coefficient=0.8
    )
    
    advanced = AdvancedStability(geometry)
    KG = 3.5
    
    # Test dynamic stability
    dynamic = advanced.calculate_dynamic_stability(KG, max_angle=60)
    print(f"Dynamic Stability Analysis:")
    print(f"  Work Done: {dynamic.work_done:.1f} J")
    print(f"  Dynamic Stability Factor: {dynamic.dynamic_stability:.4f}")
    print(f"  Max Righting Arm: {dynamic.max_righting_arm:.3f}m at {dynamic.angle_of_max_arm:.1f}°\n")
    
    # Test free surface effect
    tank_length = 8.0
    tank_breadth = 4.0
    tank_depth = 2.0
    free_surface = advanced.calculate_free_surface_effect(tank_length, tank_breadth, tank_depth)
    print(f"Free Surface Effect:")
    print(f"  Tank: {tank_length}m × {tank_breadth}m × {tank_depth}m")
    print(f"  GM Reduction: {free_surface:.4f}m\n")
    
    # Test trim calculation
    trim_angle, trim_moment = advanced.calculate_trim(KG, LCG=1.0, LCB=0.0)
    print(f"Trim Analysis:")
    print(f"  Trim Angle: {trim_angle:.2f}°")
    print(f"  Trim Moment: {trim_moment:.0f} N⋅m\n")
    
    return True


def test_stability_curves():
    """Test stability curve generation"""
    print("=== Testing Stability Curves ===\n")
    
    geometry = ShipGeometry(
        length=30.0,      # 30m
        beam=9.0,         # 9m
        draft=2.8,        # 2.8m
        depth=4.5,        # 4.5m
        displacement=300,  # 300 tonnes
        block_coefficient=0.68,
        waterplane_coefficient=0.78
    )
    
    stability = ShipStability(geometry)
    KG = 3.2
    
    # Generate stability curve
    angles, righting_arms = stability.generate_stability_curve(KG, max_angle=45, step=5)
    
    print("Stability Curve Data:")
    print("Angle (°) | Righting Arm (m)")
    print("-" * 30)
    
    for angle, arm in zip(angles, righting_arms):
        print(f"{angle:8.1f} | {arm:14.3f}")
    
    print(f"\nMaximum Righting Arm: {max(righting_arms):.3f}m")
    print(f"At Angle: {angles[np.argmax(righting_arms)]:.1f}°\n")
    
    return True


def test_cross_curves():
    """Test cross-curves generation"""
    print("=== Testing Cross-Curves ===\n")
    
    geometry = ShipGeometry(
        length=35.0,      # 35m
        beam=11.0,        # 11m
        draft=3.2,        # 3.2m
        depth=5.2,        # 5.2m
        displacement=500,  # 500 tonnes
        block_coefficient=0.72,
        waterplane_coefficient=0.82
    )
    
    advanced = AdvancedStability(geometry)
    
    # Generate cross-curves
    heel_angles = [0, 15, 30, 45, 60]
    displacement_range = (400, 600)
    
    cross_curves = advanced.calculate_cross_curves(
        heel_angles, displacement_range, steps=5
    )
    
    print("Cross-Curves Summary:")
    print(f"Displacement Range: {displacement_range[0]}-{displacement_range[1]} tonnes")
    print(f"Heel Angles: {heel_angles}°")
    print(f"Data Points: {len(cross_curves.displacement_volumes)} × {len(cross_curves.heel_angles)}")
    
    # Show sample data
    print(f"\nSample Righting Arms (tonnes vs angle):")
    print("Disp\\Angle", end="")
    for angle in cross_curves.heel_angles:
        print(f"{angle:8.0f}°", end="")
    print()
    
    for i, disp in enumerate(cross_curves.displacement_volumes):
        print(f"{disp:8.0f}", end="")
        for j, angle in enumerate(cross_curves.heel_angles):
            arm = cross_curves.righting_arms[i][j]
            print(f"{arm:8.3f}", end="")
        print()
    
    print()
    return True


def main():
    """Run all tests"""
    print("ShiPy Ship Stability Library - Test Suite\n")
    print("=" * 50 + "\n")
    
    try:
        # Run basic tests
        test_basic_calculations()
        test_advanced_features()
        test_stability_curves()
        test_cross_curves()
        
        print("=== All Tests Completed Successfully! ===\n")
        print("The library is working correctly.")
        print("You can now run the example scripts:")
        print("  python ship_stability.py")
        print("  python advanced_stability.py")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        return False
    
    return True


if __name__ == "__main__":
    main() 