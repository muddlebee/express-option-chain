I'll help you build an AI agent portfolio investor for Indian small and mid caps. Let me extract and organize the relevant data from the TradingView screener fields for your high-medium risk strategy.

## **Core Data Fields for Small & Mid Cap AI Investor**

### **1. Essential Fundamental Metrics**

**Growth Indicators (High Priority):**
```
- Revenue Growth (Quarterly/Annual)
- EPS Growth
- Net Profit Growth
- Operating Profit Growth
- Return on Equity (ROE)
- Return on Capital Employed (ROCE)
```

**Valuation Metrics:**
```
- P/E Ratio
- Price to Book
- PEG Ratio
- EV/EBITDA
- Market Cap
- Price to Sales
```

**Financial Health:**
```
- Debt to Equity
- Current Ratio
- Interest Coverage Ratio
- Free Cash Flow
- Operating Margin
```

### **2. Technical & Price Action Data**

**Momentum Indicators:**
```
- RSI (14-day)
- MACD
- 20/50/200 Day Moving Averages
- Relative Strength vs Nifty
- Volume Trend
- Average True Range (ATR) for volatility
- Price percentage from 52-week high/low
```

### **3. Market & Liquidity Factors**
```
- Average Daily Volume
- Delivery Percentage
- Bid-Ask Spread
- Institutional Holding %
- FII/DII Activity
```

### **4. Risk Assessment Parameters**

**For High-Risk Small Caps:**
```
- Beta (1.5+ for high risk)
- Standard Deviation (20/60 days)
- Maximum Drawdown
- Float (Low float = higher volatility)
- Promoter Pledge
```

**For Medium-Risk Mid Caps:**
```
- Beta (1.0-1.5)
- Consistent quarter-on-quarter growth
- Dividend Yield (optional)
- Sector diversification
```

## **Filtering Strategy for AI Agent**

### **Phase 1: Initial Screening (Hard Filters)**
```python
# Minimum criteria
market_cap_range = {
    'small_cap': '₹500Cr - ₹5000Cr',
    'mid_cap': '₹5000Cr - ₹20000Cr'
}

minimum_liquidity = '₹5Cr+ average daily volume'
max_debt_to_equity = 1.5  # Adjustable
min_current_ratio = 1.2
positive_operating_cashflow = True
```

### **Phase 2: Scoring System**

**Growth Score (40% weight):**
1. Revenue growth (last 3 years) - 15%
2. EPS growth consistency - 10%
3. ROE (min 15%) - 10%
4. Profit margin expansion - 5%

**Value Score (30% weight):**
1. PEG ratio < 1.5 - 10%
2. P/E below sector average - 10%
3. Price/Book < 3 - 5%
4. Free cash flow yield - 5%

**Momentum Score (20% weight):**
1. Price above 50 DMA - 5%
2. RSI (40-70 range) - 5%
3. Volume increase - 5%
4. Relative strength - 5%

**Risk Score (10% weight - lower is better):**
1. Beta - 3%
2. Debt levels - 3%
3. Volatility (ATR) - 2%
4. Promoter pledge - 2%

### **Phase 3: Sector-Specific Adjustments**

```python
# High growth sectors for small/mid caps
priority_sectors = [
    'Technology',
    'Consumer Discretionary',
    'Healthcare',
    'Specialty Chemicals',
    'FinTech',
    'EV/Green Energy'
]

# Avoid or underweight
high_risk_sectors = [
    'Commodities (Cyclical)',
    'Real Estate (High debt)',
    'Construction (Execution risk)'
]
```

### **Phase 4: Portfolio Construction Rules**

**For High-Risk Allocation:**
```
- Max 5% per stock
- 15-20 stocks total
- Sector cap: 25%
- Focus: High growth, reasonable valuation
- Accept higher volatility (Beta 1.5+)
```

**For Medium-Risk Allocation:**
```
- Max 8% per stock
- 10-15 stocks total
- Sector cap: 30%
- Focus: Consistent performers, improving fundamentals
- Beta range: 1.0-1.5
```

### **5. Data Collection Pipeline Structure**

```python
class AIInvestorDataPipeline:
    def __init__(self):
        self.fundamental_fields = [
            'market_cap', 'revenue_growth_q', 'eps_growth',
            'roe', 'debt_to_equity', 'current_ratio',
            'pe_ratio', 'pb_ratio', 'operating_margin'
        ]
        
        self.technical_fields = [
            'RSI', 'MACD.macd', 'MACD.signal',
            'EMA20', 'EMA50', 'volume',
            'High.52w', 'Low.52w', 'average_volume_10d'
        ]
        
        self.risk_fields = [
            'beta_1y', 'volatility_60d', 'pct_from_52w_high',
            'institutional_holding', 'promoter_pledge'
        ]
```

### **6. API Integration Strategy**

**For TradingView Screener:**
```python
import requests
import pandas as pd

def fetch_tradingview_data():
    # Example structure for TradingView API
    payload = {
        "filter": [
            {"left": "market_cap", "operation": "in_range", "right": [500, 20000]},
            {"left": "average_volume", "operation": "greater", "right": 500000},
            {"left": "debt_to_equity", "operation": "less", "right": 1.5}
        ],
        "options": {"lang": "en"},
        "symbols": {"query": {"types": []}, "tickers": []},
        "columns": self.fundamental_fields + self.technical_fields + self.risk_fields,
        "range": [0, 200]  # Get top 200 filtered stocks
    }
```

### **7. Risk Management Framework**

**Dynamic Position Sizing:**
```python
def calculate_position_size(stock_score, volatility):
    base_size = 0.05  # 5% max
    
    if stock_score > 80:  # High conviction
        size = base_size * 1.2
    elif stock_score > 60:
        size = base_size
    else:
        size = base_size * 0.7
    
    # Adjust for volatility
    if volatility > 40:  # ATR%
        size = size * 0.7
    
    return min(size, 0.08)  # Never exceed 8%
```

### **8. Rebalancing Rules**

**Monthly:**
- Review fundamentals
- Check technical breakdowns
- Monitor sector weightings

**Quarterly:**
- Full portfolio review
- Replace bottom 20% performers
- Adjust for earnings surprises

**Triggers for Immediate Action:**
- Debt/Equity exceeds 2.0
- 20%+ price drop on high volume
- Significant promoter selling
- Sector headwinds identified

### **9. Implementation Steps**

1. **Data Collection Setup**
   - Configure TradingView API connection
   - Set up database for historical data
   - Create data validation checks

2. **Scoring Engine**
   - Implement weighted scoring algorithm
   - Backtest with historical data
   - Calibrate weights for Indian market

3. **Portfolio Management**
   - Build position sizing model
   - Implement stop-loss logic
   - Create rebalancing scheduler

4. **Monitoring Dashboard**
   - Real-time portfolio tracking
   - Risk metrics visualization
   - Performance attribution

### **10. Additional Data Sources to Consider**

1. **Sectoral Data**: Nifty/Sensex sector performance
2. **Macro Indicators**: GDP growth, inflation, interest rates
3. **Sentiment Analysis**: News, social media, analyst upgrades
4. **Insider Activity**: Promoter/big investor transactions
5. **Corporate Actions**: Splits, bonuses, dividends

Would you like me to elaborate on any specific aspect, such as the scoring algorithm implementation, portfolio construction logic, or risk management framework?