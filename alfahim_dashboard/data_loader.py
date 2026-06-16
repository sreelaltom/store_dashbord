import os
import json
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any

# Bahrain Governorates and Districts
GOVERNORATES = {
    'Capital': ['Manama', 'Seef', 'Diplomatic Area', 'Hoora', 'Adliya'],
    'Muharraq': ['Muharraq City', 'Arad', 'Hidd', 'Galali', 'Busaiteen'],
    'Northern': ['Budaiya', 'Jannusan', 'Hamala', 'Saar', 'Jasra'],
    'Southern': ['Riffa', 'Awali', 'Isa Town', 'Zallaq', 'Durrat Al Bahrain'],
    'Central': ['Juffair', 'Zinj', 'Tubli', 'Sanad', 'Isa Town']
}

# Malls and Shopping Areas
SHOPPING_AREAS = {
    'Capital': ['City Centre Bahrain', 'Seef Mall', 'Bahrain World Trade Center', 'Bab Al Bahrain', 'Moda Mall'],
    'Muharraq': ['Dragon City', 'Muharraq Central Market', 'Seef Mall Muharraq', 'Arad Fort Market'],
    'Northern': ['El Mercado Village', 'Country Mall', 'Al Liwan'],
    'Southern': ['The Avenues', 'Nakheel Centre', 'Riffa Mall'],
    'Central': ['Oasis Mall', 'Dana Mall', 'Galleria Mall']
}

# Coordinates for governorates (approximate centers)
GOVERNORATE_COORDS = {
    'Capital': (26.2285, 50.5860),
    'Muharraq': (26.2573, 50.6527),
    'Northern': (26.1741, 50.4777),
    'Southern': (26.1169, 50.5556),
    'Central': (26.1830, 50.5479)
}

