# ShiPy - Custom Ship Stability Calculations

A comprehensive Python library for calculating ship stability parameters, built from the ground up using scientific computing libraries.

## Features

### Basic Stability Calculations
- **Metacentric Height (GM)** - Fundamental stability parameter
- **Center of Gravity (KG)** - Vertical position of ship's center of gravity
- **Center of Buoyancy (KB)** - Vertical position of buoyancy center
- **Metacenter Height (KM)** - Metacenter position above keel
- **Righting Arm (GZ)** - Stability moment arm at various heel angles

### Advanced Stability Analysis
- **Cross-Curves of Stability** - Stability across different displacements
- **Dynamic Stability** - Work done and stability energy analysis
- **Free Surface Effects** - Impact of partially filled tanks
- **Trim Calculations** - Longitudinal stability and trim angle
- **Wave Effects** - Stability analysis in wave conditions

### Visualization
- **Stability Curves** - Righting arm vs. heel angle plots
- **Cross-Curves** - Multi-dimensional stability visualization
- **3D Surface Plots** - Comprehensive stability mapping

## Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd ShiPy
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Launch the web interface:**
```bash
python run_app.py
```

Or run directly with Streamlit:
```bash
streamlit run streamlit_app.py
```

## Quick Start

### 🚀 Web Interface (Recommended)

1. **Launch the app:**
   ```bash
   python run_app.py
   ```

2. **Open your browser** to `http://localhost:8501`

3. **Input ship parameters** and get instant results

4. **View interactive charts** and detailed analysis

### 📊 Programmatic Usage

```python
from ship_stability import ShipStability, ShipGeometry

# Define ship geometry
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

# Calculate stability (assume KG = 2.5m)
KG = 2.5
results = stability.check_stability(KG)

print(f"Metacentric Height (GM): {results.GM:.3f} m")
print(f"Center of Gravity (KG): {results.KG:.3f} m")
print(f"Center of Buoyancy (KB): {results.KB:.3f} m")
```

### Advanced Stability Analysis

```python
from advanced_stability import AdvancedStability

# Create advanced calculator
advanced = AdvancedStability(geometry)

# Generate comprehensive report
report = advanced.comprehensive_stability_report(KG)

# Plot stability curve
advanced.plot_stability_curve(KG)

# Generate cross-curves
cross_curves = advanced.calculate_cross_curves(
    heel_angles=[0, 15, 30, 45, 60, 75, 90],
    displacement_range=(100, 140),
    steps=8
)
advanced.plot_cross_curves(cross_curves)
```

### 🌐 Web Interface Features

The Streamlit web interface provides:
- **Real-time calculations** as you adjust parameters
- **Interactive visualizations** with Plotly charts
- **Comprehensive documentation** with all equations
- **Multiple analysis tabs** for different stability aspects
- **Professional styling** with responsive design
- **Vessel type selection** with automatic coefficient calculation
- **Advanced waterplane analysis** for different hull forms

## Core Concepts

### Metacentric Height (GM)
The distance between the center of gravity (G) and the metacenter (M). A positive GM indicates stable equilibrium.

**Formula:** GM = KM - KG
- **KM** = Metacenter height above keel
- **KG** = Center of gravity above keel

### Righting Arm (GZ)
The horizontal distance between the center of gravity and the center of buoyancy, creating a restoring moment.

**Formula:** GZ = GM × sin(θ) (for small angles)
- **θ** = Heel angle in radians

### Stability Criteria
- **GM > 0.3m** - Recommended minimum for most vessels
- **GM > 0.1m** - Absolute minimum (marginal stability)
- **GM < 0.1m** - Unstable condition

## Mathematical Foundations

### Buoyancy Calculations
- **Volume Displacement:** V = Δ / (ρ × g)
- **Waterplane Area:** A = L × B × Cw
- **Center of Buoyancy:** KB = T × (0.5 + 0.1 × Cb)

### Stability Calculations
- **BM (Metacentric Radius):** BM = I / V
- **KM (Metacenter Height):** KM = KB + BM
- **GM (Metacentric Height):** GM = KM - KG

Where:
- **I** = Moment of inertia of waterplane
- **V** = Volume of displacement
- **Cb** = Block coefficient
- **Cw** = Waterplane coefficient

## Advanced Features

### Cross-Curves of Stability
Generate stability data across different displacements and heel angles for comprehensive analysis.

### Dynamic Stability
Calculate the work done by righting forces and assess dynamic stability characteristics.

### Free Surface Effects
Account for the stability reduction caused by partially filled tanks and free surfaces.

### Wave Effects
Analyze stability in wave conditions and determine critical wave heights.

### Vessel Type Analysis
Automatically calculate hull form coefficients based on vessel type:
- **Fishing Vessels**: Optimized for stability and efficiency
- **Cargo Ships**: High capacity with good seakeeping
- **Passenger Vessels**: Comfort and safety focused
- **Tugs**: Maneuverability and power
- **Naval Vessels**: Performance and survivability
- **Specialized Craft**: Custom applications

### Advanced Waterplane Calculations
Comprehensive waterplane analysis including:
- **Waterplane Geometry**: Area, centroid, moments of inertia
- **Hull Form Parameters**: Block, waterplane, prismatic coefficients
- **Metacentric Radius**: Transverse and longitudinal stability
- **Vessel Type Recommendations**: AI-powered coefficient matching

## Example Applications

### 1. Fishing Vessel Stability
```python
# Small fishing vessel analysis
fishing_vessel = ShipGeometry(
    length=15.0, beam=5.0, draft=1.5, depth=2.5,
    displacement=45, block_coefficient=0.55, waterplane_coefficient=0.65
)
```

### 2. Cargo Ship Analysis
```python
# Large cargo vessel analysis
cargo_ship = ShipGeometry(
    length=200.0, beam=32.0, draft=12.0, depth=18.0,
    displacement=50000, block_coefficient=0.75, waterplane_coefficient=0.85
)
```

### 3. Stability in Various Conditions
```python
# Analyze stability under different loading conditions
for KG in [3.0, 4.0, 5.0]:
    stability = advanced.check_stability(KG)
    print(f"KG={KG}m: GM={stability.GM:.3f}m")
```

## Validation and Testing

The library implements standard naval architecture formulas and can be validated against:
- **IMO Stability Criteria**
- **Class Society Rules**
- **Industry Standard Calculations**

## Contributing

Contributions are welcome! Areas for improvement include:
- More sophisticated hull form calculations
- Integration with CAD software
- Real-time stability monitoring
- Additional visualization options

## License

[Your License Here]

## References

- **Principles of Naval Architecture** - SNAME
- **IMO Intact Stability Code**
- **Marine Engineering Standards**
- **Naval Architecture Textbooks**

## Support

For questions and support, please open an issue in the repository or contact the development team. 