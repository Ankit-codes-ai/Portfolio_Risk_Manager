# 🏦 ADK Market Impact Analyzer

A proper **Agent Development Kit (ADK)** agent built following the [Google Cloud ADK documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-development-kit/quickstart) that analyzes market news sentiment and identifies which clients in your portfolio are affected by market movements.

## 📋 Overview

The ADK Market Impact Analyzer helps wealth managers and financial advisors:

- **📊 Analyze Market News**: Process market news with sentiment analysis using ADK tools
- **👥 Identify Affected Clients**: Match news to client portfolios using intelligent algorithms
- **📈 Quantify Impact**: Calculate potential financial impact on client holdings
- **🎯 Prioritize Actions**: Agent-powered dashboard to focus on high-impact situations
- **🤖 Conversational Interface**: Natural language queries powered by Gemini 2.0 Flash

## 🏗️ Architecture

Following the official Google Cloud ADK structure:

```
ADK Market Impact Analyzer/
├── market_impact_agent/           # ADK Agent Directory
│   ├── __init__.py               # Module initialization
│   ├── agent.py                  # Main ADK Agent with google.adk.agents.Agent
│   ├── agent_standalone.py       # Standalone version (dependency workaround)
│   └── .env                      # Google Cloud configuration
├── requirements.txt              # Dependencies including google-adk
├── test_adk_agent.py            # ADK agent tests
├── test_standalone_agent.py     # Standalone agent tests
└── Excel Files:
    ├── WealthPortfolioData.xlsx  # Client portfolio data
    └── MaketNews.xlsx           # Market news with sentiment
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Cloud Project (for full ADK functionality)
- Excel files with portfolio and market news data

### Installation

1. **Install Google ADK and dependencies**:
   ```bash
   pip install google-adk
   pip install -r requirements.txt
   ```

2. **Set up Google Cloud credentials** (for full ADK):
   ```bash
   gcloud auth application-default login
   ```

3. **Configure environment**:
   - Edit `market_impact_agent/.env` with your project details:
   ```
   GOOGLE_CLOUD_PROJECT="your-project-id"
   GOOGLE_CLOUD_LOCATION="us-central1"
   GOOGLE_GENAI_USE_VERTEXAI="True"
   ```

### Running the ADK Agent

#### Method 1: Full ADK Web Interface (Recommended)
```bash
# From the parent directory
adk web
```
Then select `market_impact_agent` in the web UI.

#### Method 2: ADK Command Line
```bash
adk run market_impact_agent
```

#### Method 3: Standalone (Dependency Issues Workaround)
```bash
python test_standalone_agent.py
```

## 📊 Features

### ADK Agent Tools

The agent provides 5 powerful tools following ADK patterns:

1. **`load_portfolio_data()`**
   - Loads and analyzes portfolio Excel data
   - Returns summary statistics and data validation

2. **`load_market_news()`**
   - Processes market news with sentiment analysis
   - Maps sentiment to numeric impact scores

3. **`analyze_market_impact(threshold=80)`**
   - Intelligent security matching (symbol + fuzzy matching)
   - Calculates potential financial impact on clients
   - Identifies high-risk alerts

4. **`get_client_portfolio(client_name)`**
   - Detailed portfolio analysis for specific clients
   - Holdings breakdown and risk assessment

5. **`get_security_exposure(security_name)`**
   - Analyzes client exposure to specific securities
   - Cross-client impact analysis

### Conversational Interface

Ask the agent natural language questions:
- "What is the market impact on my clients?"
- "Show me AARON SPELLING's portfolio"
- "Which clients are exposed to Shell stock?"
- "Analyze the impact of recent negative news"

## 🧪 Testing

### Test the ADK Agent
```bash
python test_adk_agent.py
```

### Test Standalone Version
```bash
python test_standalone_agent.py
```

Expected output:
- ✅ 957 portfolio records loaded
- ✅ 62 market news items processed
- ✅ 77 security matches found
- ✅ 4 clients affected with $-80M potential impact

## 📁 Data Requirements

### Portfolio Data Excel (`WealthPortfolioData.xlsx`)

Required columns:
- `Advisor`: Advisor name
- `Investor Name`: Client name
- `Investor Type Desc`: Client type (Trust, Individual, etc.)
- `Security Description`: Security name/description
- `Instrument Type`: EQ (Equity), FI (Fixed Income), FUND
- `Units`: Number of units held
- `Account Investment Book Value`: Total investment value

### Market News Excel (`MaketNews.xlsx`)

Required columns:
- `SYMBOL`: Security symbol/ticker
- `Description`: Security description
- `Market News - Date`: Date of news
- `Impacts`: Sentiment (Very Positive, Positive, Negative, Very Negative, etc.)

## 🔧 Agent Configuration

### Impact Scoring System

The ADK agent maps sentiment to numeric scores:
- `Very Positive`: +2
- `Positive`: +1
- `Low Impact`: 0
- `No Impacts`: 0
- `Negative`: -1
- `Very Negative`: -2
- `Investment Review Required`: -3

### Matching Algorithm

1. **Symbol Matching**: Direct symbol/ticker matching (100% confidence)
2. **Fuzzy Matching**: String similarity matching (80%+ confidence threshold)
3. **Impact Calculation**: `Potential Impact = Holdings Value × (Impact Score × 10%)`

## 📈 Usage Examples

### Programmatic Usage

```python
# Import the ADK agent
from market_impact_agent.agent import root_agent

