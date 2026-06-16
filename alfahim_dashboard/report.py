import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import folium
import io
import base64
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
from weasyprint import HTML, CSS
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from data_loader import DataLoader
from analytics import LocationAnalytics
from viz import LocationVisualizer

class ReportGenerator:
    """Generate PDF reports for AlFahim retail location analytics"""
    
    def __init__(self, data: Dict[str, pd.DataFrame], site_scores: pd.DataFrame):
        """
        Initialize with data and site scores
        
        Args:
            data: Dictionary of all datasets
            site_scores: DataFrame with scored potential sites
        """
        self.data = data
        self.site_scores = site_scores
        self.visualizer = LocationVisualizer(data, site_scores)
    
    def generate_report_weasyprint(self, output_path: str = "alfahim_location_report.pdf") -> str:
        """
        Generate a PDF report using WeasyPrint
        
        Args:
            output_path: Path to save the PDF report
            
        Returns:
            Path to the generated PDF
        """
        # Create HTML content
        html_content = self._create_html_report()
        
        # CSS for styling
        css_content = """
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            color: #333;
        }
        .header {
            background-color: #1a5276;
            color: white;
            padding: 20px;
            text-align: center;
            margin-bottom: 20px;
        }
        .section {
            margin-bottom: 30px;
            padding: 15px;
            background-color: #f9f9f9;
            border-radius: 5px;
        }
        h1 {
            margin: 0;
            font-size: 28px;
        }
        h2 {
            color: #1a5276;
            border-bottom: 1px solid #1a5276;
            padding-bottom: 5px;
        }
        h3 {
            color: #2874a6;
        }
        .site-card {
            border: 1px solid #ddd;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 5px;
            background-color: white;
        }
        .metrics {
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
        }
        .metric {
            width: 30%;
            margin-bottom: 10px;
        }
        .metric-name {
            font-weight: bold;
            color: #2874a6;
        }
        .metric-value {
            font-size: 18px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }
        th {
            background-color: #2874a6;
            color: white;
            text-align: left;
            padding: 8px;
        }
        td {
            border: 1px solid #ddd;
            padding: 8px;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        .map-container {
            width: 100%;
            height: 500px;
            margin-bottom: 20px;
        }
        .footer {
            margin-top: 30px;
            text-align: center;
            font-size: 12px;
            color: #777;
        }
        .recommendations {
            background-color: #ebf5fb;
            padding: 15px;
            border-left: 4px solid #3498db;
            margin-bottom: 20px;
        }
        """
        
        # Convert HTML to PDF
        HTML(string=html_content).write_pdf(
            output_path, 
            stylesheets=[CSS(string=css_content)]
        )
        
        return output_path
    
    def generate_report_reportlab(self, output_path: str = "alfahim_location_report.pdf") -> str:
        """
        Generate a PDF report using ReportLab
        
        Args:
            output_path: Path to save the PDF report
            
        Returns:
            Path to the generated PDF
        """
        # Create a PDF document
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        
        # Get the styles
        styles = getSampleStyleSheet()
        title_style = styles['Title']
        heading1_style = styles['Heading1']
        heading2_style = styles['Heading2']
        normal_style = styles['Normal']
        
        # Create a custom style for the section headers
        section_style = ParagraphStyle(
            'SectionStyle',
            parent=styles['Heading2'],
            textColor=colors.HexColor('#1a5276'),
            borderPadding=(0, 0, 10, 0),
            borderColor=colors.HexColor('#1a5276'),
            borderWidth=0,
            borderRadius=None,
            spaceAfter=10
        )
        
        # Create a story (list of flowables)
        story = []
        
        # Add title
        story.append(Paragraph("AlFahim HQ - Retail Location Analysis Report", title_style))
        story.append(Spacer(1, 0.25 * inch))
        
        # Add date
        current_date = datetime.now().strftime("%B %d, %Y")
        story.append(Paragraph(f"Generated on: {current_date}", normal_style))
        story.append(Spacer(1, 0.5 * inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", section_style))
        story.append(Spacer(1, 0.1 * inch))
        
        # Top 3 sites
        top_sites = self.site_scores.head(3).copy()
        summary_text = f"""
        This report presents the analysis of potential retail locations for AlFahim HQ in Bahrain. 
        Based on our analysis of {len(self.site_scores)} potential sites across multiple governorates, 
        we have identified {top_sites.iloc[0]['site_name']} in {top_sites.iloc[0]['governorate']} 
        as the most promising location with an opportunity score of {top_sites.iloc[0]['opportunity_score']:.2f}.
        """
        story.append(Paragraph(summary_text, normal_style))
        story.append(Spacer(1, 0.25 * inch))
        
        # Add top sites table
        story.append(Paragraph("Top 3 Sites by Opportunity Score", heading2_style))
        story.append(Spacer(1, 0.1 * inch))
        
        # Create table data
        table_data = [['Rank', 'Site', 'Governorate', 'Type', 'Score']]
        for i, (_, site) in enumerate(top_sites.iterrows(), 1):
            table_data.append([
                str(i),
                site['site_name'],
                site['governorate'],
                site['site_type'],
                f"{site['opportunity_score']:.2f}"
            ])
        
        # Create table
        table = Table(table_data, colWidths=[0.5 * inch, 1.5 * inch, 1.5 * inch, 1.5 * inch, 1 * inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2874a6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(table)
        story.append(Spacer(1, 0.25 * inch))
        
        # Add detailed analysis for the top site
        top_site = top_sites.iloc[0]
        story.append(Paragraph("Detailed Analysis of Top Site", heading2_style))
        story.append(Spacer(1, 0.1 * inch))
        
        # Create a detailed description
        details_text = f"""
        The top-ranked site ({top_site['site_name']}) is located in {top_site['governorate']} governorate 
        with a site type of {top_site['site_type']}. This location offers {top_site['available_sqm']} sq.m of available space.
        
        Key performance metrics for this site:
        - Affluence Index: {top_site.get('affluence_index', 'N/A'):.2f if 'affluence_index' in top_site else 'N/A'}
        - Foot Traffic Intensity: {top_site.get('foot_traffic_intensity', 'N/A'):.2f if 'foot_traffic_intensity' in top_site else 'N/A'}
        - Competitor Density: {top_site.get('competitor_density', 'N/A'):.2f if 'competitor_density' in top_site else 'N/A'}
        - Rental Burden: {top_site.get('rental_burden', 'N/A'):.2f if 'rental_burden' in top_site else 'N/A'}
        - Seasonal Uplift: {top_site.get('seasonal_uplift', 'N/A'):.2f if 'seasonal_uplift' in top_site else 'N/A'}
        
        The high opportunity score is driven primarily by 
        {self._get_top_site_strength(top_site)}.
        """
        story.append(Paragraph(details_text, normal_style))
        story.append(Spacer(1, 0.25 * inch))
        
        # Add visualization - Create a bar chart for top 10 sites
        plt.figure(figsize=(8, 5))
        top10_sites = self.site_scores.head(10).copy()
        top10_sites = top10_sites.sort_values('opportunity_score', ascending=True)  # Reverse for horizontal bar
        plt.barh(top10_sites['site_name'], top10_sites['opportunity_score'], color='skyblue')
        plt.xlabel('Opportunity Score')
        plt.ylabel('Site')
        plt.title('Top 10 Sites by Opportunity Score')
        plt.tight_layout()
        
        # Save the plot to a bytes buffer
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=300)
        buffer.seek(0)
        
        # Add the image to the report
        img = Image(buffer, width=6*inch, height=4*inch)
        story.append(img)
        story.append(Spacer(1, 0.25 * inch))
        
        # Add Key Metrics Analysis section
        story.append(Paragraph("Key Metrics Analysis", section_style))
        story.append(Spacer(1, 0.1 * inch))
        
        # Governorate comparison
        gov_scores = self.site_scores.groupby('governorate')['opportunity_score'].mean().sort_values(ascending=False).reset_index()
        gov_scores_text = "Governorate Average Scores:\n"
        for _, row in gov_scores.iterrows():
            gov_scores_text += f"- {row['governorate']}: {row['opportunity_score']:.2f}\n"
        
        story.append(Paragraph(gov_scores_text, normal_style))
        story.append(Spacer(1, 0.25 * inch))
        
        # Add Recommendations section
        story.append(Paragraph("Strategic Recommendations", section_style))
        story.append(Spacer(1, 0.1 * inch))
        
        # Create recommendations
        recs_text = f"""
        Based on our analysis, we recommend the following actions:
        
        1. Prioritize {top_sites.iloc[0]['site_name']} in {top_sites.iloc[0]['governorate']} for immediate consideration.
        
        2. Conduct detailed site visits to the top 3 locations to validate our analytical findings.
        
        3. Focus expansion efforts in {gov_scores.iloc[0]['governorate']} governorate, which shows the strongest overall potential.
        
        4. Consider {self._get_strategic_recommendation()} to align with the optimal site characteristics.
        
        5. Develop a phased approach for store openings, starting with the highest-scoring location and expanding based on performance.
        """
        story.append(Paragraph(recs_text, normal_style))
        story.append(Spacer(1, 0.25 * inch))
        
        # Add Next Steps section
        story.append(Paragraph("Next Steps", section_style))
        story.append(Spacer(1, 0.1 * inch))
        
        next_steps = """
        1. Schedule site visits to top 3 locations within the next 2 weeks
        2. Engage with property managers/landlords to explore leasing options
        3. Conduct detailed financial modeling for the top site
        4. Develop store layout and design concepts tailored to the recommended location
        5. Create a timeline and budget for store opening
        """
        story.append(Paragraph(next_steps, normal_style))
        
        # Add footer
        story.append(Spacer(1, 0.5 * inch))
        footer_text = "This report was generated using AlFahim HQ's Retail Location Analytics dashboard. The analysis is based on demographic, foot traffic, competitor, and rental data across Bahrain."
        story.append(Paragraph(footer_text, normal_style))
        
        # Build the PDF
        doc.build(story)
        
        return output_path
    
    def _create_html_report(self) -> str:
        """Create HTML content for the report"""
        # Get top sites
        top_sites = self.site_scores.head(10).copy()
        top3_sites = top_sites.head(3)
        
        # Create bar chart of top 10 sites
        plt.figure(figsize=(10, 6))
        sites_plot = top_sites.sort_values('opportunity_score', ascending=True)  # For horizontal bar
        plt.barh(sites_plot['site_name'], sites_plot['opportunity_score'], color='skyblue')
        plt.xlabel('Opportunity Score')
        plt.ylabel('Site')
        plt.title('Top 10 Sites by Opportunity Score')
        plt.tight_layout()
        
        # Save plot to base64 string
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100)
        buffer.seek(0)
        plot_data = base64.b64encode(buffer.read()).decode('utf-8')
        
        # Create folium map of top sites
        bahrain_center = [26.0667, 50.5577]
        m = folium.Map(location=bahrain_center, zoom_start=11, 
                     tiles='CartoDB positron')
        
        # Add top sites to map
        for _, row in top3_sites.iterrows():
            # Use score to determine color
            score = row['opportunity_score']
            if score >= 0.75:
                color = 'darkgreen'
            elif score >= 0.5:
                color = 'green'
            elif score >= 0.25:
                color = 'orange'
            else:
                color = 'red'
                
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=score * 15,  # Scale radius by score
                popup=f"Site {row['site_id']}: Score {score:.2f}",
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.6
            ).add_to(m)
        
        # Save map to HTML string
        map_html = m.get_root().render()
        
        # Create the complete HTML report
        current_date = datetime.now().strftime("%B %d, %Y")
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>AlFahim HQ - Retail Location Analysis Report</title>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
        </head>
        <body>
            <div class="header">
                <h1>AlFahim HQ - Retail Location Analysis Report</h1>
                <p>Generated on: {current_date}</p>
            </div>
            
            <div class="section">
                <h2>Executive Summary</h2>
                <p>
                    This report presents the analysis of potential retail locations for AlFahim HQ in Bahrain.
                    Based on our analysis of {len(self.site_scores)} potential sites across multiple governorates,
                    we have identified {top3_sites.iloc[0]['site_name']} in {top3_sites.iloc[0]['governorate']} 
                    as the most promising location with an opportunity score of {top3_sites.iloc[0]['opportunity_score']:.2f}.
                </p>
                
                <h3>Top 3 Sites by Opportunity Score</h3>
                <table>
                    <tr>
                        <th>Rank</th>
                        <th>Site</th>
                        <th>Governorate</th>
                        <th>Type</th>
                        <th>Score</th>
                    </tr>
        """
        
        # Add top 3 sites to table
        for i, (_, site) in enumerate(top3_sites.iterrows(), 1):
            html += f"""
                    <tr>
                        <td>{i}</td>
                        <td>{site['site_name']}</td>
                        <td>{site['governorate']}</td>
                        <td>{site['site_type']}</td>
                        <td>{site['opportunity_score']:.2f}</td>
                    </tr>
            """
        
        html += """
                </table>
            </div>
            
            <div class="section">
                <h2>Detailed Analysis of Top Site</h2>
        """
        
        # Add detailed info for top site
        top_site = top3_sites.iloc[0]
        html += f"""
                <div class="site-card">
                    <h3>{top_site['site_name']} ({top_site['governorate']})</h3>
                    <p>Site Type: {top_site['site_type']}</p>
                    <p>Available Area: {top_site['available_sqm']} sq.m</p>
                    
                    <h4>Key Metrics:</h4>
                    <div class="metrics">
        """
        
        # Add metrics for top site
        metrics = {
            'Affluence Index': top_site.get('affluence_index', 'N/A'),
            'Foot Traffic': top_site.get('foot_traffic_intensity', 'N/A'),
            'Competitor Density': top_site.get('competitor_density', 'N/A'),
            'Rental Burden': top_site.get('rental_burden', 'N/A'),
            'Seasonal Uplift': top_site.get('seasonal_uplift', 'N/A')
        }
        
        for name, value in metrics.items():
            if value != 'N/A':
                html += f"""
                        <div class="metric">
                            <div class="metric-name">{name}</div>
                            <div class="metric-value">{value:.2f}</div>
                        </div>
                """
            else:
                html += f"""
                        <div class="metric">
                            <div class="metric-name">{name}</div>
                            <div class="metric-value">{value}</div>
                        </div>
                """
        
        html += f"""
                    </div>
                    
                    <p>The high opportunity score is driven primarily by {self._get_top_site_strength(top_site)}.</p>
                </div>
        """
        
        # Add visualization
        html += f"""
                <h3>Top 10 Sites Comparison</h3>
                <img src="data:image/png;base64,{plot_data}" alt="Top 10 Sites Comparison" style="width:100%;">
                
                <h3>Map of Top Sites</h3>
                <div class="map-container">
                    {map_html}
                </div>
            </div>
            
            <div class="section">
                <h2>Strategic Recommendations</h2>
                
                <div class="recommendations">
                    <p>Based on our analysis, we recommend the following actions:</p>
                    
                    <p>1. Prioritize {top3_sites.iloc[0]['site_name']} in {top3_sites.iloc[0]['governorate']} for immediate consideration.</p>
                    
                    <p>2. Conduct detailed site visits to the top 3 locations to validate our analytical findings.</p>
        """
        
        # Add governorate recommendation
        gov_scores = self.site_scores.groupby('governorate')['opportunity_score'].mean().sort_values(ascending=False).reset_index()
        html += f"""
                    <p>3. Focus expansion efforts in {gov_scores.iloc[0]['governorate']} governorate, which shows the strongest overall potential.</p>
                    
                    <p>4. Consider {self._get_strategic_recommendation()} to align with the optimal site characteristics.</p>
                    
                    <p>5. Develop a phased approach for store openings, starting with the highest-scoring location and expanding based on performance.</p>
                </div>
            </div>
            
            <div class="section">
                <h2>Next Steps</h2>
                <ol>
                    <li>Schedule site visits to top 3 locations within the next 2 weeks</li>
                    <li>Engage with property managers/landlords to explore leasing options</li>
                    <li>Conduct detailed financial modeling for the top site</li>
                    <li>Develop store layout and design concepts tailored to the recommended location</li>
                    <li>Create a timeline and budget for store opening</li>
                </ol>
            </div>
            
            <div class="footer">
                <p>This report was generated using AlFahim HQ's Retail Location Analytics dashboard. The analysis is based on demographic, foot traffic, competitor, and rental data across Bahrain.</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _get_top_site_strength(self, site: pd.Series) -> str:
        """
        Determine the top strength of the site
        
        Args:
            site: Series with site data
            
        Returns:
            String description of the site's top strength
        """
        strengths = []
        
        # Check each metric
        if 'affluence_index' in site and site['affluence_index'] > 0.7:
            strengths.append("high affluence index")
        
        if 'foot_traffic_intensity' in site and site['foot_traffic_intensity'] > 0.7:
            strengths.append("strong foot traffic")
        
        if 'competitor_density' in site and site['competitor_density'] < 0.3:
            strengths.append("low competition")
        
        if 'rental_burden' in site and site['rental_burden'] < 0.3:
            strengths.append("favorable rental rates")
        
        if 'seasonal_uplift' in site and site['seasonal_uplift'] > 0.7:
            strengths.append("strong seasonal uplift")
        
        if not strengths:
            return "a good balance across all metrics"
        
        if len(strengths) == 1:
            return f"its {strengths[0]}"
        
        return f"its {', '.join(strengths[:-1])} and {strengths[-1]}"
    
    def _get_strategic_recommendation(self) -> str:
        """
        Generate a strategic recommendation based on data analysis
        
        Returns:
            Strategic recommendation text
        """
        # Check which governorate has the highest opportunity scores
        gov_scores = self.site_scores.groupby('governorate')['opportunity_score'].mean().sort_values(ascending=False)
        top_gov = gov_scores.index[0]
        
        # Check the characteristics of the top sites
        top_sites = self.site_scores.head(5)
        
        # Site type preference
        site_type_counts = top_sites['site_type'].value_counts()
        preferred_site_type = site_type_counts.index[0] if not site_type_counts.empty else "mixed site types"
        
        # Create recommendation
        if preferred_site_type == "Mall":
            return f"a focus on mall locations in {top_gov}, with emphasis on those offering entertainment and food courts to drive foot traffic"
        elif preferred_site_type == "High Street":
            return f"high street locations in {top_gov} with high visibility and strategic positioning near complementary retailers"
        else:
            return f"a diverse approach targeting both mall and high street locations in {top_gov}, prioritizing areas with high affluence and moderate competition"

if __name__ == "__main__":
    # Load data
    data = DataLoader.load_all_data()
    
    # Initialize analytics
    analytics = LocationAnalytics(data)
    
    # Compute metrics
    analytics.compute_all_metrics()
    
    # Generate potential sites
    potential_sites = analytics.generate_potential_sites(20)
    
    # Calculate opportunity scores
    site_scores = analytics.compute_opportunity_score(potential_sites)
    
    # Initialize report generator
    report_gen = ReportGenerator(data, site_scores)
    
    # Generate reports using both methods
    weasyprint_path = report_gen.generate_report_weasyprint("alfahim_location_report_weasyprint.pdf")
    reportlab_path = report_gen.generate_report_reportlab("alfahim_location_report_reportlab.pdf")
    
    print(f"Generated WeasyPrint report: {weasyprint_path}")
    print(f"Generated ReportLab report: {reportlab_path}")
