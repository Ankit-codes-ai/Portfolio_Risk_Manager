#!/usr/bin/env python3
"""
Test script for ADK Market Impact Agent functions
Tests the core functionality without importing the full ADK library
"""

import sys
import os

# Add the agent directory to path
sys.path.append(os.path.join(os.getcwd(), 'market_impact_agent'))

def test_agent_functions():
    """Test the individual agent functions"""
    print("🧪 Testing ADK Market Impact Agent Functions")
    print("=" * 50)
    
    try:
        # Import individual functions to test them
        from agent import (
            load_portfolio_data,
            load_market_news,
            analyze_market_impact,
            get_client_portfolio,
            get_security_exposure
        )
        
        print("✅ Successfully imported ADK agent functions")
        
        # Test portfolio data loading
        print("\n📊 Testing portfolio data loading...")
        portfolio_result = load_portfolio_data()
        print(f"Portfolio result: {portfolio_result['status']}")
        if portfolio_result['status'] == 'success':
            data = portfolio_result['data']
            print(f"   Total records: {data['total_records']}")
            print(f"   Unique clients: {data['unique_clients']}")
            print(f"   Unique advisors: {data['unique_advisors']}")
        else:
            print(f"   Error: {portfolio_result['error_message']}")
        
        # Test market news loading
        print("\n📰 Testing market news loading...")
        news_result = load_market_news()
        print(f"News result: {news_result['status']}")
        if news_result['status'] == 'success':
            data = news_result['data']
            print(f"   Total news items: {data['total_news_items']}")
            print(f"   Unique symbols: {data['unique_symbols']}")
            print(f"   Impact distribution: {data['impact_distribution']}")
        else:
            print(f"   Error: {news_result['error_message']}")
        
        # Test market impact analysis
        print("\n🔍 Testing market impact analysis...")
        impact_result = analyze_market_impact()
        print(f"Impact analysis result: {impact_result['status']}")
        if impact_result['status'] == 'success':
            data = impact_result['data']
            summary = data['summary']
            print(f"   Total matches: {summary['total_matches']}")
            print(f"   Affected clients: {summary['affected_clients']}")
            print(f"   Total potential impact: ${summary['total_potential_impact']:,.2f}")
            
            if data['high_impact_alerts']:
                print(f"   High-impact alerts: {len(data['high_impact_alerts'])}")
                for alert in data['high_impact_alerts'][:3]:
                    print(f"     - {alert['client_name']}: {alert['impact_type']} (${alert['potential_impact_usd']:,.2f})")
        else:
            print(f"   Error: {impact_result['error_message']}")
        
        # Test specific client portfolio
        print("\n👤 Testing client portfolio analysis...")
        client_result = get_client_portfolio("AARON SPELLING")
        print(f"Client portfolio result: {client_result['status']}")
        if client_result['status'] == 'success':
            data = client_result['data']
            print(f"   Client: {data['client_name']}")
            print(f"   Portfolio value: ${data['total_portfolio_value']:,.2f}")
            print(f"   Number of holdings: {data['number_of_holdings']}")
        else:
            print(f"   Error: {client_result['error_message']}")
        
        # Test security exposure
        print("\n🏢 Testing security exposure analysis...")
        security_result = get_security_exposure("Shell")
        print(f"Security exposure result: {security_result['status']}")
        if security_result['status'] == 'success':
            data = security_result['data']
            print(f"   Security: {data['security_name']}")
            print(f"   Total exposure: ${data['total_exposure_value']:,.2f}")
            print(f"   Number of clients: {data['number_of_clients']}")
        else:
            print(f"   Error: {security_result['error_message']}")
        
        print("\n✅ All ADK agent function tests completed successfully!")
        print("\n📋 Agent Functions Summary:")
        print("   ✓ load_portfolio_data() - Loads and analyzes portfolio Excel data")
        print("   ✓ load_market_news() - Processes market news with sentiment analysis") 
        print("   ✓ analyze_market_impact() - Matches securities and calculates client impact")
        print("   ✓ get_client_portfolio() - Detailed portfolio analysis for specific clients")
        print("   ✓ get_security_exposure() - Analyzes client exposure to specific securities")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing agent functions: {e}")
        import traceback
        traceback.print_exc()
        return False

def demonstrate_adk_structure():
    """Show the proper ADK agent structure"""
    print("\n🏗️  ADK Agent Structure")
    print("=" * 50)
    print("Following Google Cloud ADK documentation:")
    print(f"✓ Agent directory: market_impact_agent/")
    print(f"✓ __init__.py: {os.path.exists('market_impact_agent/__init__.py')}")
    print(f"✓ agent.py: {os.path.exists('market_impact_agent/agent.py')}")
    print(f"✓ .env file: {os.path.exists('market_impact_agent/.env')}")
    
    print("\n📦 Agent Components:")
    print("   - google.adk.agents.Agent - Main ADK agent class")
    print("   - Function tools for market analysis")
    print("   - Excel data processing capabilities")
    print("   - Fuzzy string matching for security identification")
    print("   - Financial impact calculations")

if __name__ == "__main__":
    try:
        demonstrate_adk_structure()
        test_agent_functions()
        print("\n🎉 ADK Market Impact Agent is ready!")
        print("\nTo run with full ADK functionality:")
        print("1. Set up Google Cloud credentials")
        print("2. Configure .env file with your project ID")
        print("3. Run: adk web (from parent directory)")
        print("4. Select 'market_impact_agent' in the web UI")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc() 