class DummyDataGenerator:
    """Generates dummy data for the AlFahim retail location dashboard"""
    
    @staticmethod
    def generate_demographic_data() -> pd.DataFrame:
        """Generate demographic data for Bahrain districts"""
        data = []
        
        for governorate, districts in GOVERNORATES.items():
            gov_lat, gov_lon = GOVERNORATE_COORDS[governorate]
            
            for district in districts:
                # Add some random variation to coordinates
                lat = gov_lat + random.uniform(-0.02, 0.02)
                lon = gov_lon + random.uniform(-0.02, 0.02)
                
                # Generate demographic metrics
                avg_income = int(random.normalvariate(
                    # Different income levels by governorate
                    {'Capital': 1500, 'Muharraq': 1200, 'Northern': 1300, 
                     'Southern': 1100, 'Central': 1400}[governorate], 
                    200
                ))
                
                population = int(random.normalvariate(
                    # Different population levels by governorate
                    {'Capital': 40000, 'Muharraq': 30000, 'Northern': 25000, 
                     'Southern': 20000, 'Central': 35000}[governorate], 
                    5000
                ))
                
                pop_density = int(random.normalvariate(
                    # Different density levels by governorate
                    {'Capital': 15000, 'Muharraq': 12000, 'Northern': 8000, 
                     'Southern': 6000, 'Central': 10000}[governorate], 
                    2000
                ))
                
                household_size = round(random.normalvariate(
                    # Household sizes
                    {'Capital': 3.8, 'Muharraq': 4.2, 'Northern': 4.5, 
                     'Southern': 4.7, 'Central': 4.0}[governorate], 
                    0.5
                ), 1)
                
                data.append({
                    'governorate': governorate,
                    'district': district,
                    'latitude': lat,
                    'longitude': lon,
                    'avg_income_bhdinar': avg_income,
                    'population': population,
                    'population_density_sqkm': pop_density,
                    'avg_household_size': household_size,
                    'retail_spend_ratio': round(random.uniform(0.15, 0.35), 2),
                    'youth_ratio': round(random.uniform(0.20, 0.45), 2)
                })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_foot_traffic_data() -> pd.DataFrame:
        """Generate foot traffic data for shopping areas"""
        data = []
        
        for governorate, malls in SHOPPING_AREAS.items():
            gov_lat, gov_lon = GOVERNORATE_COORDS[governorate]
            
            for mall in malls:
                # Add some random variation to coordinates
                lat = gov_lat + random.uniform(-0.02, 0.02)
                lon = gov_lon + random.uniform(-0.02, 0.02)
                
                # Base foot traffic based on governorate popularity
                base_traffic = {
                    'Capital': random.randint(3000, 5000),
                    'Muharraq': random.randint(2000, 3500),
                    'Northern': random.randint(1500, 3000),
                    'Southern': random.randint(1000, 2500),
                    'Central': random.randint(2500, 4000)
                }[governorate]
                
                # Generate hourly traffic patterns
                hourly_traffic = {}
                for hour in range(9, 23):  # 9 AM to 10 PM
                    # Morning pattern
                    if 9 <= hour < 12:
                        multiplier = random.uniform(0.3, 0.6)
                    # Lunch peak
                    elif 12 <= hour < 14:
                        multiplier = random.uniform(0.7, 0.9)
                    # Afternoon lull
                    elif 14 <= hour < 17:
                        multiplier = random.uniform(0.4, 0.7)
                    # Evening peak
                    elif 17 <= hour < 21:
                        multiplier = random.uniform(0.8, 1.0)
                    # Late evening decline
                    else:
                        multiplier = random.uniform(0.5, 0.8)
                        
                    hourly_traffic[str(hour)] = int(base_traffic * multiplier)
                
                # Generate day of week pattern
                daily_multipliers = {
                    'Monday': random.uniform(0.6, 0.8),
                    'Tuesday': random.uniform(0.6, 0.8),
                    'Wednesday': random.uniform(0.7, 0.9),
                    'Thursday': random.uniform(0.8, 1.0),
                    'Friday': random.uniform(0.9, 1.1),
                    'Saturday': random.uniform(0.9, 1.1),
                    'Sunday': random.uniform(0.7, 0.9)
                }
                
                data.append({
                    'name': mall,
                    'governorate': governorate,
                    'latitude': lat,
                    'longitude': lon,
                    'avg_daily_traffic': base_traffic,
                    'hourly_traffic': hourly_traffic,
                    'daily_multipliers': daily_multipliers,
                    'has_entertainment': random.random() > 0.5,
                    'has_food_court': random.random() > 0.3,
                    'has_cinema': random.random() > 0.7,
                    'parking_capacity': random.randint(200, 2000)
                })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_competitor_data() -> pd.DataFrame:
        """Generate data for competitor apparel stores"""
        competitor_brands = [
            "Zara", "H&M", "Mango", "American Eagle", "Adidas", "Nike", 
            "Lacoste", "Massimo Dutti", "Bershka", "Pull & Bear", "Tommy Hilfiger", 
            "Calvin Klein", "Reebok", "New Balance", "GAP", "Banana Republic"
        ]
        
        data = []
        for governorate, malls in SHOPPING_AREAS.items():
            gov_lat, gov_lon = GOVERNORATE_COORDS[governorate]
            
            # Number of competitors depends on governorate
            num_competitors = {
                'Capital': random.randint(12, 20),
                'Muharraq': random.randint(8, 15),
                'Northern': random.randint(5, 10),
                'Southern': random.randint(4, 8),
                'Central': random.randint(8, 15)
            }[governorate]
            
            for _ in range(num_competitors):
                # Randomly select a mall or create a street location
                if random.random() > 0.3:  # 70% chance to be in a mall
                    location = random.choice(malls)
                    location_type = "Mall"
                else:
                    location = f"{random.choice(GOVERNORATES[governorate])} Street"
                    location_type = "Street"
                
                # Add some random variation to coordinates
                lat = gov_lat + random.uniform(-0.03, 0.03)
                lon = gov_lon + random.uniform(-0.03, 0.03)
                
                # Randomly select a brand
                brand = random.choice(competitor_brands)
                
                data.append({
                    'brand': brand,
                    'location_name': location,
                    'location_type': location_type,
                    'governorate': governorate,
                    'latitude': lat,
                    'longitude': lon,
                    'store_size_sqm': random.randint(150, 800),
                    'years_in_operation': random.randint(1, 15),
                    'price_segment': random.choice(['Budget', 'Mid-range', 'Premium', 'Luxury']),
                    'product_overlap': round(random.uniform(0.1, 0.9), 2)
                })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_rental_data() -> pd.DataFrame:
        """Generate rental data for districts"""
        data = []
        
        for governorate, districts in GOVERNORATES.items():
            # Base rental rate depends on governorate
            base_rate = {
                'Capital': random.uniform(12, 18),
                'Muharraq': random.uniform(8, 14),
                'Northern': random.uniform(7, 12),
                'Southern': random.uniform(6, 10),
                'Central': random.uniform(9, 15)
            }[governorate]
            
            for district in districts:
                # Variation by district within governorate
                district_multiplier = random.uniform(0.8, 1.2)
                
                # Rental data for different property types
                for property_type in ['Mall', 'High Street', 'Commercial Complex']:
                    # Different rates for different property types
                    type_multiplier = {
                        'Mall': random.uniform(1.2, 1.5),
                        'High Street': random.uniform(0.8, 1.1),
                        'Commercial Complex': random.uniform(0.9, 1.3)
                    }[property_type]
                    
                    rental_rate = base_rate * district_multiplier * type_multiplier
                    
                    data.append({
                        'governorate': governorate,
                        'district': district,
                        'property_type': property_type,
                        'rental_rate_bhdinar_sqm': round(rental_rate, 2),
                        'vacancy_rate': round(random.uniform(0.02, 0.25), 2),
                        'avg_lease_term_years': random.randint(1, 5),
                        'service_charge_percentage': round(random.uniform(0.05, 0.15), 2)
                    })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_seasonal_data() -> pd.DataFrame:
        """Generate seasonal tourism and events data"""
        # Major events in Bahrain
        events = [
            "Bahrain Grand Prix (F1)", 
            "Bahrain National Day",
            "Bahrain International Airshow",
            "Spring of Culture Festival",
            "Bahrain Shopping Festival",
            "Bahrain Summer Festival",
            "Eid Al-Fitr",
            "Eid Al-Adha",
            "Ashura",
            "Bahrain Jazz Festival"
        ]
        
        # Create data for a year
        data = []
        start_date = datetime(2023, 1, 1)
        
        for i in range(365):
            current_date = start_date + timedelta(days=i)
            month = current_date.month
            
            # Seasonal tourism factors
            # High season: November to April
            # Low season: May to October (hot summer)
            if 11 <= month <= 12 or 1 <= month <= 4:
                tourism_multiplier = random.uniform(1.2, 1.8)
            else:
                tourism_multiplier = random.uniform(0.7, 1.1)
            
            # Events
            current_events = []
            if month == 3 or month == 4:  # F1 in March/April
                if random.random() > 0.9:
                    current_events.append("Bahrain Grand Prix (F1)")
            
            if month == 12 and 16 <= current_date.day <= 18:  # National Day
                current_events.append("Bahrain National Day")
            
            if month == 11:  # Airshow
                if random.random() > 0.95:
                    current_events.append("Bahrain International Airshow")
            
            if 2 <= month <= 4:  # Spring festival
                if random.random() > 0.8:
                    current_events.append("Spring of Culture Festival")
            
            if month == 1 or month == 2:  # Shopping festival
                if random.random() > 0.8:
                    current_events.append("Bahrain Shopping Festival")
            
            if 6 <= month <= 8:  # Summer festival
                if random.random() > 0.8:
                    current_events.append("Bahrain Summer Festival")
            
            # Random chance for other events
            if not current_events and random.random() > 0.95:
                current_events.append(random.choice(events))
            
            # Sales uplift based on events and tourism
            base_uplift = tourism_multiplier
            event_uplift = 1.0 + (len(current_events) * random.uniform(0.1, 0.3))
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'day_of_week': current_date.strftime('%A'),
                'month': current_date.strftime('%B'),
                'tourism_factor': round(tourism_multiplier, 2),
                'events': current_events,
                'sales_uplift': round(base_uplift * event_uplift, 2)
            })
        
        return pd.DataFrame(data)

    @staticmethod
    def save_data_to_csv() -> Dict[str, str]:
        """Generate all datasets and save to CSV files"""
        # Create data directory if it doesn't exist
        os.makedirs('data', exist_ok=True)
        
        # Generate and save all datasets
        paths = {}
        
        # Demographics data
        demographics_df = DummyDataGenerator.generate_demographic_data()
        demographics_path = 'data/demographics.csv'
        demographics_df.to_csv(demographics_path, index=False)
        paths['demographics'] = demographics_path
        
        # Foot traffic data
        foot_traffic_df = DummyDataGenerator.generate_foot_traffic_data()
        # Convert dict columns to strings for CSV storage
        foot_traffic_df['hourly_traffic'] = foot_traffic_df['hourly_traffic'].apply(json.dumps)
        foot_traffic_df['daily_multipliers'] = foot_traffic_df['daily_multipliers'].apply(json.dumps)
        foot_traffic_path = 'data/foot_traffic.csv'
        foot_traffic_df.to_csv(foot_traffic_path, index=False)
        paths['foot_traffic'] = foot_traffic_path
        
        # Competitor data
        competitor_df = DummyDataGenerator.generate_competitor_data()
        competitor_path = 'data/competitors.csv'
        competitor_df.to_csv(competitor_path, index=False)
        paths['competitors'] = competitor_path
        
        # Rental data
        rental_df = DummyDataGenerator.generate_rental_data()
        rental_path = 'data/rental_rates.csv'
        rental_df.to_csv(rental_path, index=False)
        paths['rental'] = rental_path
        
        # Seasonal data
        seasonal_df = DummyDataGenerator.generate_seasonal_data()
        # Convert events list to string for CSV storage
        seasonal_df['events'] = seasonal_df['events'].apply(json.dumps)
        seasonal_path = 'data/seasonal_factors.csv'
        seasonal_df.to_csv(seasonal_path, index=False)
        paths['seasonal'] = seasonal_path
        
        return paths

