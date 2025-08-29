#!/usr/bin/env python3
"""
ShiPy Streamlit Frontend - Ship Stability Calculator

A comprehensive web interface for ship stability calculations with:
- Input fields for ship parameters
- Real-time calculations
- Interactive visualizations
- Documentation of equations
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from typing import Dict, Any
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Import our custom stability modules
from ship_stability import ShipStability, ShipGeometry
from advanced_stability import AdvancedStability
from waterplane_calculations import WaterplaneCalculator, VesselType, HullFormCoefficients


def create_ship_geometry_from_inputs(params: Dict[str, float], vessel_type: VesselType = None) -> ShipGeometry:
    """Create ShipGeometry object from user inputs"""
    
    # If vessel type is specified, use its coefficients
    if vessel_type and vessel_type != VesselType.CUSTOM:
        waterplane_calc = WaterplaneCalculator()
        coeffs = waterplane_calc.get_vessel_coefficients(vessel_type)
        return ShipGeometry(
            length=params['length'],
            beam=params['beam'],
            draft=params['draft'],
            depth=params['depth'],
            displacement=params['displacement'],
            block_coefficient=coeffs.block_coefficient,
            waterplane_coefficient=coeffs.waterplane_coefficient
        )
    else:
        # Use custom coefficients
        return ShipGeometry(
            length=params['length'],
            beam=params['beam'],
            draft=params['draft'],
            depth=params['depth'],
            displacement=params['displacement'],
            block_coefficient=params['block_coefficient'],
            waterplane_coefficient=params['waterplane_coefficient']
        )


def plot_stability_curve_plotly(angles: list, righting_arms: list, title: str = "Stability Curve"):
    """Create interactive Plotly stability curve"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=angles,
        y=righting_arms,
        mode='lines+markers',
        name='Righting Arm',
        line=dict(color='blue', width=3),
        marker=dict(size=6)
    ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(
        title=title,
        xaxis_title="Heel Angle (degrees)",
        yaxis_title="Righting Arm (m)",
        hovermode='x unified',
        showlegend=True,
        height=500
    )
    
    return fig


