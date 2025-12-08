"""
Minimal AI Fund Manager MVP
Fetches stocks, scores them, and outputs portfolio allocation.
"""

from tradingview_screener import Query, col
import pandas as pd

# Configuration
CONFIG = {
    'market_cap_min': 500,      # ₹500Cr
    'market_cap_max': 20000,    # ₹20000Cr
    'min_volume': 5,            # ₹5Cr
    'max_debt_equity': 1.5,
    'num_stocks': 15,
    'total_capital': 1000000,    # ₹10Lakh
    'market': 'india',          # Market: 'india' for NSE/BSE, 'america' for US, or None for default
    'exchange': None,            # Optional: Filter by specific exchange ('NSE', 'BSE') after fetching
    'country': None              # Optional: Filter by country after fetching
}

def fetch_stocks():
    """Fetch stocks from TradingView with basic filters."""
    # Build where conditions
    where_conditions = [
        col('market_cap_basic').between(
            CONFIG['market_cap_min'] * 1e7,
            CONFIG['market_cap_max'] * 1e7
        ),
        col('volume') >= CONFIG['min_volume'] * 1e7,
        col('debt_to_equity') <= CONFIG['max_debt_equity']
    ]
    
    # Build query
    query = Query()
    
    # Set market (e.g., 'india' for NSE/BSE stocks)
    if CONFIG.get('market'):
        query = query.set_markets(CONFIG['market'])
    
    # Add exchange filter if specified (before fetching)
    if CONFIG.get('exchange'):
        where_conditions.append(col('exchange') == CONFIG['exchange'])
    
    # Add country filter if specified (before fetching)
    if CONFIG.get('country'):
        where_conditions.append(col('country') == CONFIG['country'])
    
    query = (query
            .select(
                'name', 'close', 'market_cap_basic', 'exchange', 'country',
                'total_revenue_yoy_growth_ttm',  # Revenue growth (TTM YoY)
                'earnings_per_share_diluted_yoy_growth_ttm',  # EPS growth (TTM YoY)
                'return_on_equity',  # ROE
                'price_earnings_ttm',  # PE ratio
                'debt_to_equity', 'current_ratio',
                'RSI', 'volume', 'beta_1_year'  # Beta (1 year)
            )
            .where(*where_conditions)
            .limit(200)
            .get_scanner_data())
    
    # get_scanner_data() returns a tuple: (total_count, dataframe)
    total_count, df = query
    
    return df

def calculate_score(df):
    """Simple composite score from key metrics."""
    score = pd.Series(0.0, index=df.index)
    
    # Growth (40%)
    if 'total_revenue_yoy_growth_ttm' in df.columns:
        revenue_growth = df['total_revenue_yoy_growth_ttm'].fillna(0)
        score += (revenue_growth.clip(0, 50) / 50) * 40
    
    # Value (30%)
    if 'price_earnings_ttm' in df.columns:
        # Lower PE = better (inverted)
        pe_ratio = df['price_earnings_ttm'].fillna(50)
        pe_score = (1 / (pe_ratio.clip(5, 50) / 5)) * 30
        score += pe_score
    
    # Momentum (20%)
    if 'RSI' in df.columns:
        # RSI 40-70 range is ideal
        rsi = df['RSI'].fillna(50)
        rsi_score = rsi.apply(
            lambda x: 20 if 40 <= x <= 70 else max(0, 20 - abs(x - 55) / 5)
        )
        score += rsi_score
    
    # Risk (10%) - lower beta = better
    if 'beta_1_year' in df.columns:
        beta = df['beta_1_year'].fillna(1.0)
        beta_score = (1 / beta.clip(0.5, 2.0)) * 10
        score += beta_score
    
    return score.clip(0, 100)

def build_portfolio(df, top_n=15):
    """Select top N stocks and allocate capital."""
    top_stocks = df.nlargest(top_n, 'score')
    
    # Equal weight allocation
    top_stocks['allocation_pct'] = 100 / len(top_stocks)
    top_stocks['allocation_value'] = (
        top_stocks['allocation_pct'] / 100 * CONFIG['total_capital']
    )
    
    return top_stocks

def main():
    print("Fetching stocks...")
    stocks = fetch_stocks()
    print(f"Found {len(stocks)} stocks")
    
    if len(stocks) == 0:
        print("No stocks found. Exiting.")
        return None
    
    print("Calculating scores...")
    stocks['score'] = calculate_score(stocks)
    
    print("Building portfolio...")
    portfolio = build_portfolio(stocks, CONFIG['num_stocks'])
    
    print("\n=== PORTFOLIO ===")
    
    # Find the identifier column (name, s_name, description, etc.)
    identifier_col = None
    for col_name in ['name', 's_name', 'description', 'ticker', 'symbol']:
        if col_name in portfolio.columns:
            identifier_col = col_name
            break
    
    # Build display columns
    display_cols = []
    if identifier_col:
        display_cols.append(identifier_col)
    else:
        # If no identifier found, use index
        portfolio = portfolio.reset_index()
        display_cols.append('index')
    
    # Add score and allocation columns
    display_cols.extend(['score', 'allocation_pct', 'allocation_value'])
    
    # Filter to only existing columns
    display_cols = [col for col in display_cols if col in portfolio.columns]
    
    print(portfolio[display_cols])
    
    return portfolio

if __name__ == "__main__":
    main()