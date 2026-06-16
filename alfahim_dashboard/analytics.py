import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler

class LocationAnalytics:
    """Analytics for retail location selection"""
    
    def __init__(self, data: Dict[str, pd.DataFrame]):
        """
        Initialize with loaded data
        
        Args:
            data: Dictionary containing all dataframes (demographics, foot_traffic, etc.)
        """
        self.data = data
        self.metrics = {}
        self.site_scores = None
        
        # Default weights for opportunity score calculation
        self.weights = {
            'affluence_index': 0.3,
            'foot_traffic_intensity': 0.25,
            'competitor_density': -0.15,  # Negative weight as higher competition is worse
            'rental_burden': -0.2,        # Negative weight as higher rent burden is worse
            'seasonal_uplift': 0.1
        }
    
    def compute_affluence_index(self) -> pd.DataFrame:
        """
        Compute Affluence Index = (normalized income + retail spend)
        
        Returns:
            DataFrame with district-level affluence index
        """
        # Get demographics data
        demographics = self.data['demographics'].copy()
        
        # Normalize income and retail spend
        demographics['normalized_income'] = (demographics['avg_income_bhdinar'] - demographics['avg_income_bhdinar'].min()) / (
            demographics['avg_income_bhdinar'].max() - demographics['avg_income_bhdinar'].min())
        
        # Calculate the affluence index
        demographics['affluence_index'] = demographics['normalized_income'] * 0.6 + demographics['retail_spend_ratio'] * 0.4
        
        # Store in metrics
        self.metrics['affluence_index'] = demographics[['governorate', 'district', 'affluence_index']]
        
        return self.metrics['affluence_index']
    
    def compute_foot_traffic_intensity(self) -> pd.DataFrame:
        """
        Compute Foot-Traffic Intensity = average visits/hour per site
        
        Returns:
            DataFrame with location-level foot traffic intensity
        """
        # Get foot traffic data
        foot_traffic = self.data['foot_traffic'].copy()
        
        # Calculate average hourly traffic across all hours
        foot_traffic['hourly_avg'] = foot_traffic['hourly_traffic'].apply(
            lambda x: sum(int(val) for val in x.values()) / len(x)
        )
        
        # Calculate day of week adjustment
        foot_traffic['daily_avg_multiplier'] = foot_traffic['daily_multipliers'].apply(
            lambda x: sum(float(val) for val in x.values()) / len(x)
        )
        
        # Calculate foot traffic intensity
        foot_traffic['foot_traffic_intensity'] = foot_traffic['hourly_avg'] * foot_traffic['daily_avg_multiplier']
        
        # Normalize the intensity
        max_intensity = foot_traffic['foot_traffic_intensity'].max()
        min_intensity = foot_traffic['foot_traffic_intensity'].min()
        foot_traffic['foot_traffic_intensity'] = (foot_traffic['foot_traffic_intensity'] - min_intensity) / (max_intensity - min_intensity)
        
        # Apply bonus for entertainment, food court, and cinema
        foot_traffic['entertainment_factor'] = foot_traffic['has_entertainment'].astype(int) * 0.1
        foot_traffic['food_court_factor'] = foot_traffic['has_food_court'].astype(int) * 0.1
        foot_traffic['cinema_factor'] = foot_traffic['has_cinema'].astype(int) * 0.15
        
        foot_traffic['foot_traffic_intensity'] = foot_traffic['foot_traffic_intensity'] * (
            1 + foot_traffic['entertainment_factor'] + foot_traffic['food_court_factor'] + foot_traffic['cinema_factor']
        )
        
        # Store in metrics
        self.metrics['foot_traffic_intensity'] = foot_traffic[['name', 'governorate', 'latitude', 'longitude', 'foot_traffic_intensity']]
        
        return self.metrics['foot_traffic_intensity']
    
    def compute_competitor_density(self, radius_km: float = 1.0) -> pd.DataFrame:
        """
        Compute Competitor Density = competitor stores/km²
        
        Args:
            radius_km: Radius in kilometers to calculate density
            
        Returns:
            DataFrame with location-level competitor density
        """
        # Get competitor data
        competitors = self.data['competitors'].copy()
        
        # Group by governorate and get count
        competitor_count = competitors.groupby('governorate').size().reset_index(name='competitor_count')
        
        # Calculate density by governorate (simplified approach)
        # In a real implementation, this would use spatial clustering with the radius
        governorate_areas = {
            'Capital': 30,    # approximate area in km²
            'Muharraq': 40,
            'Northern': 60,
            'Southern': 70,
            'Central': 50
        }
        
        competitor_count['area_sqkm'] = competitor_count['governorate'].map(governorate_areas)
        competitor_count['competitor_density'] = competitor_count['competitor_count'] / competitor_count['area_sqkm']
        
        # Normalize the density
        max_density = competitor_count['competitor_density'].max()
        min_density = competitor_count['competitor_density'].min()
        competitor_count['competitor_density'] = (competitor_count['competitor_density'] - min_density) / (max_density - min_density)
        
        # Store in metrics
        self.metrics['competitor_density'] = competitor_count[['governorate', 'competitor_density']]
        
        return self.metrics['competitor_density']
    
    def compute_rental_burden(self) -> pd.DataFrame:
        """
        Compute Rental Burden = rent/sq.m vs district average
        
        Returns:
            DataFrame with district-level rental burden
        """
        # Get rental data
        rental = self.data['rental'].copy()
        
        # Calculate district average rental rates
        district_avg = rental.groupby(['governorate', 'district'])['rental_rate_bhdinar_sqm'].mean().reset_index(name='district_avg_rate')
        
        # Calculate rental burden (ratio to governorate average)
        governorate_avg = rental.groupby('governorate')['rental_rate_bhdinar_sqm'].mean().reset_index(name='governorate_avg_rate')
        
        # Merge district and governorate averages
        rental_burden = pd.merge(district_avg, governorate_avg, on='governorate')
        rental_burden['rental_burden'] = rental_burden['district_avg_rate'] / rental_burden['governorate_avg_rate']
        
        # Normalize the burden
        max_burden = rental_burden['rental_burden'].max()
        min_burden = rental_burden['rental_burden'].min()
        rental_burden['rental_burden'] = (rental_burden['rental_burden'] - min_burden) / (max_burden - min_burden)
        
        # Store in metrics
        self.metrics['rental_burden'] = rental_burden[['governorate', 'district', 'rental_burden']]
        
        return self.metrics['rental_burden']
    
    def compute_seasonal_uplift(self) -> pd.DataFrame:
        """
        Compute Seasonal Uplift = tourism or event uplift multipliers
        
        Returns:
            DataFrame with monthly seasonal uplift by governorate
        """
        # Get seasonal data
        seasonal = self.data['seasonal'].copy()
        
        # Extract month
        seasonal['month_name'] = seasonal['month']
        
        # Calculate average sales uplift by month
        monthly_uplift = seasonal.groupby('month_name')['sales_uplift'].mean().reset_index()
        
        # Apply different weights per governorate (in a real scenario, this would use actual data)
        governorate_multipliers = {
            'Capital': 1.2,       # Capital benefits more from tourism
            'Muharraq': 0.9,
            'Northern': 0.7,
            'Southern': 0.8,
            'Central': 1.0
        }
        
        # Create a dataframe with all combinations of month and governorate
        months = monthly_uplift['month_name'].unique()
        governorates = list(governorate_multipliers.keys())
        
        result = []
        for month in months:
            month_uplift = monthly_uplift.loc[monthly_uplift['month_name'] == month, 'sales_uplift'].values[0]
            
            for governorate in governorates:
                gov_multiplier = governorate_multipliers[governorate]
                seasonal_uplift = month_uplift * gov_multiplier
                
                result.append({
                    'month': month,
                    'governorate': governorate,
                    'seasonal_uplift': seasonal_uplift
                })
        
        # Normalize the uplift
        result_df = pd.DataFrame(result)
        max_uplift = result_df['seasonal_uplift'].max()
        min_uplift = result_df['seasonal_uplift'].min()
        result_df['seasonal_uplift'] = (result_df['seasonal_uplift'] - min_uplift) / (max_uplift - min_uplift)
        
        # Get average uplift by governorate (simplified for this exercise)
        governorate_uplift = result_df.groupby('governorate')['seasonal_uplift'].mean().reset_index()
        
        # Store in metrics
        self.metrics['seasonal_uplift'] = governorate_uplift
        
        return self.metrics['seasonal_uplift']
    
    def compute_all_metrics(self) -> Dict[str, pd.DataFrame]:
        """
        Compute all metrics
        
        Returns:
            Dictionary of all metric dataframes
        """
        self.compute_affluence_index()
        self.compute_foot_traffic_intensity()
        self.compute_competitor_density()
        self.compute_rental_burden()
        self.compute_seasonal_uplift()
        
        return self.metrics
    
    def set_weights(self, weights: Dict[str, float]) -> None:
        """
        Set custom weights for opportunity score calculation
        
        Args:
            weights: Dictionary mapping metric names to weights
        """
        # Validate weights
        valid_metrics = ['affluence_index', 'foot_traffic_intensity', 'competitor_density', 
                        'rental_burden', 'seasonal_uplift']
        
        for metric, weight in weights.items():
            if metric not in valid_metrics:
                raise ValueError(f"Invalid metric: {metric}. Valid metrics are: {valid_metrics}")
        
        # Update weights
        self.weights.update(weights)
    
    def generate_potential_sites(self, n_sites: int = 20) -> pd.DataFrame:
        """
        Generate potential sites based on demographics and foot traffic
        
        Args:
            n_sites: Number of potential sites to generate
            
        Returns:
            DataFrame with potential site information
        """
        # Get demographics and foot traffic data
        demographics = self.data['demographics'].copy()
        foot_traffic = self.data['foot_traffic'].copy()
        
        # Generate sites near high foot traffic areas
        sites = []
        
        # Use foot traffic locations with some variation
        for _, row in foot_traffic.iterrows():
            # Generate 1-3 potential sites near each foot traffic hotspot
            for i in range(random.randint(1, 3)):
                # Add some random variation to coordinates
                lat_offset = random.uniform(-0.01, 0.01)
                lon_offset = random.uniform(-0.01, 0.01)
                
                site = {
                    'site_id': len(sites) + 1,
                    'site_name': f"Site {len(sites) + 1}",
                    'latitude': row['latitude'] + lat_offset,
                    'longitude': row['longitude'] + lon_offset,
                    'governorate': row['governorate'],
                    'nearby_mall': row['name'],
                    'site_type': random.choice(['Mall', 'High Street', 'Commercial Complex']),
                    'available_sqm': random.randint(100, 500)
                }
                
                sites.append(site)
        
        # If we need more sites, generate them in districts with high affluence
        if len(sites) < n_sites:
            for _, row in demographics.iterrows():
                if len(sites) >= n_sites:
                    break
                    
                # Add some random variation to coordinates
                lat_offset = random.uniform(-0.01, 0.01)
                lon_offset = random.uniform(-0.01, 0.01)
                
                site = {
                    'site_id': len(sites) + 1,
                    'site_name': f"Site {len(sites) + 1}",
                    'latitude': row['latitude'] + lat_offset,
                    'longitude': row['longitude'] + lon_offset,
                    'governorate': row['governorate'],
                    'nearby_mall': "N/A",
                    'site_type': random.choice(['Mall', 'High Street', 'Commercial Complex']),
                    'available_sqm': random.randint(100, 500)
                }
                
                sites.append(site)
        
        # Limit to n_sites
        sites = sites[:n_sites]
        
        return pd.DataFrame(sites)
    
    def compute_opportunity_score(self, potential_sites: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate opportunity score for potential sites
        
        Args:
            potential_sites: DataFrame with potential site information
            
        Returns:
            DataFrame with site scores
        """
        # Ensure we have computed all metrics
        if not self.metrics:
            self.compute_all_metrics()
        
        # Start with the potential sites
        sites = potential_sites.copy()
        
        # Add affluence index (by district if available, otherwise by governorate)
        affluence = self.metrics['affluence_index']
        # For this example, match by governorate only
        sites = pd.merge(
            sites, 
            affluence.groupby('governorate')['affluence_index'].mean().reset_index(),
            on='governorate', 
            how='left'
        )
        
        # Add foot traffic intensity (by nearby mall if available)
        foot_traffic = self.metrics['foot_traffic_intensity']
        sites = pd.merge(
            sites,
            foot_traffic[['name', 'foot_traffic_intensity']],
            left_on='nearby_mall',
            right_on='name',
            how='left'
        )
        # Fill missing values with governorate average
        gov_foot_traffic = foot_traffic.groupby('governorate')['foot_traffic_intensity'].mean().reset_index()
        for idx, row in sites.iterrows():
            if pd.isna(row['foot_traffic_intensity']):
                gov = row['governorate']
                gov_intensity = gov_foot_traffic.loc[gov_foot_traffic['governorate'] == gov, 'foot_traffic_intensity'].values[0]
                sites.loc[idx, 'foot_traffic_intensity'] = gov_intensity
        
        # Add competitor density (by governorate)
        competitors = self.metrics['competitor_density']
        sites = pd.merge(sites, competitors, on='governorate', how='left')
        
        # Add rental burden (using site_type and governorate)
        rental = self.data['rental'].copy()
        site_type_mapping = {
            'Mall': 'Mall',
            'High Street': 'High Street',
            'Commercial Complex': 'Commercial Complex'
        }
        sites['property_type'] = sites['site_type'].map(site_type_mapping)
        
        # Calculate average rental rate by governorate and property type
        rental_avg = rental.groupby(['governorate', 'property_type'])['rental_rate_bhdinar_sqm'].mean().reset_index()
        rental_avg.rename(columns={'rental_rate_bhdinar_sqm': 'avg_rental_rate'}, inplace=True)
        
        sites = pd.merge(sites, rental_avg, on=['governorate', 'property_type'], how='left')
        
        # Calculate rental burden (relative to overall average)
        overall_avg = rental['rental_rate_bhdinar_sqm'].mean()
        sites['rental_burden'] = sites['avg_rental_rate'] / overall_avg
        # Normalize
        max_burden = sites['rental_burden'].max()
        min_burden = sites['rental_burden'].min()
        sites['rental_burden'] = (sites['rental_burden'] - min_burden) / (max_burden - min_burden)
        
        # Add seasonal uplift (by governorate)
        seasonal = self.metrics['seasonal_uplift']
        sites = pd.merge(sites, seasonal, on='governorate', how='left')
        
        # Apply weights to calculate opportunity score
        sites['opportunity_score'] = (
            self.weights['affluence_index'] * sites['affluence_index'] +
            self.weights['foot_traffic_intensity'] * sites['foot_traffic_intensity'] +
            self.weights['competitor_density'] * (1 - sites['competitor_density']) +  # Invert as higher competition is worse
            self.weights['rental_burden'] * (1 - sites['rental_burden']) +           # Invert as higher burden is worse
            self.weights['seasonal_uplift'] * sites['seasonal_uplift']
        )
        
        # Normalize the opportunity score
        max_score = sites['opportunity_score'].max()
        min_score = sites['opportunity_score'].min()
        sites['opportunity_score'] = (sites['opportunity_score'] - min_score) / (max_score - min_score)
        
        # Sort by opportunity score (descending)
        sites = sites.sort_values('opportunity_score', ascending=False).reset_index(drop=True)
        
        # Save the site scores
        self.site_scores = sites
        
        return sites
    
    def cluster_locations(self, sites: pd.DataFrame, method: str = 'kmeans', n_clusters: int = 5) -> pd.DataFrame:
        """
        Cluster potential sites into retail hotspots
        
        Args:
            sites: DataFrame with site information
            method: Clustering method ('kmeans' or 'dbscan')
            n_clusters: Number of clusters for KMeans
            
        Returns:
            DataFrame with site information including cluster assignments
        """
        result = sites.copy()
        
        # Extract coordinates for clustering
        coordinates = result[['latitude', 'longitude']].values
        
        # Scale the coordinates
        scaler = StandardScaler()
        scaled_coordinates = scaler.fit_transform(coordinates)
        
        if method == 'kmeans':
            # Apply KMeans clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            result['cluster'] = kmeans.fit_predict(scaled_coordinates)
            
            # Calculate cluster centers
            cluster_centers = kmeans.cluster_centers_
            # Convert back to original scale
            cluster_centers = scaler.inverse_transform(cluster_centers)
            
            # Add cluster centers to the result
            cluster_info = pd.DataFrame({
                'cluster': range(n_clusters),
                'cluster_center_lat': cluster_centers[:, 0],
                'cluster_center_lon': cluster_centers[:, 1]
            })
            
            # Calculate average opportunity score for each cluster
            cluster_scores = result.groupby('cluster')['opportunity_score'].mean().reset_index()
            cluster_scores.rename(columns={'opportunity_score': 'cluster_avg_score'}, inplace=True)
            
            cluster_info = pd.merge(cluster_info, cluster_scores, on='cluster', how='left')
            
        elif method == 'dbscan':
            # Apply DBSCAN clustering
            dbscan = DBSCAN(eps=0.1, min_samples=2)
            result['cluster'] = dbscan.fit_predict(scaled_coordinates)
            
            # Calculate cluster centers and info
            cluster_info = result.groupby('cluster').agg({
                'latitude': 'mean',
                'longitude': 'mean',
                'opportunity_score': 'mean'
            }).reset_index()
            
            cluster_info.rename(columns={
                'latitude': 'cluster_center_lat',
                'longitude': 'cluster_center_lon',
                'opportunity_score': 'cluster_avg_score'
            }, inplace=True)
            
        # Add cluster information
        result = pd.merge(result, cluster_info, on='cluster', how='left')
        
        return result

import random

if __name__ == "__main__":
    from data_loader import DataLoader
    
    # Load data
    data = DataLoader.load_all_data()
    
    # Initialize analytics
    analytics = LocationAnalytics(data)
    
    # Compute all metrics
    metrics = analytics.compute_all_metrics()
    print("Computed metrics:")
    for name, df in metrics.items():
        print(f"- {name}: {df.shape}")
    
    # Generate potential sites
    print("\nGenerating potential sites...")
    potential_sites = analytics.generate_potential_sites(20)
    print(f"Generated {len(potential_sites)} potential sites")
    
    # Set custom weights
    analytics.set_weights({
        'affluence_index': 0.3,
        'foot_traffic_intensity': 0.3,
        'competitor_density': -0.15,
        'rental_burden': -0.15,
        'seasonal_uplift': 0.1
    })
    
    # Calculate opportunity scores
    site_scores = analytics.compute_opportunity_score(potential_sites)
    print("\nTop 5 sites by opportunity score:")
    print(site_scores.head(5)[['site_name', 'governorate', 'opportunity_score']])
    
    # Cluster sites
    clustered_sites = analytics.cluster_locations(site_scores)
    print("\nClustered sites information:")
    print(f"Number of clusters: {clustered_sites['cluster'].nunique()}")
    cluster_summary = clustered_sites.groupby('cluster').agg({
        'site_id': 'count',
        'opportunity_score': 'mean',
        'cluster_avg_score': 'first'
    }).reset_index()
    print(cluster_summary)
