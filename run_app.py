#!/usr/bin/env python3
"""
ShiPy Streamlit App Launcher

This script launches the Streamlit web interface for ship stability calculations.
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit app"""
    
    # Check if streamlit is installed
    try:
        import streamlit
        print("✅ Streamlit is installed")
    except ImportError:
        print("❌ Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
        print("✅ Streamlit installed successfully")
    
    # Check if plotly is installed
    try:
        import plotly
        print("✅ Plotly is installed")
    except ImportError:
        print("❌ Plotly not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "plotly"])
        print("✅ Plotly installed successfully")
    
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Path to the Streamlit app
    app_path = os.path.join(script_dir, "streamlit_app.py")
    
    print("\n🚢 Launching ShiPy Ship Stability Calculator...")
    print("📱 The web interface will open in your browser")
    print("🔗 If it doesn't open automatically, go to: http://localhost:8501")
    print("\n💡 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", app_path,
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 ShiPy app stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error launching app: {e}")
        print("Try running manually with: streamlit run streamlit_app.py")

if __name__ == "__main__":
    main() 