# For standalone usage (if ADK dependencies have issues)
from market_impact_agent.agent_standalone import agent

# Load and analyze data
portfolio_result = agent.load_portfolio_data()
news_result = agent.load_market_news()
impact_result = agent.analyze_market_impact()

# Analyze specific clients
client_data = agent.get_client_portfolio("AARON SPELLING")
security_exposure = agent.get_security_exposure("Shell")

# Natural language queries
response = agent.process_query("analyze market impact")
```

### Example Queries for ADK Web Interface

- "Load the portfolio data and tell me how many clients we have"
- "What's the impact of recent market news on our clients?"
- "Show me the portfolio details for AARON SPELLING TRUST"
- "Which clients have exposure to Shell stock?"
- "Identify clients with negative market impact requiring attention"

## 🐛 Troubleshooting

### Common Issues

1. **ADK Import Errors (Pydantic conflicts)**
   - Use the standalone version: `python test_standalone_agent.py`
   - Or downgrade dependencies: `pip install pydantic==1.10.12`

2. **"No matches found"**
   - Check Excel file formats and column names
   - Verify security descriptions match between files
   - Lower matching threshold: `analyze_market_impact(threshold=70)`

3. **Missing Excel files**
   - Ensure `WealthPortfolioData.xlsx` and `MaketNews.xlsx` are in the project root
   - Check file permissions and formats

### ADK Web Interface Issues

If `adk web` doesn't work:
1. Check Google Cloud credentials: `gcloud auth list`
2. Verify project configuration in `.env` file
3. Try running from the correct parent directory
4. Use standalone version as fallback

## 🚀 Deployment to Google Cloud

### Phase 1: Local ADK Agent (Current)
- ✅ Built following ADK documentation structure
- ✅ Uses `google.adk.agents.Agent` class
- ✅ Implements proper tool functions
- ✅ Natural language interface with Gemini

### Phase 2: GCP Deployment (Next Steps)
```bash
# Deploy to Agent Engine
adk deploy market_impact_agent --project your-project-id
```

Future enhancements:
- Deploy to Google Cloud Agent Engine
- Cloud SQL for portfolio data storage
- Real-time market data feeds integration
- Cloud Functions for automated analysis
- BigQuery for historical trend analysis

## 📄 License

This ADK Market Impact Analyzer is built for wealth management and financial advisory use cases.

---

**🎉 Your ADK Market Impact Analyzer is ready!** This agent follows Google Cloud ADK best practices and helps you stay ahead of market movements that affect your clients' investments. 