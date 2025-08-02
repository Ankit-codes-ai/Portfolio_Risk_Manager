from google.adk.agents import Agent
import pandas as pd
import numpy as np
from datetime import datetime
from fuzzywuzzy import fuzz, process
import json
import os


def load_portfolio_data() -> dict:
    """Load and analyze portfolio data from Excel file.
    
    Returns:
        dict: A dictionary containing the portfolio analysis results with a 'status' key ('success' or 'error') 
        and either 'data' with portfolio information or 'error_message' if an error occurred.
    """
    try:
        if not os.path.exists('WealthPortfolioData.xlsx'):
            return {"status": "error", "error_message": "WealthPortfolioData.xlsx not found in current directory"}
        
        df = pd.read_excel('WealthPortfolioData.xlsx')
        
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


def load_market_news() -> dict:
    """Load and analyze market news data from Excel file.
    
    Returns:
        dict: A dictionary containing the market news analysis results with a 'status' key ('success' or 'error') 
        and either 'data' with news information or 'error_message' if an error occurred.
    """
    try:
        if not os.path.exists('MaketNews.xlsx'):
            return {"status": "error", "error_message": "MaketNews.xlsx not found in current directory"}
        
        df = pd.read_excel('MaketNews.xlsx')
        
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


def analyze_market_impact(threshold: int = 80) -> dict:
    """Analyze which clients are affected by market news through security matching.
    
    Args:
        threshold: Confidence threshold for fuzzy matching (default 80)
    
    Returns:
        dict: A dictionary containing the impact analysis results with a 'status' key ('success' or 'error') 
        and detailed impact information or 'error_message' if an error occurred.
    """
    try:
        # Load both datasets
        if not os.path.exists('WealthPortfolioData.xlsx') or not os.path.exists('MaketNews.xlsx'):
            return {"status": "error", "error_message": "Required Excel files not found. Need WealthPortfolioData.xlsx and MaketNews.xlsx"}
        
        portfolio_df = pd.read_excel('WealthPortfolioData.xlsx')
        news_df = pd.read_excel('MaketNews.xlsx')
        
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


def get_client_portfolio(client_name: str) -> dict:
    """Get detailed portfolio information for a specific client.
    
    Args:
        client_name: Name of the client to analyze
    
    Returns:
        dict: A dictionary containing the client's portfolio information with a 'status' key ('success' or 'error') 
        and detailed portfolio data or 'error_message' if an error occurred.
    """
    try:
        if not os.path.exists('WealthPortfolioData.xlsx'):
            return {"status": "error", "error_message": "WealthPortfolioData.xlsx not found"}
        
        df = pd.read_excel('WealthPortfolioData.xlsx')
        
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


def get_security_exposure(security_name: str) -> dict:
    """Analyze which clients have exposure to a specific security.
    
    Args:
        security_name: Name or symbol of the security to analyze
    
    Returns:
        dict: A dictionary containing security exposure analysis with a 'status' key ('success' or 'error') 
        and exposure details or 'error_message' if an error occurred.
    """
    try:
        if not os.path.exists('WealthPortfolioData.xlsx'):
            return {"status": "error", "error_message": "WealthPortfolioData.xlsx not found"}
        
        df = pd.read_excel('WealthPortfolioData.xlsx')
        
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


# Create the ADK agent with market impact analysis tools
root_agent = Agent(
    name="market_impact_agent",
    model="gemini-2.0-flash",
    description="Agent to analyze market news impact on client portfolios by matching securities and calculating potential financial effects.",
    instruction="""I am a market impact analysis agent that helps wealth managers identify which clients are affected by market news. 

I can:
1. Load and analyze portfolio data from Excel files
2. Process market news with sentiment analysis
3. Match securities between portfolio and news using intelligent algorithms
4. Calculate potential financial impact on client holdings
5. Provide detailed client portfolio analysis
6. Analyze security exposure across clients

I use fuzzy string matching to connect portfolio securities with market news, convert sentiment to numeric impact scores, and calculate potential USD impact on client holdings. I help prioritize clients requiring immediate attention based on negative market sentiment affecting their investments.

Please ask me to analyze market impact, load portfolio data, examine specific clients, or investigate security exposures.""",
    tools=[
        load_portfolio_data,
        load_market_news,
        analyze_market_impact,
        get_client_portfolio,
        get_security_exposure
    ]
) 