def plot_cross_curves_plotly(cross_curves_data):
    """Create interactive Plotly cross-curves visualization"""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Cross-Curves: Righting Arm vs Displacement', '3D Surface Plot'),
        specs=[[{"type": "scatter"}, {"type": "surface"}]]
    )
    
    # 2D plot
    for i, angle in enumerate(cross_curves_data['heel_angles']):
        arms = [cross_curves_data['righting_arms'][j][i] for j in range(len(cross_curves_data['displacement_volumes']))]
        fig.add_trace(
            go.Scatter(
                x=cross_curves_data['displacement_volumes'],
                y=arms,
                mode='lines+markers',
                name=f'{angle}°',
                showlegend=True
            ),
            row=1, col=1
        )
    
    # 3D surface plot
    X, Y = np.meshgrid(cross_curves_data['displacement_volumes'], cross_curves_data['heel_angles'])
    Z = np.array(cross_curves_data['righting_arms']).T
    
    fig.add_trace(
        go.Surface(
            x=X, y=Y, z=Z,
            colorscale='viridis',
            name='3D Surface',
            showscale=True
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title="Cross-Curves of Stability",
        height=600,
        scene=dict(
            xaxis_title="Displacement (tonnes)",
            yaxis_title="Heel Angle (degrees)",
            zaxis_title="Righting Arm (m)"
        )
    )
    
    return fig


def main():
    st.set_page_config(
        page_title="ShiPy - Ship Stability Calculator",
        page_icon="🚢",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .equation-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .result-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🚢 ShiPy Ship Stability Calculator</h1>', unsafe_allow_html=True)
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a section:",
        ["Calculator", "Documentation", "About"]
    )
    
    if page == "Calculator":
        show_calculator()
    elif page == "Documentation":
        show_documentation()
    elif page == "About":
        show_about()


def show_calculator():
    """Main calculator interface"""
    st.header("📊 Ship Stability Calculator")
    
    # Create two columns for input and results
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Ship Parameters")
        
        # Vessel type selection
        st.markdown("**Vessel Type Selection**")
        vessel_type = st.selectbox(
            "Choose Vessel Type:",
            options=list(VesselType),
            format_func=lambda x: x.value.replace('_', ' ').title(),
            index=0
        )
        
        # Ship dimensions
        st.markdown("**Ship Dimensions**")
        length = st.number_input("Length Overall (m)", min_value=5.0, max_value=500.0, value=25.0, step=0.5)
        beam = st.number_input("Beam (m)", min_value=2.0, max_value=100.0, value=8.0, step=0.5)
        draft = st.number_input("Draft (m)", min_value=0.5, max_value=30.0, value=2.5, step=0.1)
        depth = st.number_input("Depth (m)", min_value=1.0, max_value=50.0, value=4.0, step=0.1)
        
        # Ship properties
        st.markdown("**Ship Properties**")
        displacement = st.number_input("Displacement (tonnes)", min_value=10.0, max_value=100000.0, value=200.0, step=10.0)
        
        # Show coefficients based on vessel type
        if vessel_type == VesselType.CUSTOM:
            block_coefficient = st.slider("Block Coefficient (Cb)", min_value=0.3, max_value=0.9, value=0.65, step=0.01)
            waterplane_coefficient = st.slider("Waterplane Coefficient (Cw)", min_value=0.5, max_value=0.95, value=0.75, step=0.01)
        else:
            # Display vessel type coefficients
            waterplane_calc = WaterplaneCalculator()
            coeffs = waterplane_calc.get_vessel_coefficients(vessel_type)
            
            st.markdown(f"**Vessel Type Coefficients:**")
            col_coeff1, col_coeff2 = st.columns(2)
            with col_coeff1:
                st.metric("Block Coefficient (Cb)", f"{coeffs.block_coefficient:.3f}")
                st.metric("Midship Coefficient (Cm)", f"{coeffs.midship_coefficient:.3f}")
            with col_coeff2:
                st.metric("Waterplane Coefficient (Cw)", f"{coeffs.waterplane_coefficient:.3f}")
                st.metric("Prismatic Coefficient (Cp)", f"{coeffs.prismatic_coefficient:.3f}")
            
            # Store coefficients for calculations
            block_coefficient = coeffs.block_coefficient
            waterplane_coefficient = coeffs.waterplane_coefficient
        
        # Loading condition
        st.markdown("**Loading Condition**")
        KG = st.number_input("Center of Gravity above Keel (m)", min_value=0.5, max_value=20.0, value=3.0, step=0.1)
        
        # Analysis parameters
        st.markdown("**Analysis Parameters**")
        max_angle = st.slider("Maximum Heel Angle (°)", min_value=30, max_value=90, value=60, step=5)
        angle_step = st.slider("Angle Step Size (°)", min_value=1, max_value=10, value=5, step=1)
        
        # Advanced options
        with st.expander("Advanced Options"):
            st.markdown("**Free Surface Effects**")
            tank_length = st.number_input("Tank Length (m)", min_value=1.0, max_value=length, value=length*0.3, step=0.5)
            tank_breadth = st.number_input("Tank Breadth (m)", min_value=1.0, max_value=beam, value=beam*0.4, step=0.5)
            tank_depth = st.number_input("Tank Depth (m)", min_value=0.5, max_value=depth, value=depth*0.5, step=0.1)
            
            st.markdown("**Wave Conditions**")
            wave_height = st.number_input("Wave Height (m)", min_value=0.0, max_value=20.0, value=2.0, step=0.5)
            wave_length = st.number_input("Wave Length (m)", min_value=10.0, max_value=200.0, value=50.0, step=5.0)
    
    with col2:
        st.subheader("Quick Results")
        
        # Create ship geometry and calculate basic stability
        try:
            params = {
                'length': length, 'beam': beam, 'draft': draft, 'depth': depth,
                'displacement': displacement, 'block_coefficient': block_coefficient,
                'waterplane_coefficient': waterplane_coefficient
            }
            
            geometry = create_ship_geometry_from_inputs(params, vessel_type)
            stability = ShipStability(geometry)
            results = stability.check_stability(KG)
            
            # Display basic results
            st.markdown('<div class="result-box">', unsafe_allow_html=True)
            st.metric("Metacentric Height (GM)", f"{results.GM:.3f} m")
            st.metric("Center of Buoyancy (KB)", f"{results.KB:.3f} m")
            st.metric("Metacenter Height (KM)", f"{results.KM:.3f} m")
            
            # Stability assessment
            if results.GM > 0.3:
                st.success("✅ STABLE - Good stability")
            elif results.GM > 0.1:
                st.warning("⚠️ MARGINAL - Below recommended minimum")
            else:
                st.error("❌ UNSTABLE - Critical stability issue")
            st.markdown('</div>', unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Calculation error: {e}")
            return
    
    # Main calculation area
    st.markdown("---")
    
    # Create tabs for different analyses
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Stability Curves", "🔄 Cross-Curves", "🌊 Advanced Analysis", "📋 Detailed Results", "🌊 Waterplane Analysis"])
    
    with tab1:
        st.subheader("Stability Curves")
        
        # Generate stability curve
        angles, righting_arms = stability.generate_stability_curve(KG, max_angle, angle_step)
        
        # Create Plotly chart
        fig = plot_stability_curve_plotly(angles, righting_arms, "Righting Arm vs Heel Angle")
        st.plotly_chart(fig, use_container_width=True)
        
        # Data table
        st.subheader("Stability Data")
        df = pd.DataFrame({
            'Heel Angle (°)': angles,
            'Righting Arm (m)': righting_arms
        })
        st.dataframe(df, use_container_width=True)
    
    with tab2:
        st.subheader("Cross-Curves of Stability")
        
        # Generate cross-curves
        try:
            advanced = AdvancedStability(geometry)
            cross_curves = advanced.calculate_cross_curves(
                angles, (displacement*0.8, displacement*1.2), steps=8
            )
            
            # Convert to format for plotting
            cross_curves_data = {
                'heel_angles': cross_curves.heel_angles,
                'displacement_volumes': cross_curves.displacement_volumes,
                'righting_arms': cross_curves.righting_arms
            }
            
            # Create Plotly visualization
            fig = plot_cross_curves_plotly(cross_curves_data)
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Cross-curves calculation error: {e}")
    
    with tab3:
        st.subheader("Advanced Stability Analysis")
        
        try:
            # Dynamic stability
            dynamic = advanced.calculate_dynamic_stability(KG, max_angle, angle_step)
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.markdown("**Dynamic Stability**")
                st.metric("Work Done", f"{dynamic.work_done:.1f} J")
                st.metric("Dynamic Stability Factor", f"{dynamic.dynamic_stability:.4f}")
                st.metric("Max Righting Arm", f"{dynamic.max_righting_arm:.3f} m")
                st.metric("Angle at Max Arm", f"{dynamic.angle_of_max_arm:.1f}°")
            
            with col_b:
                st.markdown("**Free Surface Effects**")
                free_surface = advanced.calculate_free_surface_effect(tank_length, tank_breadth, tank_depth)
                st.metric("GM Reduction", f"{free_surface:.4f} m")
                st.metric("Effective GM", f"{results.GM - free_surface:.3f} m")
                
                st.markdown("**Wave Effects**")
                wave_analysis = advanced.wave_stability_analysis(KG, wave_height, wave_length)
                st.metric("Wave GM Reduction", f"{wave_analysis['wave_GM_reduction']:.4f} m")
                st.metric("Min GM in Waves", f"{wave_analysis['min_GM_in_waves']:.3f} m")
            
        except Exception as e:
            st.error(f"Advanced analysis error: {e}")
    
    with tab4:
        st.subheader("Detailed Calculation Results")
        
        # Comprehensive report
        try:
            report = advanced.comprehensive_stability_report(KG)
            
            col_x, col_y = st.columns(2)
            
            with col_x:
                st.markdown("**Basic Stability Parameters**")
                basic = report['basic_stability']
                st.write(f"**GM:** {basic.GM:.4f} m")
                st.write(f"**KG:** {basic.KG:.4f} m")
                st.write(f"**KB:** {basic.KB:.4f} m")
                st.write(f"**KM:** {basic.KM:.4f} m")
                st.write(f"**Righting Arm at 15°:** {basic.righting_arm:.4f} m")
            
            with col_y:
                st.markdown("**Stability Assessment**")
                st.write(f"**Overall Status:** {report['stability_assessment']}")
                st.write(f"**Free Surface Effect:** {report['free_surface_effect']:.4f} m")
                st.write(f"**Trim Angle:** {report['trim_analysis']['angle']:.2f}°")
                st.write(f"**Critical Wave Height:** {report['wave_stability']['critical_wave_height']:.1f} m")
            
        except Exception as e:
            st.error(f"Detailed results error: {e}")
    
    with tab5:
        st.subheader("Waterplane Analysis")
        
        try:
            # Create waterplane calculator
            waterplane_calc = WaterplaneCalculator()
            
            # Calculate waterplane geometry
            waterplane_geo = waterplane_calc.calculate_waterplane_geometry(length, beam, vessel_type)
            
            # Calculate hull form parameters
            hull_params = waterplane_calc.calculate_hull_form_parameters(length, beam, draft, displacement, vessel_type)
            
            # Display waterplane geometry
            col_wp1, col_wp2 = st.columns(2)
            
            with col_wp1:
                st.markdown("**Waterplane Geometry**")
                st.metric("Waterplane Area", f"{waterplane_geo.area:.1f} m²")
                st.metric("Centroid X (from amidships)", f"{waterplane_geo.centroid_x:.2f} m")
                st.metric("Centroid Y (from centerline)", f"{waterplane_geo.centroid_y:.2f} m")
                st.metric("Section Modulus", f"{waterplane_geo.section_modulus:.1f} m³")
            
            with col_wp2:
                st.markdown("**Moments of Inertia**")
                st.metric("Transverse MI (Ix)", f"{waterplane_geo.moment_of_inertia_x:.1f} m⁴")
                st.metric("Longitudinal MI (Iy)", f"{waterplane_geo.moment_of_inertia_y:.1f} m⁴")
                st.metric("Product of Inertia", f"{waterplane_geo.product_of_inertia:.1f} m⁴")
            
            # Display hull form parameters
            st.markdown("---")
            st.markdown("**Hull Form Parameters**")
            
            col_hull1, col_hull2, col_hull3 = st.columns(3)
            
            with col_hull1:
                st.metric("Volume Displacement", f"{hull_params['volume_displacement']:.1f} m³")
                st.metric("Midship Area", f"{hull_params['midship_area']:.1f} m²")
                st.metric("Prismatic Coefficient", f"{hull_params['prismatic_coefficient']:.3f}")
            
            with col_hull2:
                st.metric("Longitudinal CB", f"{hull_params['longitudinal_center_of_buoyancy']:.2f} m")
                st.metric("Vertical CB (KB)", f"{hull_params['vertical_center_of_buoyancy']:.2f} m")
                st.metric("Vertical Prismatic Coeff", f"{waterplane_calc.get_vessel_coefficients(vessel_type).vertical_prismatic_coefficient:.3f}")
            
            with col_hull3:
                st.metric("BM Transverse", f"{hull_params['metacentric_radius_transverse']:.2f} m")
                st.metric("BM Longitudinal", f"{hull_params['metacentric_radius_longitudinal']:.2f} m")
                st.metric("Waterplane Area", f"{hull_params['waterplane_area']:.1f} m²")
            
            # Vessel type recommendations
            st.markdown("---")
            st.markdown("**Vessel Type Recommendations**")
            
            recommendations = waterplane_calc.get_vessel_type_recommendations(length, beam, draft, displacement)
            
            # Create a DataFrame for better display
            rec_data = []
            for vessel_type, score in recommendations:
                if vessel_type != VesselType.CUSTOM:
                    rec_data.append({
                        "Vessel Type": vessel_type.value.replace('_', ' ').title(),
                        "Similarity Score": f"{score:.3f}",
                        "Recommendation": "✅ Best Match" if score == recommendations[0][1] else "🔄 Alternative"
                    })
            
            rec_df = pd.DataFrame(rec_data)
            st.dataframe(rec_df, use_container_width=True)
            
            # Coefficient comparison chart
            st.markdown("---")
            st.markdown("**Coefficient Comparison**")
            
            # Get coefficients for current vessel type and recommendations
            current_coeffs = waterplane_calc.get_vessel_coefficients(vessel_type)
            top_recommendations = [rec[0] for rec in recommendations[:3] if rec[0] != VesselType.CUSTOM]
            
            # Prepare data for plotting
            vessel_names = [vessel_type.value.replace('_', ' ').title()] + [v.value.replace('_', ' ').title() for v in top_recommendations]
            block_coeffs = [current_coeffs.block_coefficient] + [waterplane_calc.get_vessel_coefficients(v).block_coefficient for v in top_recommendations]
            waterplane_coeffs = [current_coeffs.waterplane_coefficient] + [waterplane_calc.get_vessel_coefficients(v).waterplane_coefficient for v in top_recommendations]
            
            # Create comparison chart
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='Block Coefficient (Cb)',
                x=vessel_names,
                y=block_coeffs,
                marker_color='blue',
                opacity=0.7
            ))
            
            fig.add_trace(go.Bar(
                name='Waterplane Coefficient (Cw)',
                x=vessel_names,
                y=waterplane_coeffs,
                marker_color='green',
                opacity=0.7
            ))
            
            fig.update_layout(
                title="Hull Form Coefficients Comparison",
                xaxis_title="Vessel Type",
                yaxis_title="Coefficient Value",
                barmode='group',
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Waterplane analysis error: {e}")
            st.error("Note: Make sure vessel type is selected and all parameters are valid.")


def show_documentation():
    """Documentation section with equations and explanations"""
    st.header("📚 Documentation & Equations")
    
    # Create tabs for different documentation areas
    doc_tab1, doc_tab2, doc_tab3, doc_tab4 = st.tabs(["📐 Basic Equations", "🔬 Advanced Concepts", "📊 Stability Criteria", "📖 References"])
    
    with doc_tab1:
        st.subheader("Basic Stability Equations")
        
        st.markdown("""
        ### 1. Metacentric Height (GM)
        The fundamental stability parameter that determines if a ship is stable.
        """)
        
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"GM = KM - KG")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("""
        Where:
        - **GM** = Metacentric height (must be positive for stability)
        - **KM** = Metacenter height above keel
        - **KG** = Center of gravity above keel
        """)
        
        st.markdown("### 2. Metacenter Height (KM)")
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"KM = KB + BM")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 3. Center of Buoyancy (KB)")
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"KB = T \times (0.5 + 0.1 \times C_b)")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 4. Metacentric Radius (BM)")
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"BM = \frac{I}{V}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 5. Righting Arm (GZ)")
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"GZ = GM \times \sin(\theta)")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("""
        For small angles (< 15°), this simplified formula is accurate.
        For larger angles, more complex calculations are required.
        """)
    
    with doc_tab2:
        st.subheader("Advanced Stability Concepts")
        
        st.markdown("### 1. Cross-Curves of Stability")
        st.markdown("""
        Cross-curves show how stability changes with both heel angle and displacement.
        They are essential for:
        - Loading condition analysis
        - Damage stability assessment
        - Regulatory compliance
        """)
        
        st.markdown("### 2. Dynamic Stability")
        st.markdown("""
        Dynamic stability considers the energy required to heel the ship.
        """)
        
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"Work = \int_0^{\theta} GZ \times \cos(\theta) \, d\theta")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 3. Free Surface Effect")
        st.markdown("""
        Partially filled tanks reduce stability by creating a virtual rise in KG.
        """)
        
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"Free\ Surface\ Moment = \rho \times L \times \frac{B^3}{12}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 4. Wave Effects")
        st.markdown("""
        Waves can significantly affect stability, especially when:
        - Wave length ≈ ship length
        - Wave height is significant
        - Ship is in following seas
        """)
        
        st.markdown("### 5. Waterplane Calculations")
        st.markdown("""
        Advanced waterplane analysis considers different vessel types and their hull forms:
        """)
        
        st.markdown("**Vessel Type Coefficients:**")
        st.write("• **Fishing Vessel**: Cb ≈ 0.55, Cw ≈ 0.65")
        st.write("• **Cargo Ship**: Cb ≈ 0.75, Cw ≈ 0.85")
        st.write("• **Passenger Vessel**: Cb ≈ 0.65, Cw ≈ 0.80")
        st.write("• **Tug**: Cb ≈ 0.60, Cw ≈ 0.70")
        st.write("• **Naval Vessel**: Cb ≈ 0.50, Cw ≈ 0.75")
        
        st.markdown("**Waterplane Geometry:**")
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"Waterplane\ Area = L \times B \times C_w")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"I_L = \frac{B \times L^3}{12} \times C_w")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="equation-box">', unsafe_allow_html=True)
        st.latex(r"I_T = \frac{L \times B^3}{12} \times C_w")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with doc_tab3:
        st.subheader("Stability Criteria & Standards")
        
        st.markdown("### IMO Stability Requirements")
        
        col_criteria1, col_criteria2 = st.columns(2)
        
        with col_criteria1:
            st.markdown("**Intact Stability Criteria:**")
            st.write("• GM ≥ 0.15 m (minimum)")
            st.write("• GM ≥ 0.30 m (recommended)")
            st.write("• Righting arm ≥ 0.20 m at 30°")
            st.write("• Maximum righting arm ≥ 0.25 m")
            st.write("• Area under curve ≥ 0.055 m-rad to 30°")
        
        with col_criteria2:
            st.markdown("**Damage Stability Criteria:**")
            st.write("• GM ≥ 0.05 m after damage")
            st.write("• Range of stability ≥ 15°")
            st.write("• Maximum righting arm ≥ 0.10 m")
            st.write("• Area under curve ≥ 0.030 m-rad")
        
        st.markdown("### Stability Assessment")
        
        st.markdown("""
        | GM Range | Stability Status | Action Required |
        |----------|------------------|-----------------|
        | GM > 1.0 m | Excellent | None |
        | 0.3 m < GM ≤ 1.0 m | Good | Monitor loading |
        | 0.1 m < GM ≤ 0.3 m | Marginal | Reduce KG, check loading |
        | GM ≤ 0.1 m | Unstable | Immediate action required |
        """)
    
    with doc_tab4:
        st.subheader("References & Further Reading")
        
        st.markdown("### Textbooks")
        st.write("• **Principles of Naval Architecture** - SNAME")
        st.write("• **Ship Stability for Masters and Mates** - D.R. Derrett")
        st.write("• **Basic Ship Theory** - K.J. Rawson & E.C. Tupper")
        
        st.markdown("### International Standards")
        st.write("• **IMO Intact Stability Code**")
        st.write("• **SOLAS Chapter II-1**")
        st.write("• **MARPOL Annex I**")
        
        st.markdown("### Class Society Rules")
        st.write("• **Lloyd's Register**")
        st.write("• **American Bureau of Shipping**")
        st.write("• **Bureau Veritas**")
        st.write("• **DNV GL**")


