#!/usr/bin/env python

"""
AlFahim HQ Retail Location Analytics Dashboard
Run script to initialize data and launch the dashboard.
"""

import os
import subprocess
import sys

def check_dependencies():
    """Check if all required packages are installed"""
    try:
        import pandas
        import numpy
        import streamlit
        import folium
        import plotly
        import weasyprint
        import reportlab
        import sklearn
        print("✅ All required packages are installed.")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install required packages: pip install -r requirements.txt")
        return False

def generate_data():
    """Generate dummy data if it doesn't exist"""
    from data_loader import DummyDataGenerator
    
    print("Checking for existing data...")
    if not os.path.exists("data"):
        os.makedirs("data")
        print("Created data directory.")
    
    # Check if any data files exist
    data_files = [
        "data/demographics.csv",
        "data/foot_traffic.csv",
        "data/competitors.csv",
        "data/rental_rates.csv",
        "data/seasonal_factors.csv"
    ]
    
    if not any(os.path.exists(f) for f in data_files):
        print("Generating dummy data...")
        data_paths = DummyDataGenerator.save_data_to_csv()
        print("Generated dummy data files:")
        for name, path in data_paths.items():
            print(f" - {name}: {path}")
    else:
        print("Data files already exist.")

def launch_dashboard():
    """Launch the Streamlit dashboard"""
    print("Launching dashboard...")
    subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard.py"])

if __name__ == "__main__":
    print("="*50)
    print("AlFahim HQ - Retail Location Analytics Dashboard")
    print("="*50)
    
    if check_dependencies():
        generate_data()
        launch_dashboard() 