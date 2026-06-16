# AlFahim HQ - Retail Location Analytics Dashboard

A Python-based proof-of-concept (PoC) dashboard for AlFahim HQ—a retail apparel brand based in Bahrain—to help identify and rank the best potential new store locations across Bahrain using geospatial analytics and interactive visualizations.

## 📋 Overview

This dashboard application helps retail business decision-makers identify optimal store locations by analyzing:

- Demographic data (income, population density, retail spending)
- Foot traffic patterns at malls and shopping areas
- Competitor store locations and density
- Rental rates by district and property type
- Seasonal factors (tourism, events, etc.)

The system calculates an Opportunity Score for potential sites based on these factors, with configurable weights to prioritize what matters most to your business strategy.

## 🌟 Features

- **Interactive Maps**: Visualize potential sites, competitor density, foot traffic, and affluence metrics
- **Configurable Scoring**: Adjust weights for different metrics to match your business priorities
- **Spatial Clustering**: Identify retail hotspots and underserved areas
- **Detailed Analytics**: Compare sites, governorates, and metrics through interactive charts
- **Executive Reporting**: Generate PDF reports with key insights and recommendations
- **Built-in Data Generation**: Use dummy data generators for development and testing

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/alfahim-dashboard.git
   cd alfahim-dashboard
   ```

2. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

### Running the Dashboard

Launch the Streamlit dashboard:

```
streamlit run dashboard.py
```

The dashboard will open in your default web browser at `http://localhost:8501`.

## 📂 Project Structure

- **data_loader.py**: Data loading and dummy data generation utilities
- **analytics.py**: Metric calculation and site scoring algorithms
- **viz.py**: Visualization functions for maps and charts
- **dashboard.py**: Streamlit dashboard interface
- **report.py**: PDF report generation tools
- **data/**: Directory for data files (CSV format)

## 💻 Usage Guide

### Dashboard Controls

The dashboard includes several interactive controls:

1. **Metric Weights**: Adjust sliders to change the importance of each metric:
   - Affluence Index: Higher values prioritize locations with wealthier demographics
   - Foot Traffic: Higher values prioritize high pedestrian activity areas
   - Competitor Density: Values closer to 0 reduce penalty for competitive areas
   - Rental Burden: Values closer to 0 reduce penalty for high-rent districts
   - Seasonal Uplift: Higher values prioritize areas with strong seasonal tourism

2. **Governorate Filter**: Select specific governorates to focus analysis on

3. **Site Generation**: Adjust the number of potential sites to generate and analyze

4. **Clustering Options**: Enable/disable spatial clustering and adjust cluster parameters

### Interpreting Results

The dashboard presents results in several ways:

- **Interactive Map**: Shows potential sites as circles, sized and colored by opportunity score
- **Top Sites Table**: Lists the highest-scoring sites with key metrics
- **Metric Analysis**: Shows correlations and patterns across different metrics
- **Executive Summary**: Auto-generated insights about the top locations

### Generating Reports

You can generate PDF reports for stakeholders:

```python
from data_loader import DataLoader
from analytics import LocationAnalytics
from report import ReportGenerator

# Load data
data = DataLoader.load_all_data()

# Run analytics
analytics = LocationAnalytics(data)
analytics.compute_all_metrics()
potential_sites = analytics.generate_potential_sites(20)
site_scores = analytics.compute_opportunity_score(potential_sites)

# Generate report
report_gen = ReportGenerator(data, site_scores)
report_path = report_gen.generate_report_reportlab("alfahim_location_report.pdf")
print(f"Report generated: {report_path}")
```

## 🔄 Using Real Data

While this PoC uses dummy data generators, it's designed to easily integrate with real data sources:

### Replacing Dummy Data

1. Place your real data CSV files in the `data/` directory:
   - demographics.csv: District-level demographic data
   - foot_traffic.csv: Foot traffic data for shopping areas
   - competitors.csv: Competitor store location data
   - rental_rates.csv: Rental rate data by district
   - seasonal_factors.csv: Seasonal events and tourism data

2. Ensure your CSV files include all required columns (review the dummy data generators in `data_loader.py`)

### Connecting to APIs

To connect to real APIs (Google Maps, property listing sites, etc.):

1. Create an `.env` file with your API keys:
   ```
   GOOGLE_MAPS_API_KEY=your_key_here
   ```

2. Modify the DataLoader class in `data_loader.py` to fetch data from these APIs instead of using the dummy generators

## ⚙️ Configuration Options

You can customize the dashboard's behavior by modifying:

### Site Generation Parameters

Adjust parameters in `analytics.py` to change how potential sites are generated:

```python
# Generate more sites in high-traffic areas
potential_sites = analytics.generate_potential_sites(
    n_sites=30,  # Number of sites to generate
)
```

### Scoring Weights

Adjust the weights in the dashboard UI or programmatically:

```python
analytics.set_weights({
    'affluence_index': 0.4,       # Higher weight on affluence
    'foot_traffic_intensity': 0.3,
    'competitor_density': -0.1,   # Lower penalty for competition
    'rental_burden': -0.15,
    'seasonal_uplift': 0.05
})
```

### Clustering Settings

Modify clustering parameters in `analytics.py`:

```python
# Change clustering behavior
clustered_sites = analytics.cluster_locations(
    site_scores,
    method='kmeans',  # 'kmeans' or 'dbscan'
    n_clusters=7      # Number of clusters for KMeans
)
```

## 🔍 Advanced Usage

### Custom Metrics

You can add custom metrics to the opportunity score calculation:

1. Create a new method in the `LocationAnalytics` class in `analytics.py`
2. Update the `compute_all_metrics` method to include your new metric
3. Add the new metric and its weight to the `weights` dictionary

### Extending Visualizations

To add new visualization types:

1. Add new visualization methods in the `LocationVisualizer` class in `viz.py`
2. Update the dashboard in `dashboard.py` to include your new visualizations

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Contact

For any questions or feedback, please contact [your contact information].

---

*This is a proof-of-concept application using generated dummy data. For actual business use, replace with real data sources.*