def show_about():
    """About section with library information"""
    st.header("ℹ️ About ShiPy")
    
    st.markdown("""
    ## What is ShiPy?
    
    **ShiPy** is a comprehensive Python library for ship stability calculations, built from the ground up 
    using scientific computing libraries. It provides both basic and advanced stability analysis capabilities
    for marine engineers, naval architects, and maritime professionals.
    
    ## Key Features
    
    ✅ **Basic Stability Calculations**
    - Metacentric height (GM)
    - Center of gravity and buoyancy
    - Righting arm calculations
    - Stability curves
    
    ✅ **Advanced Analysis**
    - Cross-curves of stability
    - Dynamic stability assessment
    - Free surface effects
    - Wave effects on stability
    - Trim calculations
    
    ✅ **Visualization & Reporting**
    - Interactive stability curves
    - 3D cross-curves plots
    - Comprehensive stability reports
    - Real-time calculations
    
    ## Technical Details
    
    - **Built with:** Python 3.8+, NumPy, SciPy, Matplotlib, Plotly
    - **Architecture:** Object-oriented design with clear separation of concerns
    - **Accuracy:** Implements standard naval architecture formulas
    - **Extensibility:** Easy to add new calculations and features
    
    ## Use Cases
    
    - **Ship Design:** Stability analysis during design phase
    - **Loading Operations:** Real-time stability monitoring
    - **Regulatory Compliance:** IMO and class society requirements
    - **Education:** Naval architecture and marine engineering courses
    - **Research:** Stability studies and analysis
    
    ## Development Status
    
    This is a custom-built library that prioritizes:
    - **Transparency:** All calculations are visible and verifiable
    - **Accuracy:** Based on established naval architecture principles
    - **Usability:** Intuitive interface for marine professionals
    - **Flexibility:** Adaptable to various vessel types and conditions
    """)
    
    st.markdown("---")
    
    col_about1, col_about2 = st.columns(2)
    
    with col_about1:
        st.subheader("🚀 Getting Started")
        st.write("1. Install dependencies")
        st.write("2. Run the Streamlit app")
        st.write("3. Input ship parameters")
        st.write("4. Analyze stability results")
        st.write("5. Generate reports and plots")
    
    with col_about2:
        st.subheader("🔧 Technical Support")
        st.write("• Check the Documentation tab")
        st.write("• Review equation implementations")
        st.write("• Validate against known cases")
        st.write("• Contact development team")
        st.write("• Submit issues/feature requests")


if __name__ == "__main__":
    main() 