class DataLoader:
    """Load data for the AlFahim retail location dashboard"""
    
    def __init__(self):
        """Initialize DataLoader with all datasets"""
        self.data = self.load_all_data()
        self.weights = {
            'affluence_index': 0.3,
            'foot_traffic': 0.25,
            'competitor_density': -0.2,
            'rental_cost': -0.15,
            'seasonal_uplift': 0.1
        }
        # Generate initial site scores
        self.site_scores = self._generate_site_scores()
        
    def get_summary_metrics(self) -> dict:
        """Get summary metrics for dashboard"""
        total_sites = len(self.site_scores)
        high_opportunity_sites = len(self.site_scores[self.site_scores['opportunity_score'] > 0.7])
        
        return {
            "total_sites": total_sites,
            "high_opportunity_sites": high_opportunity_sites,
            "existing_stores": 15, # Example value
            "avg_opportunity_score": self.site_scores['opportunity_score'].mean(),
            "high_opportunity_change": "+3",
            "avg_score_change": "+0.05"
        }
    
    def get_top_sites(self, limit: int = 5) -> pd.DataFrame:
        """Get top N sites by opportunity score"""
        return self.site_scores.sort_values('opportunity_score', ascending=False).head(limit)
    
    def get_governorates(self) -> list:
        """Get list of governorates"""
        return list(GOVERNORATES.keys())
    
    def get_filtered_sites(self, min_score: float = 0.0, governorates: list = None) -> dict:
        """Get filtered site data based on criteria"""
        filtered_scores = self.site_scores
        
        # Filter by min score
        if min_score > 0:
            filtered_scores = filtered_scores[filtered_scores['opportunity_score'] >= min_score]
        
        # Filter by governorates if provided
        if governorates and len(governorates) > 0:
            filtered_scores = filtered_scores[filtered_scores['governorate'].isin(governorates)]
        
        # Create a dict with all data needed for the map
        return {
            'potential_sites': filtered_scores,
            'existing_stores': pd.DataFrame({
                'store_name': ['Al Fahim Store ' + str(i) for i in range(1, 16)],
                'latitude': [GOVERNORATE_COORDS[g][0] + random.uniform(-0.03, 0.03) for g in random.choices(list(GOVERNORATE_COORDS.keys()), k=15)],
                'longitude': [GOVERNORATE_COORDS[g][1] + random.uniform(-0.03, 0.03) for g in random.choices(list(GOVERNORATE_COORDS.keys()), k=15)],
                'monthly_sales': [random.randint(50000, 200000) for _ in range(15)],
                'store_size': [random.randint(200, 800) for _ in range(15)]
            }),
            'competitors': self.data['competitors'],
            'population_density': pd.DataFrame({
                'latitude': [GOVERNORATE_COORDS[g][0] + random.uniform(-0.02, 0.02) for g in GOVERNORATE_COORDS for _ in range(5)],
                'longitude': [GOVERNORATE_COORDS[g][1] + random.uniform(-0.02, 0.02) for g in GOVERNORATE_COORDS for _ in range(5)],
                'density': [random.randint(100, 1000) for _ in range(5 * len(GOVERNORATE_COORDS))]
            })
        }
    
    def get_governorate_metrics(self) -> pd.DataFrame:
        """Get metrics by governorate for comparison"""
        # Group site scores by governorate and calculate averages
        return self.site_scores.groupby('governorate').agg({
            'opportunity_score': 'mean',
            'affluence_index': 'mean',
            'foot_traffic': 'mean',
            'competitor_density': 'mean',
            'rental_cost': 'mean',
            'seasonal_uplift': 'mean'
        }).reset_index()
    
    def get_governorate_summary(self) -> pd.DataFrame:
        """Get summary of opportunity by governorate for pie chart"""
        return self.site_scores.groupby('governorate').agg({
            'opportunity_score': 'mean'
        }).reset_index()
    
    def get_site_scores(self) -> pd.DataFrame:
        """Get all site scores"""
        return self.site_scores
    
    def get_metrics_data(self) -> pd.DataFrame:
        """Get metrics data for correlation analysis"""
        return self.site_scores[['opportunity_score', 'affluence_index', 
                                'foot_traffic', 'competitor_density', 
                                'rental_cost', 'seasonal_uplift']]
    
    def get_weights(self) -> dict:
        """Get current weights for opportunity score calculation"""
        return self.weights
    
    def update_weights(self, new_weights: dict) -> None:
        """Update weights and recalculate opportunity scores"""
        self.weights = new_weights
        # Recalculate scores with new weights
        self._calculate_opportunity_scores()
    
    def generate_potential_sites(self, n_sites: int = 30, clustering: bool = True, 
                               cluster_method: str = 'kmeans', n_clusters: int = 5) -> None:
        """Generate new potential sites"""
        # Generate new site scores with the specified parameters
        self.site_scores = self._generate_site_scores(n_sites)
    
    def _generate_site_scores(self, n_sites: int = 30) -> pd.DataFrame:
        """Generate site scores for potential locations"""
        sites = []
        
        # Generate sites for each governorate
        for governorate, districts in GOVERNORATES.items():
            gov_lat, gov_lon = GOVERNORATE_COORDS[governorate]
            
            # Number of sites per governorate proportional to its importance
            num_sites = int(n_sites * {
                'Capital': 0.3,
                'Muharraq': 0.2,
                'Northern': 0.15,
                'Southern': 0.15,
                'Central': 0.2
            }[governorate])
            
            for i in range(num_sites):
                # Random district
                district = random.choice(districts)
                
                # Random location within district
                lat = gov_lat + random.uniform(-0.02, 0.02)
                lon = gov_lon + random.uniform(-0.02, 0.02)
                
                # Random mall nearby
                if governorate in SHOPPING_AREAS and random.random() > 0.5:
                    nearby_mall = random.choice(SHOPPING_AREAS[governorate])
                else:
                    nearby_mall = "None"
                
                # Generate metrics
                affluence_index = random.uniform(0.3, 0.9)
                foot_traffic = random.uniform(0.2, 0.8)
                competitor_density = random.uniform(0.1, 0.7)
                rental_cost = random.uniform(0.2, 0.8)
                seasonal_uplift = random.uniform(0.3, 0.7)
                
                # Calculate opportunity score based on weights
                opportunity_score = (
                    self.weights['affluence_index'] * affluence_index +
                    self.weights['foot_traffic'] * foot_traffic +
                    self.weights['competitor_density'] * competitor_density +
                    self.weights['rental_cost'] * rental_cost +
                    self.weights['seasonal_uplift'] * seasonal_uplift
                )
                
                # Normalize to 0-1 range
                opportunity_score = max(0, min(1, (opportunity_score + 1) / 2))
                
                sites.append({
                    'site_id': f"{governorate[:3]}-{i+1}",
                    'site_name': f"{district} Site {i+1}",
                    'governorate': governorate,
                    'district': district,
                    'latitude': lat,
                    'longitude': lon,
                    'site_type': random.choice(['Mall', 'Street', 'Commercial Complex']),
                    'nearby_mall': nearby_mall,
                    'available_sqm': random.randint(150, 600),
                    'affluence_index': affluence_index,
                    'foot_traffic': foot_traffic,
                    'competitor_density': competitor_density,
                    'rental_cost': rental_cost,
                    'seasonal_uplift': seasonal_uplift,
                    'opportunity_score': opportunity_score
                })
        
        return pd.DataFrame(sites)
    
    def _calculate_opportunity_scores(self) -> None:
        """Recalculate opportunity scores based on current weights"""
        for idx, site in self.site_scores.iterrows():
            opportunity_score = (
                self.weights['affluence_index'] * site['affluence_index'] +
                self.weights['foot_traffic'] * site['foot_traffic'] +
                self.weights['competitor_density'] * site['competitor_density'] +
                self.weights['rental_cost'] * site['rental_cost'] +
                self.weights['seasonal_uplift'] * site['seasonal_uplift']
            )
            
            # Normalize to 0-1 range
            opportunity_score = max(0, min(1, (opportunity_score + 1) / 2))
            
            self.site_scores.at[idx, 'opportunity_score'] = opportunity_score

    @staticmethod
    def load_demographic_data(file_path: str = 'data/demographics.csv') -> pd.DataFrame:
        """Load demographic data from CSV"""
        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found. Generating dummy data.")
            df = DummyDataGenerator.generate_demographic_data()
            df.to_csv(file_path, index=False)
            return df
        
        return pd.read_csv(file_path)
    
    @staticmethod
    def load_foot_traffic_data(file_path: str = 'data/foot_traffic.csv') -> pd.DataFrame:
        """Load foot traffic data from CSV"""
        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found. Generating dummy data.")
            df = DummyDataGenerator.generate_foot_traffic_data()
            # Convert dict columns to strings for CSV storage
            df['hourly_traffic'] = df['hourly_traffic'].apply(json.dumps)
            df['daily_multipliers'] = df['daily_multipliers'].apply(json.dumps)
            df.to_csv(file_path, index=False)
        else:
            df = pd.read_csv(file_path)
            # Convert string back to dict
            df['hourly_traffic'] = df['hourly_traffic'].apply(json.loads)
            df['daily_multipliers'] = df['daily_multipliers'].apply(json.loads)
        
        return df
    
    @staticmethod
    def load_competitor_data(file_path: str = 'data/competitors.csv') -> pd.DataFrame:
        """Load competitor data from CSV"""
        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found. Generating dummy data.")
            df = DummyDataGenerator.generate_competitor_data()
            df.to_csv(file_path, index=False)
            return df
        
        return pd.read_csv(file_path)
    
    @staticmethod
    def load_rental_data(file_path: str = 'data/rental_rates.csv') -> pd.DataFrame:
        """Load rental data from CSV"""
        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found. Generating dummy data.")
            df = DummyDataGenerator.generate_rental_data()
            df.to_csv(file_path, index=False)
            return df
        
        return pd.read_csv(file_path)
    
    @staticmethod
    def load_seasonal_data(file_path: str = 'data/seasonal_factors.csv') -> pd.DataFrame:
        """Load seasonal data from CSV"""
        if not os.path.exists(file_path):
            print(f"Warning: {file_path} not found. Generating dummy data.")
            df = DummyDataGenerator.generate_seasonal_data()
            # Convert events list to string for CSV storage
            df['events'] = df['events'].apply(json.dumps)
            df.to_csv(file_path, index=False)
        else:
            df = pd.read_csv(file_path)
            # Convert string back to list
            df['events'] = df['events'].apply(json.loads)
        
        return df

    @staticmethod
    def load_all_data() -> Dict[str, pd.DataFrame]:
        """Load all datasets"""
        return {
            'demographics': DataLoader.load_demographic_data(),
            'foot_traffic': DataLoader.load_foot_traffic_data(),
            'competitors': DataLoader.load_competitor_data(),
            'rental': DataLoader.load_rental_data(),
            'seasonal': DataLoader.load_seasonal_data()
        }

if __name__ == "__main__":
    # Generate and save all dummy datasets
    data_paths = DummyDataGenerator.save_data_to_csv()
    print("Generated the following datasets:")
    for name, path in data_paths.items():
        print(f"- {name}: {path}")
    
    # Test loading the data
    print("\nLoading data...")
    data = DataLoader.load_all_data()
    
    # Print sample information
    for name, df in data.items():
        print(f"\n{name.capitalize()} dataset shape: {df.shape}")
        print(f"Sample data:")
        print(df.head(2))
