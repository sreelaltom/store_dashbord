import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from folium import plugins
from streamlit_folium import folium_static
import json
from typing import Dict, List, Tuple, Any
import datetime
import networkx as nx
from mlxtend.frequent_patterns import apriori, association_rules
# ...existing imports...
from data_loader import DataLoader
from analytics import LocationAnalytics
from viz import LocationVisualizer

class Dashboard:
    """Dashboard for visualizing data and analysis results."""
    
    def __init__(self, data_manager):
        """Initialize Dashboard with data manager."""
        self.data_manager = data_manager
        self._set_page_config()
        self._set_page_styles()
        
        # Initialize the visualizer with data from the data manager
        self.visualizer = LocationVisualizer(data_manager.data, data_manager.site_scores)
        
    def _set_page_config(self):
        """Set Streamlit page configuration."""
        st.set_page_config(
            page_title="Al Fahim Location Intelligence Dashboard",
            page_icon="🏪",
            layout="wide",
            initial_sidebar_state="expanded",
            menu_items={
                'About': "# Al Fahim Group Location Intelligence Dashboard\nPowered by Streamlit and Machine Learning"
            }
        )
    
    def run(self):
        """Execute the dashboard application"""
        # Add settings to sidebar
        self._show_sidebar_settings()
        
        # Set the title with custom styling
        st.markdown(
            """
            <h1 class='dashboard-title'>Al Fahim Group - Location Intelligence Dashboard</h1>
            <p class='dashboard-subtitle'>Retail Location Analysis and Opportunity Scoring</p>
            """, 
            unsafe_allow_html=True
        )
        
        # Create main tabs
        tabs = st.tabs(["Summary", "Map Explorer", "Data Analysis", "Product Bundling"])
        
        # Summary tab
        with tabs[0]:
            self._show_summary_tab()
        
        # Map Explorer tab
        with tabs[1]:
            self._show_map_explorer_tab()
        
        # Data Analysis tab
        with tabs[2]:
            self._show_analysis_tab()
            
        # Product Bundling tab
        with tabs[3]:
            self._show_product_bundling_tab()

        # Add footer
        st.markdown(
            """
            <div class='footer'>
                <p>© 2023 Al Fahim Group. Location Intelligence Dashboard v1.0</p>
            </div>
            """, unsafe_allow_html=True)
        
    def _show_product_bundling_tab(self):
        """Display the Product Bundling Dashboard tab."""
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2>🚗 Product Bundling Analysis</h2>', unsafe_allow_html=True)

        # Sidebar configuration
        with st.sidebar:
            st.header("⚙️ Bundle Analysis Settings")
            use_sample = st.checkbox("Use Sample Data", value=True)
            if not use_sample:
                uploaded_file = st.file_uploader("Upload Transaction Data (CSV)", type="csv")
            min_support = st.slider("Minimum Support", 0.005, 0.1, 0.01, step=0.005)
            min_confidence = st.slider("Minimum Confidence", 0.1, 1.0, 0.5, step=0.05)

        # Load and process data
        df = self._load_bundle_data(use_sample, uploaded_file if 'uploaded_file' in locals() else None)
        
        if df is not None:
            st.subheader("📊 Transaction Data Preview")
            st.dataframe(df.head(), use_container_width=True)

            if st.button("🔍 Analyze Bundles"):
                with st.spinner("Analyzing product bundles..."):
                    try:
                        frequent_itemsets, rules = self._analyze_bundles(df, min_support, min_confidence)
                        self._display_bundle_results(frequent_itemsets, rules)
                    except Exception as e:
                        st.error(f"Error analyzing bundles: {str(e)}")

        # Close the product bundling section container
        st.markdown('</div>', unsafe_allow_html=True)

    def _load_bundle_data(self, use_sample: bool, uploaded_file=None) -> pd.DataFrame:
        """Load transaction data for bundle analysis."""
        if use_sample:
            return self._generate_sample_data()
        elif uploaded_file is not None:
            try:
                return pd.read_csv(uploaded_file)
            except Exception as e:
                st.error(f"Error loading file: {str(e)}")
                return None
        return None
    
    def _generate_sample_data(self, n_transactions=10000):
        """Generate sample transaction data."""
        np.random.seed(42)
        items = ['SUV', 'Sedan', 'Luxury_Car', 'Roof_Rack', 'Premium_Audio', 
                 'Dash_Cam', 'Extended_Warranty', 'Maintenance_Plan', 'Ceramic_Coating']
        
        data = []
        for _ in range(n_transactions):
            transaction = np.zeros(len(items), dtype=int)
            car_choice = np.random.choice(['SUV', 'Sedan', 'Luxury_Car'], p=[0.4, 0.4, 0.2])
            
            if car_choice == 'SUV':
                transaction[0] = 1
                if np.random.rand() < 0.6: transaction[3] = 1
                if np.random.rand() < 0.6: transaction[6] = 1
            elif car_choice == 'Sedan':
                transaction[1] = 1
                if np.random.rand() < 0.5: transaction[5] = 1
                if np.random.rand() < 0.5: transaction[7] = 1
            else:  # Luxury_Car
                transaction[2] = 1
                if np.random.rand() < 0.7: transaction[4] = 1
                if np.random.rand() < 0.7: transaction[8] = 1
            
            data.append(transaction)
        
        return pd.DataFrame(data, columns=items)

    def _analyze_bundles(self, df: pd.DataFrame, min_support: float, min_confidence: float):
        """Run bundle analysis using Apriori algorithm."""
        frequent_itemsets = apriori(df, min_support=min_support, use_colnames=True)
        rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1.0)
        rules = rules[rules['confidence'] >= min_confidence]
        rules = rules.sort_values(['lift', 'confidence'], ascending=False)
        return frequent_itemsets, rules

    def _display_bundle_results(self, frequent_itemsets: pd.DataFrame, rules: pd.DataFrame):
        """Display bundle analysis results."""
        st.subheader("🔗 Frequent Product Bundles")
        if not frequent_itemsets.empty:
            frequent_itemsets['itemsets'] = frequent_itemsets['itemsets'].apply(lambda x: ', '.join(x))
            st.dataframe(frequent_itemsets[['itemsets', 'support']], use_container_width=True)
            
            # Create network visualization
            if not rules.empty:
                st.subheader("🌐 Bundle Network")
                self._create_bundle_network(rules)

    def _create_bundle_network(self, rules: pd.DataFrame):
        """Create and display network visualization of bundles."""
        G = nx.DiGraph()
        for _, row in rules.iterrows():
            G.add_edge(
                ', '.join(row['antecedents']), 
                ', '.join(row['consequents']), 
                weight=row['lift']
            )
        
        # Create network graph using plotly
        pos = nx.spring_layout(G)
        edge_x, edge_y = [], []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        node_x, node_y = [], []
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=[str(node) for node in G.nodes()],
            marker=dict(
                size=10,
                line_width=2
            )
        )
        
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40)
                       ))
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _set_custom_theme(self):
        """Apply custom CSS styling to the dashboard"""
        st.markdown("""
        <style>
        /* General styling */
        .stApp {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        /* Header styling */
        h1 {
            color: #2c3e50;
            padding-bottom: 15px;
            border-bottom: 2px solid #e0e0e0;
        }
        
        h2 {
            color: #34495e;
            padding-top: 10px;
        }
        
        h3 {
            color: #3498db;
        }
        
        /* Card styling for sections */
        .card {
            border-radius: 8px;
            border: 1px solid #e0e0e0;
            padding: 20px;
            margin-bottom: 20px;
            background-color: white;
            box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);
        }
        
        /* Metric styling */
        .metric-container {
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        
        .metric-card {
            background-color: white;
            border-radius: 5px;
            padding: 15px;
            min-width: 120px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.12);
            text-align: center;
        }
        
        .metric-value {
            font-size: 24px;
            font-weight: bold;
            color: #2980b9;
        }
        
        .metric-label {
            font-size: 14px;
            color: #7f8c8d;
        }
        
        /* Sidebar styling */
        .css-1d391kg, .css-1aumxhk, [data-testid="stSidebar"] {
            background-color: var(--bg-secondary);
            border-right: 1px solid var(--border);
        }
        
        [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4 {
            color: var(--text-primary);
        }
        
        [data-testid="stSidebar"] p {
            color: var(--text-secondary);
        }
        
        /* Footer */
        .footer {
            text-align: center;
            padding: 20px 0;
            color: #7f8c8d;
            font-size: 12px;
            border-top: 1px solid #e0e0e0;
            margin-top: 20px;
        }
        
        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 2px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 4px 4px 0px 0px;
        }

        .stTabs [aria-selected="true"] {
            background-color: #e6f3ff;
        }
        </style>
        """, unsafe_allow_html=True)
    
    def _show_map_tab(self):
        """Show the interactive map tab"""
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2>📍 Interactive Location Map</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Map type selector 
            map_type = st.radio(
                "Map visualization type:", 
                ["Opportunity Score", "Affluence", "Foot Traffic", "Rental Rates"],
                horizontal=True,
                key="map_type_selector"
            )
            
            # Map style selector
            map_style = st.select_slider(
                "Map style:",
                options=["OpenStreetMap", "CartoDB positron", "CartoDB dark_matter", "Stamen Terrain", "Stamen Toner"],
                value="CartoDB positron",
                key="map_style_selector"
            )
            
            # Map visualization based on selected type
            if map_type == "Opportunity Score":
                # Additional options for opportunity map
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    show_competitors = st.checkbox("Show competitors", value=True)
                with col_b:
                    show_malls = st.checkbox("Show shopping areas", value=True)
                with col_c:
                    show_heatmap = st.checkbox("Show foot traffic heatmap", value=False)
                
                map_html = self.visualizer.create_opportunity_map(
                    default_style=map_style,
                    show_competitors=show_competitors,
                    show_malls=show_malls,
                    show_heatmap=show_heatmap
                )
            elif map_type == "Affluence":
                map_html = self.visualizer.create_choropleth_map(
                    "affluence_index",
                    default_style=map_style
                )
            elif map_type == "Foot Traffic":
                map_html = self.visualizer.create_choropleth_map(
                    "foot_traffic_score",
                    default_style=map_style
                )
            else:  # Rental Rates
                map_html = self.visualizer.create_choropleth_map(
                    "rental_rate_bhdinar_sqm",
                    default_style=map_style
                )
            
            # Display the map
            folium_static(map_html, width=800, height=500)
        
        with col2:
            st.markdown('<h3>Map Legend</h3>', unsafe_allow_html=True)
            st.markdown("""
            <div style="font-size: 14px;">
            <p><strong>🔵 Blue Markers</strong>: Potential store locations</p>
            <p><strong>🟢 Green Markers</strong>: Existing shopping areas</p>
            <p><strong>🔴 Red Markers</strong>: Competitor locations</p>
            <p><strong>Color Gradient</strong>: Darker colors indicate higher values</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown('<h3>Map Guide</h3>', unsafe_allow_html=True)
            st.markdown("""
            <div style="font-size: 14px; background-color: #f8f9f9; padding: 10px; border-radius: 5px;">
            <p>• Click on any marker to see detailed information</p>
            <p>• Use the controls in the top-left to zoom in/out</p>
            <p>• Toggle visibility using the layer control</p>
            <p>• Click the fullscreen button to expand the map</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown('<h3>Map Insights</h3>', unsafe_allow_html=True)
            if map_type == "Opportunity Score":
                st.info("This map highlights potential store locations ranked by opportunity score. Higher scores (darker colors) indicate more promising locations based on your selected criteria.")
            elif map_type == "Affluence":
                st.info("This map shows the affluence distribution across Bahrain. Darker areas indicate higher affluence levels, which can indicate higher purchasing power.")
            elif map_type == "Foot Traffic":
                st.info("This map visualizes foot traffic patterns. Darker areas indicate higher foot traffic, which could mean more potential customers.")
            else:  # Rental Rates
                st.info("This map displays rental rates across different areas. Consider the balance between desirable locations and cost-effectiveness.")
        
        st.markdown('</div>', unsafe_allow_html=True)

    def _show_top_sites_tab(self, site_scores):
        """Show the top sites tab with ranked potential locations"""
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2>🏆 Top Potential Store Locations</h2>', unsafe_allow_html=True)
        
        # Display top sites by opportunity score
        top_n = st.slider("Number of top locations to display:", min_value=5, max_value=50, value=10)
        
        # Sort the sites by opportunity score
        sorted_sites = site_scores.sort_values(by="opportunity_score", ascending=False).head(top_n).reset_index(drop=True)
        
        # Display sites in a more visual way
        for idx, site in sorted_sites.iterrows():
            score = site["opportunity_score"]
            score_pct = min(100, max(0, int(score * 100)))
            
            # Create columns for each site entry
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                # Site rank and score
                st.markdown(f"""
                <div style="text-align: center; margin-top: 10px;">
                    <h3 style="margin: 0; color: {'#2ecc71' if score_pct > 75 else '#f39c12' if score_pct > 50 else '#e74c3c'};">
                        #{idx+1}
                    </h3>
                    <div class="metric-value" style="color: {'#2ecc71' if score_pct > 75 else '#f39c12' if score_pct > 50 else '#e74c3c'};">
                        {score_pct}%
                    </div>
                    <div class="metric-label">Opportunity Score</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                # Site details
                st.markdown(f"""
                <div style="padding: 10px; border-left: 4px solid {'#2ecc71' if score_pct > 75 else '#f39c12' if score_pct > 50 else '#e74c3c'};">
                    <div><strong>Location:</strong> {site['district']}</div>
                    <div><strong>Coordinates:</strong> {site['latitude']:.4f}, {site['longitude']:.4f}</div>
                    <div><strong>Affluence Index:</strong> {site['affluence_index']:.2f}</div>
                    <div><strong>Foot Traffic:</strong> {site['foot_traffic_score']:.2f}</div>
                    <div><strong>Rental Rate:</strong> {site['rental_rate_bhdinar_sqm']:.2f} BHD/m²</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                # Create a mini map for this site
                mini_map = folium.Map(
                    location=[site['latitude'], site['longitude']], 
                    zoom_start=13,
                    width=150,
                    height=150
                )
                folium.Marker(
                    [site['latitude'], site['longitude']],
                    popup=site['district'],
                    icon=folium.Icon(color='blue', icon='info-sign')
                ).add_to(mini_map)
                folium_static(mini_map, width=150, height=150)
            
            st.markdown('<hr style="margin: 10px 0;">', unsafe_allow_html=True)
        
        # Add a download button for the top sites
        csv = sorted_sites.to_csv(index=False)
        st.download_button(
            label="Download Top Sites Data",
            data=csv,
            file_name="top_potential_sites.csv",
            mime="text/csv",
            help="Download the data for the top potential store locations"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def _show_metrics_tab(self, site_scores: pd.DataFrame):
        """Display metrics and insights about the data"""
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2>📊 Market Analysis & Metrics</h2>', unsafe_allow_html=True)
        
        # Create three columns for the KPI metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Calculate average opportunity score
            avg_score = site_scores['opportunity_score'].mean()
            st.markdown(
                f"""
                <div class="metric-container">
                    <div class="metric-label">Average Opportunity Score</div>
                    <div class="metric-value">{avg_score:.2f}</div>
                    <div class="metric-desc">across all potential locations</div>
                </div>
                """, 
                unsafe_allow_html=True
            )
        
        with col2:
            # Calculate number of high opportunity sites
            high_opp_sites = len(site_scores[site_scores['opportunity_score'] > 0.7])
            st.markdown(
                f"""
                <div class="metric-container">
                    <div class="metric-label">High Opportunity Locations</div>
                    <div class="metric-value">{high_opp_sites}</div>
                    <div class="metric-desc">sites with score above 0.7</div>
                </div>
                """, 
                unsafe_allow_html=True
            )
            
        with col3:
            # Calculate average affluence index
            avg_affluence = site_scores['affluence_index'].mean()
            st.markdown(
                f"""
                <div class="metric-container">
                    <div class="metric-label">Average Affluence Index</div>
                    <div class="metric-value">{avg_affluence:.2f}</div>
                    <div class="metric-desc">across evaluated areas</div>
                </div>
                """, 
                unsafe_allow_html=True
            )
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # Distribution charts
        st.markdown('<h3>Metric Distributions</h3>', unsafe_allow_html=True)
        
        # Create tabs for different distribution charts
        dist_tab1, dist_tab2, dist_tab3 = st.tabs(["Opportunity Scores", "Regional Analysis", "Cost Analysis"])
        
        with dist_tab1:
            # Create opportunity score histogram
            fig = px.histogram(
                site_scores, 
                x='opportunity_score',
                nbins=20,
                color_discrete_sequence=['#3498db'],
                opacity=0.7,
                marginal='box',
                title='Distribution of Opportunity Scores'
            )
            fig.update_layout(
                xaxis_title='Opportunity Score',
                yaxis_title='Number of Locations',
                bargap=0.1,
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Add insights about the distribution
            st.info(f"""
            **Distribution Insights:**
            - The average opportunity score is {avg_score:.2f}
            - {high_opp_sites} locations ({(high_opp_sites/len(site_scores)*100):.1f}%) have scores above 0.7
            - This suggests a {'good' if avg_score > 0.6 else 'moderate' if avg_score > 0.4 else 'limited'} 
              number of promising locations for new stores
            """)
            
        with dist_tab2:
            # Regional analysis - box plot by region
            fig = px.box(
                site_scores, 
                x='governorate', 
                y='opportunity_score',
                color='governorate',
                title='Opportunity Scores by Region',
                points='all'
            )
            fig.update_layout(
                xaxis_title='Region',
                yaxis_title='Opportunity Score',
                showlegend=False,
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Find best region
            region_avg = site_scores.groupby('governorate')['opportunity_score'].mean().sort_values(ascending=False)
            best_region = region_avg.index[0]
            best_score = region_avg.iloc[0]
            
            # Add insights about regional differences
            st.info(f"""
            **Regional Insights:**
            - {best_region} has the highest average opportunity score ({best_score:.2f})
            - There is {'significant' if region_avg.max() - region_avg.min() > 0.3 else 'moderate' if region_avg.max() - region_avg.min() > 0.1 else 'minimal'} 
              variation in scores between regions
            - Consider focusing expansion efforts in {best_region} region
            """)
            
        with dist_tab3:
            # Cost vs opportunity analysis - scatter plot
            fig = px.scatter(
                site_scores, 
                x='rental_rate_bhdinar_sqm', 
                y='opportunity_score',
                color='affluence_index',
                size='foot_traffic_score',
                hover_name='district',
                title='Opportunity Score vs. Rental Cost',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(
                xaxis_title='Rental Rate (BHD/m²)',
                yaxis_title='Opportunity Score',
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Add cost analysis insights
            correlation = site_scores['rental_rate_bhdinar_sqm'].corr(site_scores['opportunity_score'])
            st.info(f"""
            **Cost Analysis Insights:**
            - The correlation between rental rates and opportunity scores is {correlation:.2f}
            - This suggests {'a strong' if abs(correlation) > 0.7 else 'a moderate' if abs(correlation) > 0.3 else 'a weak'} 
              relationship between cost and potential
            - Look for locations in the upper left quadrant of the chart for the best value 
              (high opportunity with lower costs)
            """)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # Trends and Patterns section
        st.markdown('<h3>Market Trends & Patterns</h3>', unsafe_allow_html=True)
        
        # Create two columns for the trends section
        trend_col1, trend_col2 = st.columns(2)
        
        with trend_col1:
            # Show correlation heatmap
            corr_data = site_scores[['opportunity_score', 'affluence_index', 
                                     'foot_traffic_score', 'rental_rate_bhdinar_sqm']].corr()
            
            fig = px.imshow(
                corr_data,
                text_auto='.2f',
                color_continuous_scale='RdBu_r',
                title='Correlation Between Key Metrics'
            )
            fig.update_layout(template='plotly_white')
            st.plotly_chart(fig, use_container_width=True)
        
        with trend_col2:
            # Key driver analysis - what factors most influence opportunity score
            feature_importance = pd.DataFrame({
                'Feature': ['Affluence', 'Foot Traffic', 'Rental Rate', 'Competitor Density'],
                'Importance': [0.35, 0.30, 0.20, 0.15]  # Example values - would be calculated from the model
            })
            
            fig = px.bar(
                feature_importance, 
                x='Importance', 
                y='Feature',
                orientation='h',
                color='Importance',
                color_continuous_scale='Viridis',
                title='Drivers of Opportunity Score'
            )
            fig.update_layout(
                xaxis_title='Relative Importance',
                yaxis_title=None,
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Add recommendations section
        st.markdown('<h3>Strategic Recommendations</h3>', unsafe_allow_html=True)
        
        # Create recommendations based on data analysis
        st.markdown("""
        <div style="background-color: #f0f7fd; border-left: 5px solid #3498db; padding: 15px; border-radius: 5px;">
            <h4 style="margin-top: 0;">Primary Recommendations</h4>
            <ul>
                <li><strong>Focus on High-Value Areas:</strong> Prioritize locations with scores above 0.7 for immediate consideration.</li>
                <li><strong>Balance Cost and Opportunity:</strong> The most expensive locations don't always offer the best return potential.</li>
                <li><strong>Regional Strategy:</strong> Consider a phased approach starting with the highest-performing regions.</li>
                <li><strong>Competitive Positioning:</strong> Areas with moderate competitor presence often offer good balance of foot traffic and less saturation.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def _show_summary_tab(self):
        """Display the summary tab with key metrics and top sites"""
        st.markdown('<div class="summary-container">', unsafe_allow_html=True)
        st.markdown('<h2>Dashboard Summary</h2>', unsafe_allow_html=True)
        
        # Get summary metrics from data manager
        summary_metrics = self.data_manager.get_summary_metrics()
        
        # Display key metrics in a row
        cols = st.columns(4)
        
        with cols[0]:
            st.metric(
                "Total Potential Sites",
                summary_metrics.get("total_sites", 0),
                delta=None
            )
        
        with cols[1]:
            st.metric(
                "High Opportunity Sites",
                summary_metrics.get("high_opportunity_sites", 0),
                delta=summary_metrics.get("high_opportunity_change", "+0")
            )
        
        with cols[2]:
            st.metric(
                "Existing Stores",
                summary_metrics.get("existing_stores", 0),
                delta=None
            )
        
        with cols[3]:
            st.metric(
                "Average Opportunity Score",
                f"{summary_metrics.get('avg_opportunity_score', 0):.2f}",
                delta=summary_metrics.get("avg_score_change", "+0.00")
            )
        
        # Create two columns for top sites and chart
        col1, col2 = st.columns([3, 2])
        
        with col1:
            st.markdown('<h3>Top Opportunity Sites</h3>', unsafe_allow_html=True)
            
            # Get top sites data
            top_sites = self.data_manager.get_top_sites(limit=5)
            
            # Format data for display
            if not top_sites.empty:
                for i, (_, site) in enumerate(top_sites.iterrows(), 1):
                    with st.container():
                        st.markdown(
                            f"""
                            <div class="top-site-card">
                                <div class="site-rank">{i}</div>
                                <div class="site-details">
                                    <h4>{site['site_name']}</h4>
                                    <p>Governorate: {site['governorate']}</p>
                                    <div class="site-score">
                                        Score: <span class="score-value">{site['opportunity_score']:.2f}</span>
                                    </div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
            else:
                st.info("No site data available")
        
        with col2:
            st.markdown('<h3>Opportunity by Governorate</h3>', unsafe_allow_html=True)
            
            # Get governorate data
            gov_data = self.data_manager.get_governorate_summary()
            
            # Create pie chart
            if not gov_data.empty:
                fig = px.pie(
                    gov_data,
                    values='opportunity_score',
                    names='governorate',
                    title='Average Opportunity by Region',
                    color_discrete_sequence=px.colors.sequential.Viridis
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No governorate data available")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def _generate_report_pdf(self):
        """Generate a PDF report of the analysis"""
        # This is a placeholder for actual PDF generation
        # In a real implementation, you would use a library like ReportLab or pdfkit
        # to generate a proper PDF report
        
        # For now, we'll return a sample PDF byte string
        return b'%PDF-1.4 sample pdf content'

    def _set_page_styles(self):
        """Set custom CSS styles for the dashboard"""
        st.markdown("""
        <style>
        /* Dark theme colors */
        :root {
            --bg-primary: #121212;
            --bg-secondary: #1e1e1e;
            --bg-card: #2d2d2d;
            --text-primary: #ffffff;
            --text-secondary: #b3b3b3;
            --accent: #0d9488;
            --border: #424242;
        }
        
        /* Main container styling */
        .main, .block-container, .stApp {
            background-color: var(--bg-primary);
            color: var(--text-primary);
        }
        
        /* Card styling */
        .card {
            background-color: var(--bg-card);
            border-radius: 10px;
            padding: 25px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
            margin-bottom: 20px;
            border: 1px solid var(--border);
        }
        
        /* Metric highlights styling */
        .highlight-container {
            display: flex;
            background-color: var(--bg-secondary);
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
            height: 100%;
            min-height: 120px;
            border: 1px solid var(--border);
        }
        
        .highlight-icon {
            font-size: 28px;
            margin-right: 15px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--accent);
        }
        
        .highlight-content {
            display: flex;
            flex-direction: column;
        }
        
        .highlight-title {
            font-size: 14px;
            color: var(--text-secondary);
            margin-bottom: 5px;
        }
        
        .highlight-value {
            font-size: 24px;
            font-weight: bold;
            color: var(--text-primary);
            margin-bottom: 5px;
        }
        
        .highlight-desc {
            font-size: 12px;
            color: var(--text-secondary);
        }
        
        /* Summary text styling */
        .summary-text p {
            font-size: 16px;
            line-height: 1.6;
            color: var(--text-primary);
            margin-bottom: 15px;
        }
        
        .summary-text ul {
            margin-left: 20px;
            margin-bottom: 15px;
        }
        
        .summary-text li {
            margin-bottom: 5px;
            color: var(--text-primary);
        }
        
        /* Header styling */
        h1 {
            color: var(--accent);
            font-size: 32px;
            margin-bottom: 20px;
        }
        
        h2 {
            color: var(--text-primary);
            font-size: 24px;
            margin-bottom: 15px;
            border-bottom: 2px solid var(--border);
            padding-bottom: 10px;
        }
        
        h3 {
            color: var(--text-primary);
            font-size: 20px;
            margin-top: 25px;
            margin-bottom: 15px;
        }
        
        .dashboard-title {
            color: var(--accent);
            font-size: 32px;
            text-align: center;
            margin-bottom: 5px;
        }
        
        .dashboard-subtitle {
            color: var(--text-secondary);
            font-size: 16px;
            text-align: center;
            margin-bottom: 25px;
        }
        
        /* Table styling */
        .dataframe {
            border-collapse: collapse;
            width: 100%;
            border: 1px solid var(--border);
            font-size: 14px;
            background-color: var(--bg-secondary);
        }
        
        .dataframe th {
            background-color: var(--bg-primary);
            color: var(--text-primary);
            padding: 12px;
            text-align: left;
            border: 1px solid var(--border);
        }
        
        .dataframe td {
            padding: 12px;
            border: 1px solid var(--border);
            color: var(--text-primary);
        }
        
        .dataframe tr:nth-child(even) {
            background-color: var(--bg-card);
        }
        
        /* Map container styling */
        .map-container {
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
            background-color: var(--bg-card);
            padding: 20px;
            border: 1px solid var(--border);
        }
        
        /* Form styling */
        .stSlider > div > div {
            background-color: var(--accent);
        }
        
        .stButton>button {
            background-color: var(--accent);
            color: white;
            border-radius: 5px;
            border: none;
            padding: 8px 16px;
            font-weight: 500;
        }
        
        .stButton>button:hover {
            background-color: #2563eb;
        }
        
        /* Sidebar styling */
        .css-1d391kg, .css-1aumxhk, [data-testid="stSidebar"] {
            background-color: var(--bg-secondary);
            border-right: 1px solid var(--border);
        }
        
        [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4 {
            color: var(--text-primary);
        }
        
        [data-testid="stSidebar"] p {
            color: var(--text-secondary);
        }
        
        /* Override Streamlit's default styling */
        div[data-testid="stVerticalBlock"] {
            padding-top: 0.5rem;
            padding-bottom: 0.5rem;
        }
        
        /* Custom tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 5px;
            background-color: var(--bg-secondary);
        }

        .stTabs [data-baseweb="tab"] {
            height: 50px;
            background-color: var(--bg-secondary);
            border-radius: 5px 5px 0 0;
            padding: 10px 20px;
            border: none;
            color: var(--text-secondary);
        }

        .stTabs [aria-selected="true"] {
            background-color: var(--bg-card);
            border-top: 3px solid var(--accent);
            color: var(--text-primary);
        }
        
        /* Override Streamlit's metric style */
        div[data-testid="stMetric"] {
            background-color: var(--bg-card);
            padding: 15px;
            border-radius: 8px;
            border: 1px solid var(--border);
        }
        
        div[data-testid="stMetricLabel"] {
            color: var(--text-secondary) !important;
        }
        
        div[data-testid="stMetricValue"] {
            color: var(--text-primary) !important;
        }
        
        div[data-testid="stMetricDelta"] {
            color: #10b981 !important;
        }
        
        /* Card styling */
        .top-site-card {
            display: flex;
            background-color: var(--bg-secondary);
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 15px;
            border: 1px solid var(--border);
        }
        
        .site-rank {
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            font-weight: bold;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background-color: var(--accent);
            color: white;
            margin-right: 15px;
        }
        
        .site-details {
            flex: 1;
        }
        
        .site-details h4 {
            margin: 0;
            color: var(--text-primary);
        }
        
        .site-details p {
            margin: 5px 0;
            color: var(--text-secondary);
        }
        
        .site-score {
            margin-top: 5px;
            color: var(--text-secondary);
        }
        
        .score-value {
            font-weight: bold;
            color: var(--accent);
        }
        
        /* Footer styling */
        .footer {
            text-align: center;
            padding: 20px 0;
            color: var(--text-secondary);
            font-size: 12px;
            border-top: 1px solid var(--border);
            margin-top: 20px;
        }
        </style>
        """, unsafe_allow_html=True)

    def _show_map_explorer_tab(self):
        """Display the interactive map explorer tab"""
        st.markdown('<div class="map-container">', unsafe_allow_html=True)
        st.markdown('<h2>Interactive Location Map</h2>', unsafe_allow_html=True)
        
        # Create two columns - one for filters, one for the map
        col1, col2 = st.columns([1, 3])
        
        with col1:
            st.markdown('<div class="filter-panel">', unsafe_allow_html=True)
            st.markdown('<h3>Map Filters</h3>', unsafe_allow_html=True)
            
            # Add governorate filter
            governorates = self.data_manager.get_governorates()
            selected_governorates = st.multiselect(
                "Governorates",
                options=governorates,
                default=governorates
            )
            
            # Add score threshold filter
            min_score = st.slider(
                "Min. Opportunity Score",
                min_value=0.0,
                max_value=1.0,
                value=0.5,
                step=0.05
            )
            
            # Add layer toggles
            st.markdown('<h4>Map Layers</h4>', unsafe_allow_html=True)
            show_existing = st.checkbox("Existing Stores", value=True)
            show_potential = st.checkbox("Potential Sites", value=True)
            show_competitors = st.checkbox("Competitors", value=True)
            show_heatmap = st.checkbox("Population Density", value=False)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            # Get the filtered site data
            sites_data = self.data_manager.get_filtered_sites(
                min_score=min_score,
                governorates=selected_governorates if selected_governorates else governorates
            )
            
            # Display the map
            self._display_map(
                sites_data, 
                show_existing=show_existing, 
                show_potential=show_potential,
                show_competitors=show_competitors,
                show_heatmap=show_heatmap
            )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def _display_map(self, sites_data, show_existing=True, show_potential=True, 
                    show_competitors=True, show_heatmap=False):
        """Display the interactive map with selected layers"""
        try:
            # Create base map centered on Bahrain
            m = folium.Map(
                location=[26.0667, 50.5577],  # Centered on Bahrain
                zoom_start=10,
                tiles="CartoDB positron"
            )
            
            # Add site markers if enabled
            if show_potential and 'potential_sites' in sites_data:
                for _, site in sites_data['potential_sites'].iterrows():
                    folium.CircleMarker(
                        location=[site['latitude'], site['longitude']],
                        radius=8,
                        color='green',
                        fill=True,
                        fill_color=self._get_color_by_score(site['opportunity_score']),
                        fill_opacity=0.7,
                        popup=f"""
                        <strong>Opportunity Score: {site['opportunity_score']:.2f}</strong><br>
                        Location: {site['site_name']}<br>
                        Governorate: {site['governorate']}
                        """
                    ).add_to(m)
            
            # Add existing store markers if enabled
            if show_existing and 'existing_stores' in sites_data:
                for _, store in sites_data['existing_stores'].iterrows():
                    folium.Marker(
                        location=[store['latitude'], store['longitude']],
                        icon=folium.Icon(color='blue', icon='shopping-bag', prefix='fa'),
                        popup=f"""
                        <strong>{store['store_name']}</strong><br>
                        Sales: {store['monthly_sales']:,.0f} BHD<br>
                        Size: {store['store_size']} sqm
                        """
                    ).add_to(m)
            
            # Add competitor markers if enabled
            if show_competitors and 'competitors' in sites_data:
                for _, comp in sites_data['competitors'].iterrows():
                    folium.Marker(
                        location=[comp['latitude'], comp['longitude']],
                        icon=folium.Icon(color='red', icon='store', prefix='fa'),
                        popup=f"""
                        <strong>{comp['brand']}</strong><br>
                        Size: {comp['store_size_sqm']} sqm
                        """
                    ).add_to(m)
            
            # Add heatmap layer if enabled
            if show_heatmap and 'population_density' in sites_data:
                heat_data = [[row['latitude'], row['longitude'], row['density']] 
                            for _, row in sites_data['population_density'].iterrows()]
                
                plugins.HeatMap(heat_data, radius=15).add_to(m)
            
            # Add legend
            legend_html = """
            <div style="position: fixed; bottom: 50px; left: 50px; z-index: 1000; background-color: white; 
                        padding: 10px; border: 2px solid grey; border-radius: 5px">
                <p><i class="fa fa-circle" style="color: green"></i> Potential Sites</p>
                <p><i class="fa fa-shopping-bag" style="color: blue"></i> Existing Stores</p>
                <p><i class="fa fa-store" style="color: red"></i> Competitors</p>
            </div>
            """
            
            m.get_root().html.add_child(folium.Element(legend_html))
            
            # Display the map in Streamlit
            folium_static(m, width=800, height=600)
            
        except Exception as e:
            st.error(f"Error displaying map: {str(e)}")
            st.markdown("Please check that all required data is available and properly formatted.")
    
    def _get_color_by_score(self, score):
        """Return a color based on opportunity score"""
        if score > 0.8:
            return "#006400"  # Dark green
        elif score > 0.6:
            return "#32CD32"  # Lime green
        elif score > 0.4:
            return "#FFD700"  # Gold
        elif score > 0.2:
            return "#FFA500"  # Orange
        else:
            return "#FF0000"  # Red
    
    def _show_analysis_tab(self):
        """Display the data analysis tab"""
        st.markdown('<div class="analysis-container">', unsafe_allow_html=True)
        st.markdown('<h2>Data Analysis & Insights</h2>', unsafe_allow_html=True)
        
        # Create tabs for different analysis views
        analysis_tabs = st.tabs(["Score Distribution", "Correlation Analysis", "Governorate Comparison"])
        
        with analysis_tabs[0]:
            self._show_score_distribution()
            
        with analysis_tabs[1]:
            self._show_correlation_analysis()
            
        with analysis_tabs[2]:
            self._show_governorate_comparison()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    def _show_score_distribution(self):
        """Show score distribution charts"""
        st.markdown('<h3>Opportunity Score Distribution</h3>', unsafe_allow_html=True)
        
        # Get the site scores data
        site_scores = self.data_manager.get_site_scores()
        
        # Show histogram of scores
        fig = px.histogram(
            site_scores, 
            x="opportunity_score",
            nbins=20,
            color_discrete_sequence=["#3498db"],
            labels={"opportunity_score": "Opportunity Score"},
            title="Distribution of Opportunity Scores"
        )
        fig.update_layout(bargap=0.1)
        st.plotly_chart(fig, use_container_width=True)
    
    def _show_correlation_analysis(self):
        """Show correlation analysis between metrics"""
        st.markdown('<h3>Metric Correlation Analysis</h3>', unsafe_allow_html=True)
        
        # Get the metrics data
        metrics_data = self.data_manager.get_metrics_data()
        
        # Calculate correlation matrix
        corr_matrix = metrics_data.corr()
        
        # Create heatmap
        fig = px.imshow(
            corr_matrix,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="RdBu_r",
            title="Correlation Between Key Metrics"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def _show_governorate_comparison(self):
        """Show comparison between governorates"""
        st.markdown('<h3>Governorate Performance Comparison</h3>', unsafe_allow_html=True)
        
        # Get governorate comparison data
        gov_data = self.data_manager.get_governorate_metrics()
        
        # Create a radar chart for each governorate
        fig = go.Figure()
        
        for gov in gov_data['governorate'].unique():
            gov_metrics = gov_data[gov_data['governorate'] == gov].iloc[0]
            
            fig.add_trace(go.Scatterpolar(
                r=[
                    gov_metrics['affluence_index'],
                    gov_metrics['foot_traffic'],
                    1 - gov_metrics['competitor_density'],  # Invert so higher is better
                    1 - gov_metrics['rental_cost'],         # Invert so higher is better
                    gov_metrics['seasonal_uplift']
                ],
                theta=['Affluence', 'Foot Traffic', 'Low Competition', 'Low Rent', 'Seasonal Uplift'],
                fill='toself',
                name=gov
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )
            ),
            title="Governorate Metric Comparison"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _show_sidebar_settings(self):
        """Display settings and weights configuration"""
        st.sidebar.markdown('<h2>Dashboard Settings</h2>', unsafe_allow_html=True)
        
        # Create two columns
        col1, col2 = st.sidebar.columns(2)
        
        with col1:
            st.sidebar.markdown('<h3>Opportunity Score Weights</h3>', unsafe_allow_html=True)
            st.sidebar.markdown('<p>Adjust the importance of each metric in the opportunity score calculation:</p>', unsafe_allow_html=True)
            
            # Get current weights
            current_weights = self.data_manager.get_weights()
            
            # Create sliders for each weight
            weights = {}
            weights['affluence_index'] = st.sidebar.slider(
                "Affluence Index", 
                min_value=0.0, 
                max_value=1.0, 
                value=current_weights.get('affluence_index', 0.3), 
                step=0.05
            )
            
            weights['foot_traffic'] = st.sidebar.slider(
                "Foot Traffic", 
                min_value=0.0, 
                max_value=1.0, 
                value=current_weights.get('foot_traffic', 0.25), 
                step=0.05
            )
            
            weights['competitor_density'] = st.sidebar.slider(
                "Competitor Density", 
                min_value=-1.0, 
                max_value=0.0, 
                value=current_weights.get('competitor_density', -0.2), 
                step=0.05
            )
            
            weights['rental_cost'] = st.sidebar.slider(
                "Rental Cost", 
                min_value=-1.0, 
                max_value=0.0, 
                value=current_weights.get('rental_cost', -0.15), 
                step=0.05
            )
            
            weights['seasonal_uplift'] = st.sidebar.slider(
                "Seasonal Uplift", 
                min_value=0.0, 
                max_value=1.0, 
                value=current_weights.get('seasonal_uplift', 0.1), 
                step=0.05
            )
            
            # Save weights button
            if st.sidebar.button("Apply Weights"):
                self.data_manager.update_weights(weights)
                st.sidebar.success("Weights updated successfully!")
        
        with col2:
            st.sidebar.markdown('<h3>Data Configuration</h3>', unsafe_allow_html=True)
            
            # Number of potential sites to generate
            n_sites = st.sidebar.number_input(
                "Number of potential sites",
                min_value=10,
                max_value=100,
                value=30,
                step=5
            )
            
            # Clustering settings
            st.sidebar.markdown('<h4>Site Clustering</h4>', unsafe_allow_html=True)
            clustering_enabled = st.sidebar.checkbox("Enable clustering", value=True)
            
            cluster_method = "kmeans"
            n_clusters = 5
            
            if clustering_enabled:
                cluster_method = st.sidebar.selectbox(
                    "Clustering method",
                    options=["kmeans", "dbscan", "hierarchical"],
                    index=0
                )
                
                n_clusters = st.sidebar.slider(
                    "Number of clusters",
                    min_value=2,
                    max_value=10,
                    value=5,
                    step=1
                )
            
            # Regenerate sites button
            if st.sidebar.button("Regenerate Sites"):
                self.data_manager.generate_potential_sites(
                    n_sites=n_sites,
                    clustering=clustering_enabled,
                    cluster_method=cluster_method,
                    n_clusters=n_clusters
                )
                st.sidebar.success(f"Generated {n_sites} new potential sites!")

import streamlit.components.v1 as components

if __name__ == "__main__":
    # Initialize the data manager
    data_manager = DataLoader()
    # Create dashboard with data manager
    dashboard = Dashboard(data_manager)
    dashboard.run()
