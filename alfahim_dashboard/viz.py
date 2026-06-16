import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from folium.plugins import HeatMap, MarkerCluster
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Tuple, Any, Optional

# Set default styles
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('Set2')

class LocationVisualizer:
    """Visualization tools for retail location analytics"""
    
    def __init__(self, data: Dict[str, pd.DataFrame], site_scores: Optional[pd.DataFrame] = None):
        """
        Initialize with data and site scores
        
        Args:
            data: Dictionary of all datasets
            site_scores: DataFrame with scored potential sites
        """
        self.data = data
        self.site_scores = site_scores
    
    def update_site_scores(self, site_scores: pd.DataFrame) -> None:
        """
        Update site scores
        
        Args:
            site_scores: DataFrame with scored potential sites
        """
        self.site_scores = site_scores
    
    def create_choropleth_map(self, metric: str = 'affluence_index', default_style: str = 'CartoDB positron') -> folium.Map:
        """
        Create a choropleth map for the given metric
        
        Args:
            metric: The metric to visualize ('affluence_index', 'competitor_density', etc.)
            default_style: The default map tile style to use
            
        Returns:
            Folium map object
        """
        # Create a base map centered on Bahrain
        bahrain_center = [26.0667, 50.5577]
        m = folium.Map(location=bahrain_center, zoom_start=11, 
                       tiles=default_style, control_scale=True)
        
        # Add tile layer options
        folium.TileLayer('CartoDB positron', name='Light').add_to(m)
        folium.TileLayer('CartoDB dark_matter', name='Dark').add_to(m)
        folium.TileLayer('OpenStreetMap', name='Street').add_to(m)
        folium.TileLayer('Stamen Terrain', name='Satellite').add_to(m)
        
        # Get the appropriate data for the metric
        if metric == 'affluence_index':
            # Use demographics data
            demographics = self.data['demographics'].copy()
            # Create markers for each district
            for _, row in demographics.iterrows():
                affluence_val = row.get('affluence_index', 'N/A')
                affluence_text = f"{affluence_val:.2f}" if isinstance(affluence_val, (int, float)) else affluence_val
                
                # Calculate radius based on affluence value if available
                radius = 10
                if isinstance(affluence_val, (int, float)):
                    radius = 5 + (affluence_val * 10)  # Scale radius by affluence
                
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=radius,
                    popup=f"<strong>{row['district']}, {row['governorate']}</strong><br>"
                          f"Affluence Index: {affluence_text}<br>"
                          f"Income: {row['avg_income_bhdinar']} BHD<br>"
                          f"Retail Spend: {row['retail_spend_ratio']:.2f}",
                    tooltip=f"{row['district']}: {affluence_text}",
                    color='blue',
                    weight=2,
                    fill=True,
                    fill_color='blue',
                    fill_opacity=0.6
                ).add_to(m)
        
        elif metric == 'foot_traffic_intensity':
            # Use foot traffic data
            foot_traffic = self.data['foot_traffic'].copy()
            # Create markers for each shopping area
            for _, row in foot_traffic.iterrows():
                intensity_val = row.get('foot_traffic_intensity', 'N/A')
                intensity_text = f"{intensity_val:.2f}" if isinstance(intensity_val, (int, float)) else intensity_val
                
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=intensity_val * 15 if isinstance(intensity_val, (int, float)) else 5,  # Scale the radius
                    popup=f"<strong>{row['name']}</strong><br>"
                          f"Foot Traffic: {row.get('avg_daily_traffic', 'N/A')}<br>"
                          f"Intensity: {intensity_text}",
                    color='red',
                    fill=True,
                    fill_color='red',
                    fill_opacity=0.6
                ).add_to(m)
        
        elif metric == 'competitor_density':
            # Use competitor data
            competitors = self.data['competitors'].copy()
            
            # Group by governorate for density display
            governorate_points = self.data['demographics'].groupby('governorate').agg({
                'latitude': 'mean',
                'longitude': 'mean'
            }).reset_index()
            
            # Get competitor density metrics
            density_metrics = {}
            for _, row in competitors.iterrows():
                gov = row['governorate']
                density_metrics[gov] = density_metrics.get(gov, 0) + 1
            
            # Create markers for each governorate with competitor density
            for _, row in governorate_points.iterrows():
                density = density_metrics.get(row['governorate'], 0)
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=density/2,  # Scale the radius
                    popup=f"<strong>{row['governorate']}</strong><br>"
                          f"Competitor Density: {density} stores",
                    color='purple',
                    fill=True,
                    fill_color='purple',
                    fill_opacity=0.6
                ).add_to(m)
                
            # Add individual competitor markers
            for _, row in competitors.iterrows():
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    popup=f"<strong>{row['brand']}</strong><br>"
                          f"Location: {row['location_name']}<br>"
                          f"Type: {row['location_type']}<br>"
                          f"Price: {row['price_segment']}",
                    icon=folium.Icon(color='darkpurple', icon='shopping-bag', prefix='fa')
                ).add_to(m)
        
        elif metric == 'rental_burden':
            # Use rental data
            rental = self.data['rental'].copy()
            
            # Average by district
            district_rental = rental.groupby(['governorate', 'district'])['rental_rate_bhdinar_sqm'].mean().reset_index()
            
            # Get district coordinates
            district_coords = self.data['demographics'][['governorate', 'district', 'latitude', 'longitude']]
            district_rental = pd.merge(district_rental, district_coords, on=['governorate', 'district'])
            
            # Create markers for each district
            for _, row in district_rental.iterrows():
                rent_val = row.get('rental_rate_bhdinar_sqm', 'N/A')
                rent_text = f"{rent_val:.2f}" if isinstance(rent_val, (int, float)) else rent_val
                
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=rent_val/2 if isinstance(rent_val, (int, float)) else 5,  # Scale the radius
                    popup=f"<strong>{row['district']}, {row['governorate']}</strong><br>"
                          f"Avg Rent: {rent_text} BHD/sqm",
                    color='green',
                    fill=True,
                    fill_color='green',
                    fill_opacity=0.6
                ).add_to(m)
        
        # Add Layer control
        folium.LayerControl().add_to(m)
        
        return m
    
    def create_opportunity_map(self, default_style: str = 'CartoDB positron', 
                              show_competitors: bool = True,
                              show_malls: bool = True) -> folium.Map:
        """
        Create an interactive map with all opportunity metrics
        
        Args:
            default_style: The default map tile style to use
            show_competitors: Whether to show competitor locations
            show_malls: Whether to show shopping areas/malls
            
        Returns:
            Folium map object
        """
        if self.site_scores is None:
            raise ValueError("Site scores must be set before creating opportunity map")
        
        # Create base map
        bahrain_center = [26.0667, 50.5577]
        m = folium.Map(location=bahrain_center, zoom_start=11, 
                       tiles=default_style, control_scale=True)
        
        # Add tile layer options
        folium.TileLayer('CartoDB positron', name='Light').add_to(m)
        folium.TileLayer('CartoDB dark_matter', name='Dark').add_to(m)
        folium.TileLayer('OpenStreetMap', name='Street').add_to(m)
        folium.TileLayer('Stamen Terrain', name='Satellite').add_to(m)
        
        # Create feature groups for each layer
        sites_layer = folium.FeatureGroup(name='Potential Sites')
        malls_layer = folium.FeatureGroup(name='Shopping Areas')
        competitors_layer = folium.FeatureGroup(name='Competitors')
        heatmap_layer = folium.FeatureGroup(name='Foot Traffic Heatmap')
        
        # Add potential sites with opportunity scores
        for _, row in self.site_scores.iterrows():
            # Use score to determine color
            score = row['opportunity_score']
            if score >= 0.75:
                color = 'darkgreen'
                fill_color = 'green'
            elif score >= 0.5:
                color = 'green'
                fill_color = 'lightgreen'
            elif score >= 0.25:
                color = 'orange'
                fill_color = 'lightorange'
            else:
                color = 'red'
                fill_color = 'lightred'
                
            # Create circle marker with detailed popup
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=score * 15,  # Scale radius by score
                popup=self._create_site_popup(row),
                tooltip=f"Site {row['site_id']}: Score {score:.2f}",
                color=color,
                weight=2,
                fill=True,
                fill_color=fill_color,
                fill_opacity=0.7
            ).add_to(sites_layer)
            
        # Add shopping areas (malls) if enabled
        if show_malls:
            for _, row in self.data['foot_traffic'].iterrows():
                # Create a more informative popup with better formatting
                popup_html = f"""
                <div style="width: 200px;">
                    <h4 style="color: #2874a6;">{row['name']}</h4>
                    <table style="width: 100%;">
                        <tr>
                            <td><b>Daily Traffic:</b></td>
                            <td>{row['avg_daily_traffic']}</td>
                        </tr>
                        <tr>
                            <td><b>Entertainment:</b></td>
                            <td>{"✅" if row['has_entertainment'] else "❌"}</td>
                        </tr>
                        <tr>
                            <td><b>Food Court:</b></td>
                            <td>{"✅" if row['has_food_court'] else "❌"}</td>
                        </tr>
                        <tr>
                            <td><b>Cinema:</b></td>
                            <td>{"✅" if row['has_cinema'] else "❌"}</td>
                        </tr>
                    </table>
                </div>
                """
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=row['name'],
                    icon=folium.Icon(color='blue', icon='building', prefix='fa')
                ).add_to(malls_layer)
            
        # Add competitors if enabled
        if show_competitors:
            # Create a marker cluster for competitors to reduce clutter
            competitor_cluster = MarkerCluster(name="Competitor Clusters")
            
            for _, row in self.data['competitors'].iterrows():
                # Create a cleaner popup with better formatting
                popup_html = f"""
                <div style="width: 200px;">
                    <h4 style="color: #8e44ad;">{row['brand']}</h4>
                    <table style="width: 100%;">
                        <tr>
                            <td><b>Location:</b></td>
                            <td>{row['location_name']}</td>
                        </tr>
                        <tr>
                            <td><b>Type:</b></td>
                            <td>{row['location_type']}</td>
                        </tr>
                        <tr>
                            <td><b>Price:</b></td>
                            <td>{row['price_segment']}</td>
                        </tr>
                        <tr>
                            <td><b>Years Open:</b></td>
                            <td>{row['years_in_operation']}</td>
                        </tr>
                    </table>
                </div>
                """
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=row['brand'],
                    icon=folium.Icon(color='purple', icon='shopping-bag', prefix='fa')
                ).add_to(competitor_cluster)
            
            # Add the competitor cluster to the competitors layer
            competitor_cluster.add_to(competitors_layer)
            
        # Create heatmap of foot traffic with gradient
        foot_traffic_data = []
        for _, row in self.data['foot_traffic'].iterrows():
            # Add point with weight based on traffic
            foot_traffic_data.append([row['latitude'], row['longitude'], row['avg_daily_traffic']/1000])
            
        # Add the heatmap with a better gradient
        gradient = {
            0.0: '#0571b0',  # Dark blue for low traffic
            0.3: '#92c5de',  # Light blue
            0.5: '#f7f7f7',  # White
            0.7: '#f4a582',  # Light orange
            1.0: '#ca0020'   # Dark red for high traffic
        }
        
        HeatMap(
            foot_traffic_data, 
            radius=15, 
            gradient=gradient,
            blur=10,
            min_opacity=0.5,
            max_opacity=0.8
        ).add_to(heatmap_layer)
        
        # Add cluster layer if available
        if 'cluster' in self.site_scores.columns and 'cluster_center_lat' in self.site_scores.columns:
            clusters_layer = folium.FeatureGroup(name='Site Clusters')
            
            # Get unique clusters
            unique_clusters = self.site_scores[['cluster', 'cluster_center_lat', 'cluster_center_lon', 'cluster_avg_score']].drop_duplicates()
            
            # Add cluster centers
            for _, row in unique_clusters.iterrows():
                # Skip -1 cluster from DBSCAN (noise points)
                if row['cluster'] == -1:
                    continue
                    
                # Create a better popup for clusters
                popup_html = f"""
                <div style="width: 200px;">
                    <h4 style="color: #2c3e50;">Cluster {row['cluster']}</h4>
                    <p>Average Score: <b>{row['cluster_avg_score']:.2f}</b></p>
                    <p>Sites in this cluster: {len(self.site_scores[self.site_scores['cluster'] == row['cluster']])}</p>
                </div>
                """
                
                folium.CircleMarker(
                    location=[row['cluster_center_lat'], row['cluster_center_lon']],
                    radius=15,
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=f"Cluster {row['cluster']}",
                    color='black',
                    weight=2,
                    fill=True,
                    fill_color='yellow',
                    fill_opacity=0.4
                ).add_to(clusters_layer)
            
            # Add the clusters layer to the map
            clusters_layer.add_to(m)
            
        # Add all layers to the map
        sites_layer.add_to(m)
        if show_malls:
            malls_layer.add_to(m)
        if show_competitors:
            competitors_layer.add_to(m)
        heatmap_layer.add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Add a mini-map for context
        from folium.plugins import MiniMap
        minimap = MiniMap(toggle_display=True)
        m.add_child(minimap)
        
        # Add fullscreen button
        from folium.plugins import Fullscreen
        Fullscreen().add_to(m)
        
        return m
    
    def _create_site_popup(self, site: pd.Series) -> str:
        """Create an HTML popup for a site"""
        # Helper function to format metric values
        def format_metric(value):
            if isinstance(value, (int, float)):
                return f"{value:.2f}"
            return str(value)
            
        html = f"""
        <div style="width:200px; max-height:300px; overflow-y:auto;">
            <h4>Site {site['site_id']}</h4>
            <table style="width:100%;">
                <tr>
                    <td><strong>Opportunity Score:</strong></td>
                    <td>{format_metric(site['opportunity_score'])}</td>
                </tr>
                <tr>
                    <td><strong>Governorate:</strong></td>
                    <td>{site['governorate']}</td>
                </tr>
                <tr>
                    <td><strong>Site Type:</strong></td>
                    <td>{site['site_type']}</td>
                </tr>
                <tr>
                    <td><strong>Nearby Mall:</strong></td>
                    <td>{site['nearby_mall']}</td>
                </tr>
                <tr>
                    <td><strong>Available Area:</strong></td>
                    <td>{site['available_sqm']} m²</td>
                </tr>
                <tr>
                    <td><strong>Affluence Index:</strong></td>
                    <td>{format_metric(site.get('affluence_index', 'N/A'))}</td>
                </tr>
                <tr>
                    <td><strong>Foot Traffic:</strong></td>
                    <td>{format_metric(site.get('foot_traffic_intensity', 'N/A'))}</td>
                </tr>
                <tr>
                    <td><strong>Competitor Density:</strong></td>
                    <td>{format_metric(site.get('competitor_density', 'N/A'))}</td>
                </tr>
                <tr>
                    <td><strong>Rental Burden:</strong></td>
                    <td>{format_metric(site.get('rental_burden', 'N/A'))}</td>
                </tr>
                <tr>
                    <td><strong>Seasonal Uplift:</strong></td>
                    <td>{format_metric(site.get('seasonal_uplift', 'N/A'))}</td>
                </tr>
            </table>
        </div>
        """
        return html
    
    def create_top_sites_barchart(self, n_sites: int = 10) -> go.Figure:
        """
        Create a bar chart of the top N sites by opportunity score
        
        Args:
            n_sites: Number of top sites to include
            
        Returns:
            Plotly figure object
        """
        if self.site_scores is None:
            raise ValueError("Site scores must be set before creating bar chart")
        
        # Get top N sites
        top_sites = self.site_scores.head(n_sites).copy()
        
        # Create figure
        fig = go.Figure()
        
        # Add bars for the opportunity score
        fig.add_trace(go.Bar(
            x=top_sites['site_name'],
            y=top_sites['opportunity_score'],
            name='Opportunity Score',
            marker_color='forestgreen'
        ))
        
        # Add bars for the constituent metrics if available
        metrics = ['affluence_index', 'foot_traffic_intensity', 'seasonal_uplift']
        colors = ['rgb(49,130,189)', 'rgb(204,204,0)', 'rgb(255,127,14)']
        
        for metric, color in zip(metrics, colors):
            if metric in top_sites.columns:
                fig.add_trace(go.Bar(
                    x=top_sites['site_name'],
                    y=top_sites[metric],
                    name=metric.replace('_', ' ').title(),
                    marker_color=color,
                    visible='legendonly'  # Hidden by default
                ))
        
        # Add negative metrics (inverted)
        neg_metrics = ['competitor_density', 'rental_burden']
        neg_colors = ['rgb(214,39,40)', 'rgb(148,103,189)']
        
        for metric, color in zip(neg_metrics, neg_colors):
            if metric in top_sites.columns:
                # Invert these metrics
                fig.add_trace(go.Bar(
                    x=top_sites['site_name'],
                    y=1 - top_sites[metric],  # Invert
                    name=f"Low {metric.replace('_', ' ').title()}",
                    marker_color=color,
                    visible='legendonly'  # Hidden by default
                ))
        
        # Update layout
        fig.update_layout(
            title='Top Sites by Opportunity Score',
            xaxis_title='Site',
            yaxis_title='Score',
            barmode='group',
            legend_title='Metrics',
            template='plotly_white',
            height=600
        )
        
        return fig
    
    def create_correlation_matrix(self) -> go.Figure:
        """
        Create a correlation matrix of the metrics
        
        Returns:
            Plotly figure object
        """
        if self.site_scores is None:
            raise ValueError("Site scores must be set before creating correlation matrix")
        
        # Select the metrics columns
        metrics = ['affluence_index', 'foot_traffic_intensity', 
                  'competitor_density', 'rental_burden', 
                  'seasonal_uplift', 'opportunity_score']
        
        # Filter only columns that exist
        available_metrics = [m for m in metrics if m in self.site_scores.columns]
        
        # Calculate correlation matrix
        corr_matrix = self.site_scores[available_metrics].corr()
        
        # Create heatmap
        fig = px.imshow(
            corr_matrix,
            text_auto=True,
            color_continuous_scale='RdBu_r',
            zmin=-1, zmax=1,
            aspect="auto"
        )
        
        # Update layout
        fig.update_layout(
            title='Correlation Matrix of Metrics',
            height=600,
            width=700
        )
        
        return fig
    
    def create_scatter_matrix(self) -> go.Figure:
        """
        Create a scatter matrix of the metrics
        
        Returns:
            Plotly figure object
        """
        if self.site_scores is None:
            raise ValueError("Site scores must be set before creating scatter matrix")
        
        # Select the metrics columns
        metrics = ['affluence_index', 'foot_traffic_intensity', 
                  'competitor_density', 'rental_burden', 
                  'seasonal_uplift', 'opportunity_score']
        
        # Filter only columns that exist
        available_metrics = [m for m in metrics if m in self.site_scores.columns]
        
        # Create scatter matrix
        fig = px.scatter_matrix(
            self.site_scores,
            dimensions=available_metrics,
            color='opportunity_score',
            hover_data=['site_name', 'governorate'],
            labels={col: col.replace('_', ' ').title() for col in available_metrics}
        )
        
        # Update layout
        fig.update_layout(
            title='Scatter Matrix of Site Metrics',
            height=800,
            width=900
        )
        
        # Update axis properties
        fig.update_traces(diagonal_visible=False)
        
        return fig
    
    def create_governorate_comparison(self) -> go.Figure:
        """
        Create a comparison of metrics by governorate
        
        Returns:
            Plotly figure object
        """
        if self.site_scores is None:
            raise ValueError("Site scores must be set before creating governorate comparison")
        
        # Group by governorate
        gov_comparison = self.site_scores.groupby('governorate').agg({
            'opportunity_score': 'mean',
            'affluence_index': 'mean',
            'foot_traffic_intensity': 'mean',
            'competitor_density': 'mean',
            'rental_burden': 'mean',
            'seasonal_uplift': 'mean',
            'site_id': 'count'
        }).reset_index()
        
        # Rename columns
        gov_comparison.rename(columns={'site_id': 'site_count'}, inplace=True)
        
        # Create the figure
        fig = go.Figure()
        
        # Add a trace for each metric
        metrics = ['opportunity_score', 'affluence_index', 'foot_traffic_intensity',
                  'seasonal_uplift', 'site_count']
        colors = ['forestgreen', 'royalblue', 'gold', 'orange', 'grey']
        
        for metric, color in zip(metrics, colors):
            if metric in gov_comparison.columns:
                # Normalize the values for better comparison
                if metric != 'site_count':
                    values = gov_comparison[metric]
                else:
                    # Convert site count to a ratio of the max
                    max_count = gov_comparison['site_count'].max()
                    values = gov_comparison['site_count'] / max_count
                
                fig.add_trace(go.Bar(
                    x=gov_comparison['governorate'],
                    y=values,
                    name=metric.replace('_', ' ').title(),
                    marker_color=color
                ))
        
        # Add "negative" metrics (inverted for visual comparison)
        neg_metrics = ['competitor_density', 'rental_burden']
        neg_colors = ['crimson', 'purple']
        
        for metric, color in zip(neg_metrics, neg_colors):
            if metric in gov_comparison.columns:
                # Invert these metrics
                fig.add_trace(go.Bar(
                    x=gov_comparison['governorate'],
                    y=1 - gov_comparison[metric],  # Invert
                    name=f"Low {metric.replace('_', ' ').title()}",
                    marker_color=color
                ))
        
        # Update layout
        fig.update_layout(
            title='Comparison of Governorates',
            xaxis_title='Governorate',
            yaxis_title='Normalized Score',
            barmode='group',
            legend_title='Metrics',
            template='plotly_white',
            height=600
        )
        
        return fig
    
    def save_map_as_html(self, map_obj: folium.Map, filename: str) -> None:
        """
        Save a Folium map to HTML file
        
        Args:
            map_obj: Folium map object
            filename: Output HTML filename
        """
        map_obj.save(filename)
        print(f"Map saved to {filename}")
        
    def get_map_html(self, map_obj: folium.Map) -> str:
        """
        Get HTML representation of a Folium map
        
        Args:
            map_obj: Folium map object
            
        Returns:
            HTML string
        """
        import io
        
        # Save map to a bytes buffer
        buffer = io.BytesIO()
        map_obj.save(buffer, close_file=False)
        
        # Return HTML
        return buffer.getvalue().decode('utf-8')

if __name__ == "__main__":
    from data_loader import DataLoader
    from analytics import LocationAnalytics
    
    # Load data
    data = DataLoader.load_all_data()
    
    # Initialize analytics
    analytics = LocationAnalytics(data)
    
    # Compute all metrics
    metrics = analytics.compute_all_metrics()
    
    # Generate potential sites
    potential_sites = analytics.generate_potential_sites(20)
    
    # Calculate opportunity scores
    site_scores = analytics.compute_opportunity_score(potential_sites)
    
    # Initialize visualizer
    visualizer = LocationVisualizer(data, site_scores)
    
    # Create opportunity map
    opportunity_map = visualizer.create_opportunity_map()
    visualizer.save_map_as_html(opportunity_map, 'opportunity_map.html')
    
    # Create choropleth maps
    for metric in ['affluence_index', 'foot_traffic_intensity', 'competitor_density', 'rental_burden']:
        choropleth = visualizer.create_choropleth_map(metric)
        visualizer.save_map_as_html(choropleth, f'{metric}_map.html')
    
    print("Visualizations created and saved.")
