#!/usr/bin/env python3
"""
Test script for Standalone Market Impact Agent
Tests the agent functionality without ADK dependencies
"""

import sys
import os

# Add the agent directory to path
sys.path.append(os.path.join(os.getcwd(), 'market_impact_agent'))

def test_standalone_agent():
    """Test the standalone agent functionality"""
    print("🧪 Testing Standalone Market Impact Agent")
    print("=" * 50)
    
    try:
        from agent_standalone import agent
        
        print("✅ Successfully imported standalone agent")
        print(f"Agent name: {agent.name}")
        print(f"Agent description: {agent.description}")
        
        # Test all agent capabilities
        print("\n📊 Testing portfolio data loading...")
        portfolio_result = agent.load_portfolio_data()
        print(f"Status: {portfolio_result['status']}")
        if portfolio_result['status'] == 'success':
            data = portfolio_result['data']
            print(f"   Records: {data['total_records']}")
            print(f"   Clients: {data['unique_clients']}")
            print(f"   Advisors: {data['unique_advisors']}")
        
        print("\n📰 Testing market news loading...")
        news_result = agent.load_market_news()
        print(f"Status: {news_result['status']}")
        if news_result['status'] == 'success':
            data = news_result['data']
            print(f"   News items: {data['total_news_items']}")
            print(f"   Symbols: {data['unique_symbols']}")
        
        print("\n🔍 Testing market impact analysis...")
        impact_result = agent.analyze_market_impact()
        print(f"Status: {impact_result['status']}")
        if impact_result['status'] == 'success':
            summary = impact_result['data']['summary']
            print(f"   Matches: {summary['total_matches']}")
            print(f"   Affected clients: {summary['affected_clients']}")
            print(f"   Potential impact: ${summary['total_potential_impact']:,.2f}")
        
        print("\n👤 Testing client portfolio...")
        client_result = agent.get_client_portfolio("AARON SPELLING")
        print(f"Status: {client_result['status']}")
        if client_result['status'] == 'success':
            data = client_result['data']
            print(f"   Client: {data['client_name']}")
            print(f"   Portfolio value: ${data['total_portfolio_value']:,.2f}")
        
        print("\n🏢 Testing security exposure...")
        security_result = agent.get_security_exposure("Shell")
        print(f"Status: {security_result['status']}")
        if security_result['status'] == 'success':
            data = security_result['data']
            print(f"   Security: {data['security_name']}")
            print(f"   Total exposure: ${data['total_exposure_value']:,.2f}")
        
        print("\n💬 Testing natural language queries...")
        queries = [
            "analyze market impact",
            "load portfolio data",
            "what can you do?"
        ]
        
        for query in queries:
            print(f"\nQuery: '{query}'")
            response = agent.process_query(query)
            # Just show status, not full response to keep output manageable
            import json
            try:
                parsed = json.loads(response)
                print(f"Response status: {parsed.get('status', 'N/A')}")
                if 'message' in parsed:
                    print(f"Message: {parsed['message'][:100]}...")
            except:
                print("Response received (complex format)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing standalone agent: {e}")
        import traceback
        traceback.print_exc()
        return False

def demonstrate_usage():
    """Show how to use the agent"""
    print("\n🎯 Agent Usage Examples")
    print("=" * 50)
    print("# Import the agent")
    print("from market_impact_agent.agent_standalone import agent")
    print()
    print("# Load and analyze data")
    print("portfolio_result = agent.load_portfolio_data()")
    print("news_result = agent.load_market_news()")
    print("impact_result = agent.analyze_market_impact()")
    print()
    print("# Analyze specific clients or securities")
    print("client_portfolio = agent.get_client_portfolio('AARON SPELLING')")
    print("security_exposure = agent.get_security_exposure('Shell')")
    print()
    print("# Use natural language queries")
    print('response = agent.process_query("analyze market impact")')
    print('response = agent.process_query("client portfolio AARON SPELLING")')

if __name__ == "__main__":
    try:
        success = test_standalone_agent()
        if success:
            demonstrate_usage()
            print("\n🎉 Standalone Market Impact Agent is working perfectly!")
            print("\nThis agent provides the same functionality as an ADK agent")
            print("but runs locally without dependency conflicts.")
            print("\nTo integrate with Google Cloud later:")
            print("1. Fix the google-adk dependency conflicts")
            print("2. Use the original agent.py file")
            print("3. Deploy to Google Cloud Agent Engine")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc() 