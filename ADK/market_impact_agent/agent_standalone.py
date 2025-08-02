"""
Standalone Market Impact Agent 
Following ADK patterns but working locally until dependency conflicts are resolved
"""

import pandas as pd
import numpy as np
from datetime import datetime
from fuzzywuzzy import fuzz, process
import json
import os


class MarketImpactAgent:
    """Market Impact Analysis Agent following ADK patterns"""
    
    def __init__(self):
        self.name = "market_impact_agent"
        self.description = "Agent to analyze market news impact on client portfolios by matching securities and calculating potential financial effects."
        self.portfolio_data = None
        self.market_news = None
    
    def load_portfolio_data(self) -> dict:
        """Load and analyze portfolio data from Excel file.
        
        Returns:
            dict: A dictionary containing the portfolio analysis results with a 'status' key ('success' or 'error') 
            and either 'data' with portfolio information or 'error_message' if an error occurred.
        """
        try:
            if not os.path.exists('WealthPortfolioData.xlsx'):
                return {"status": "error", "error_message": "WealthPortfolioData.xlsx not found in current directory"}
            
            df = pd.read_excel('WealthPortfolioData.xlsx')
            self.portfolio_data = df
            
            # Clean and process data
            df = df.dropna(subset=['Security Description', 'Instrument Type'])
            df['Security Description Clean'] = df['Security Description'].str.strip().str.upper()
            
            # Get summary statistics
            summary = {
                "total_records": len(df),
                "unique_advisors": df['Advisor'].nunique(),
                "unique_clients": df['Investor Name'].nunique(),
                "unique_securities": df['Security Description'].nunique(),
                "instrument_types": df['Instrument Type'].value_counts().to_dict(),
                "advisors": df['Advisor'].unique().tolist(),
                "sample_securities": df['Security Description'].unique()[:10].tolist()
            }
            
            return {
                "status": "success",
                "data": summary,
                "message": f"Successfully loaded {len(df)} portfolio records"
            }
            
        except Exception as e:
            return {"status": "error", "error_message": f"Error loading portfolio data: {str(e)}"}

    def load_market_news(self) -> dict:
        """Load and analyze market news data from Excel file.
        
        Returns:
            dict: A dictionary containing the market news analysis results with a 'status' key ('success' or 'error') 
            and either 'data' with news information or 'error_message' if an error occurred.
        """
        try:
            if not os.path.exists('MaketNews.xlsx'):
                return {"status": "error", "error_message": "MaketNews.xlsx not found in current directory"}
            
            df = pd.read_excel('MaketNews.xlsx')
            self.market_news = df
            
            # Clean and process data
            df['SYMBOL Clean'] = df['SYMBOL'].str.strip().str.upper()
            df['Description Clean'] = df['Description'].str.strip().str.upper()
            
            # Map impact severity to numeric values
            impact_mapping = {
                'Very Positive': 2,
                'Positive': 1,
                'Low Impact': 0,
                'No Impacts': 0,
                'Negative': -1,
                'Very Negative': -2,
                'Investment Review Required': -3
            }
            df['Impact Score'] = df['Impacts'].map(impact_mapping)
            
            # Get summary statistics
            summary = {
                "total_news_items": len(df),
                "unique_symbols": df['SYMBOL'].nunique(),
                "impact_distribution": df['Impacts'].value_counts().to_dict(),
                "countries": df['Country'].unique().tolist(),
                "symbols": df['SYMBOL'].unique()[:10].tolist(),
                "latest_news_date": df['Market News - Date'].max().strftime('%Y-%m-%d') if not df.empty else None,
                "earliest_news_date": df['Market News - Date'].min().strftime('%Y-%m-%d') if not df.empty else None
            }
            
            return {
                "status": "success",
                "data": summary,
                "message": f"Successfully loaded {len(df)} market news records"
            }
            
        except Exception as e:
            return {"status": "error", "error_message": f"Error loading market news: {str(e)}"}

    def analyze_market_impact(self, threshold: int = 80) -> dict:
        """Analyze which clients are affected by market news through security matching.
        
        Args:
            threshold: Confidence threshold for fuzzy matching (default 80)
        
        Returns:
            dict: A dictionary containing the impact analysis results with a 'status' key ('success' or 'error') 
            and detailed impact information or 'error_message' if an error occurred.
        """
        try:
            # Load both datasets if not already loaded
            if self.portfolio_data is None:
                portfolio_result = self.load_portfolio_data()
                if portfolio_result['status'] != 'success':
                    return portfolio_result
            
            if self.market_news is None:
                news_result = self.load_market_news()
                if news_result['status'] != 'success':
                    return news_result
            
            portfolio_df = self.portfolio_data.copy()
            news_df = self.market_news.copy()
            
            # Clean data
            portfolio_df = portfolio_df.dropna(subset=['Security Description', 'Instrument Type'])
            portfolio_df['Security Description Clean'] = portfolio_df['Security Description'].str.strip().str.upper()
            
            news_df['SYMBOL Clean'] = news_df['SYMBOL'].str.strip().str.upper()
            news_df['Description Clean'] = news_df['Description'].str.strip().str.upper()
            
            # Map impact scores
            impact_mapping = {
                'Very Positive': 2, 'Positive': 1, 'Low Impact': 0, 'No Impacts': 0,
                'Negative': -1, 'Very Negative': -2, 'Investment Review Required': -3
            }
            news_df['Impact Score'] = news_df['Impacts'].map(impact_mapping)
            
            # Find matching securities
            matches = []
            portfolio_securities = portfolio_df['Security Description Clean'].unique()
            
            for idx, news_row in news_df.iterrows():
                news_symbol = news_row['SYMBOL Clean']
                news_desc = news_row['Description Clean']
                
                # Try symbol matching first
                symbol_matches = portfolio_df[
                    portfolio_df['Security Description Clean'].str.contains(news_symbol, na=False)
                ]
                
                if not symbol_matches.empty:
                    for _, portfolio_row in symbol_matches.iterrows():
                        matches.append({
                            'portfolio_security': portfolio_row['Security Description'],
                            'news_symbol': news_row['SYMBOL'],
                            'news_description': news_row['Description'],
                            'match_type': 'symbol',
                            'confidence': 100,
                            'impact': news_row['Impacts'],
                            'impact_score': news_row['Impact Score'],
                            'news_date': news_row['Market News - Date'].strftime('%Y-%m-%d')
                        })
                else:
                    # Try fuzzy matching
                    best_match = process.extractOne(news_desc, portfolio_securities, scorer=fuzz.partial_ratio)
                    
                    if best_match and best_match[1] >= threshold:
                        portfolio_matches = portfolio_df[
                            portfolio_df['Security Description Clean'] == best_match[0]
                        ]
                        
                        for _, portfolio_row in portfolio_matches.iterrows():
                            matches.append({
                                'portfolio_security': portfolio_row['Security Description'],
                                'news_symbol': news_row['SYMBOL'],
                                'news_description': news_row['Description'],
                                'match_type': 'fuzzy',
                                'confidence': best_match[1],
                                'impact': news_row['Impacts'],
                                'impact_score': news_row['Impact Score'],
                                'news_date': news_row['Market News - Date'].strftime('%Y-%m-%d')
                            })
            
            if not matches:
                return {
                    "status": "success",
                    "data": {"matches": 0, "affected_clients": 0},
                    "message": "No matching securities found between portfolio and market news"
                }
            
            # Analyze client impact
            client_impacts = []
            matches_df = pd.DataFrame(matches)
            
            for _, match in matches_df.iterrows():
                affected_clients = portfolio_df[
                    portfolio_df['Security Description'] == match['portfolio_security']
                ]
                
                for _, client in affected_clients.iterrows():
                    market_value = 0
                    try:
                        if isinstance(client['Account Investment Book Value'], (int, float)):
                            market_value = client['Account Investment Book Value']
                    except:
                        market_value = 0
                    
                    # Calculate potential impact (10% max impact based on sentiment)
                    potential_impact = market_value * (match['impact_score'] * 0.1)
                    
                    client_impacts.append({
                        'advisor': client['Advisor'],
                        'client_name': client['Investor Name'],
                        'client_type': client['Investor Type Desc'],
                        'security': match['portfolio_security'],
                        'news_symbol': match['news_symbol'],
                        'impact_type': match['impact'],
                        'impact_score': match['impact_score'],
                        'holdings_value': market_value,
                        'potential_impact_usd': potential_impact,
                        'confidence': match['confidence'],
                        'news_date': match['news_date']
                    })
            
            # Generate summary
            impacts_df = pd.DataFrame(client_impacts)
            
            summary = {
                "total_matches": len(matches),
                "symbol_matches": len([m for m in matches if m['match_type'] == 'symbol']),
                "fuzzy_matches": len([m for m in matches if m['match_type'] == 'fuzzy']),
                "affected_clients": impacts_df['client_name'].nunique(),
                "affected_advisors": impacts_df['advisor'].nunique(),
                "affected_securities": impacts_df['security'].nunique(),
                "total_potential_impact": impacts_df['potential_impact_usd'].sum(),
                "impact_by_type": impacts_df.groupby('impact_type')['client_name'].nunique().to_dict(),
                "top_affected_clients": impacts_df.groupby('client_name')['potential_impact_usd'].sum().nlargest(5).to_dict(),
                "advisor_breakdown": impacts_df.groupby('advisor').agg({
                    'client_name': 'nunique',
                    'potential_impact_usd': 'sum'
                }).to_dict()
            }
            
            return {
                "status": "success",
                "data": {
                    "summary": summary,
                    "sample_impacts": client_impacts[:10],  # First 10 impacts as examples
                    "high_impact_alerts": [
                        impact for impact in client_impacts 
                        if impact['impact_score'] < -1  # Negative impacts requiring attention
                    ][:5]
                },
                "message": f"Analysis complete: {summary['affected_clients']} clients affected by {summary['total_matches']} security matches"
            }
            
        except Exception as e:
            return {"status": "error", "error_message": f"Error during impact analysis: {str(e)}"}

    def get_client_portfolio(self, client_name: str) -> dict:
        """Get detailed portfolio information for a specific client.
        
        Args:
            client_name: Name of the client to analyze
        
        Returns:
            dict: A dictionary containing the client's portfolio information with a 'status' key ('success' or 'error') 
            and detailed portfolio data or 'error_message' if an error occurred.
        """
        try:
            if self.portfolio_data is None:
                portfolio_result = self.load_portfolio_data()
                if portfolio_result['status'] != 'success':
                    return portfolio_result
            
            df = self.portfolio_data.copy()
            
            # Find client data
            client_data = df[df['Investor Name'].str.contains(client_name, case=False, na=False)]
            
            if client_data.empty:
                available_clients = df['Investor Name'].unique()[:10].tolist()
                return {
                    "status": "error", 
                    "error_message": f"Client '{client_name}' not found. Available clients include: {available_clients}"
                }
            
            # Calculate portfolio summary
            total_value = client_data['Account Investment Book Value'].sum()
            portfolio_summary = {
                "client_name": client_data['Investor Name'].iloc[0],
                "advisor": client_data['Advisor'].iloc[0],
                "client_type": client_data['Investor Type Desc'].iloc[0],
                "total_portfolio_value": total_value,
                "number_of_holdings": len(client_data),
                "securities": client_data[['Security Description', 'Instrument Type', 'Units', 'Account Investment Book Value']].to_dict('records'),
                "currency": client_data['Account Currency'].iloc[0] if 'Account Currency' in client_data.columns else 'USD',
                "instrument_breakdown": client_data['Instrument Type'].value_counts().to_dict()
            }
            
            return {
                "status": "success",
                "data": portfolio_summary,
                "message": f"Portfolio details for {client_name}: {len(client_data)} holdings worth ${total_value:,.2f}"
            }
            
        except Exception as e:
            return {"status": "error", "error_message": f"Error retrieving client portfolio: {str(e)}"}

    def get_security_exposure(self, security_name: str) -> dict:
        """Analyze which clients have exposure to a specific security.
        
        Args:
            security_name: Name or symbol of the security to analyze
        
        Returns:
            dict: A dictionary containing security exposure analysis with a 'status' key ('success' or 'error') 
            and exposure details or 'error_message' if an error occurred.
        """
        try:
            if self.portfolio_data is None:
                portfolio_result = self.load_portfolio_data()
                if portfolio_result['status'] != 'success':
                    return portfolio_result
            
            df = self.portfolio_data.copy()
            
            # Find securities matching the name
            security_data = df[df['Security Description'].str.contains(security_name, case=False, na=False)]
            
            if security_data.empty:
                available_securities = df['Security Description'].unique()[:10].tolist()
                return {
                    "status": "error",
                    "error_message": f"Security '{security_name}' not found. Available securities include: {available_securities}"
                }
            
            # Analyze exposure
            total_exposure = security_data['Account Investment Book Value'].sum()
            client_count = security_data['Investor Name'].nunique()
            
            client_exposures = security_data.groupby('Investor Name').agg({
                'Account Investment Book Value': 'sum',
                'Units': 'sum',
                'Advisor': 'first'
            }).reset_index()
            
            exposure_summary = {
                "security_name": security_data['Security Description'].iloc[0],
                "total_exposure_value": total_exposure,
                "number_of_clients": client_count,
                "average_exposure_per_client": total_exposure / client_count if client_count > 0 else 0,
                "client_exposures": client_exposures.to_dict('records'),
                "advisor_breakdown": security_data.groupby('Advisor')['Account Investment Book Value'].sum().to_dict()
            }
            
            return {
                "status": "success",
                "data": exposure_summary,
                "message": f"Security exposure analysis: {client_count} clients with total exposure of ${total_exposure:,.2f}"
            }
            
        except Exception as e:
            return {"status": "error", "error_message": f"Error analyzing security exposure: {str(e)}"}

    def process_query(self, query: str) -> str:
        """Process natural language queries about market impact"""
        query_lower = query.lower()
        
        if "load portfolio" in query_lower or "portfolio data" in query_lower:
            result = self.load_portfolio_data()
            return json.dumps(result, indent=2)
        
        elif "load news" in query_lower or "market news" in query_lower:
            result = self.load_market_news()
            return json.dumps(result, indent=2)
        
        elif "analyze impact" in query_lower or "market impact" in query_lower:
            result = self.analyze_market_impact()
            return json.dumps(result, indent=2)
        
        elif "client portfolio" in query_lower:
            # Extract client name from query
            words = query.split()
            client_name = " ".join(words[-2:])  # Take last two words as client name
            result = self.get_client_portfolio(client_name)
            return json.dumps(result, indent=2)
        
        elif "security exposure" in query_lower:
            # Extract security name from query
            words = query.split()
            security_name = words[-1]  # Take last word as security name
            result = self.get_security_exposure(security_name)
            return json.dumps(result, indent=2)
        
        else:
            return json.dumps({
                "status": "info",
                "message": "Available commands: load portfolio, load news, analyze impact, client portfolio [name], security exposure [name]",
                "capabilities": [
                    "Portfolio data analysis",
                    "Market news sentiment processing",
                    "Security matching and impact calculation",
                    "Client-specific portfolio analysis",
                    "Security exposure analysis"
                ]
            }, indent=2)


# Create agent instance for local testing
agent = MarketImpactAgent() 