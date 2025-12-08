<!-- ff3fe25f-9457-4c49-b90d-e10b1ea6a35e 12d7f13c-58f2-49a3-a30d-f6be4c325f7a -->
# AI Fund Manager - Lean MVP Implementation

## Project Structure

```
src/
├── expressoptionchain/     # existing
└── aifundmanager/          # new
    ├── __init__.py
    ├── config.py           # All thresholds and weights
    ├── screener.py         # TradingView data fetching
    ├── scorer.py           # Scoring algorithm
    ├── models.py           # Data classes for Stock, Portfolio
    └── cli.py              # Command-line entry point
output/                     # Generated rankings (gitignored)
```

---

## Phase 1: POC - Validate Data Source

**Goal**: Confirm TradingView Screener returns usable data for NSE + BSE

### 1.1 Install dependency

Add `tradingview-screener>=3.0.0` to [requirements.txt](requirements.txt)

### 1.2 Create basic screener

Create `src/aifundmanager/screener.py`:

- Use `Query` from tradingview_screener
- Fetch Indian stocks from both exchanges
- Request key columns: market_cap, P/E, ROE, volume, price
- Validate which fields are actually populated

### 1.3 POC validation script

Create `src/aifundmanager/poc_validate.py`:

- Fetch 50-100 stocks
- Print data completeness report (which fields have data, which are null)
- Output sample to console

**Success criteria**: At least 100 stocks returned with market_cap, P/E, and volume populated

---

## Phase 2: MVP Screener

**Goal**: Daily ranked list of top 20 small/mid cap stocks

### 2.1 Configuration module

Create `src/aifundmanager/config.py`:

```python
# Hard filter thresholds
MARKET_CAP_MIN_CR = 500
MARKET_CAP_MAX_CR = 20000
MIN_AVG_VOLUME = 500000
MAX_DEBT_EQUITY = 1.5

# Simplified scoring weights (4 factors)
WEIGHTS = {
    'revenue_growth': 0.25,
    'roe': 0.25,
    'pe_score': 0.25,      # inverse normalized
    'pb_score': 0.25,      # inverse normalized
}

TOP_N = 20
OUTPUT_DIR = 'output'
```

### 2.2 Data models

Create `src/aifundmanager/models.py`:

- `Stock` dataclass with all fields from TradingView
- `ScoredStock` extending Stock with composite score

### 2.3 Screener module

Expand `src/aifundmanager/screener.py`:

- `fetch_stocks()` - query TradingView for NSE + BSE
- `apply_filters(df)` - market cap, volume, debt filters
- Return pandas DataFrame

### 2.4 Scorer module

Create `src/aifundmanager/scorer.py`:

- `normalize_column(series)` - min-max normalization
- `calculate_scores(df)` - apply weights, handle missing data
- `rank_stocks(df, top_n)` - return top N by score

### 2.5 CLI entry point

Create `src/aifundmanager/cli.py`:

- `screen` command: fetch -> filter -> score -> output CSV
- `validate` command: run POC validation
- Use argparse for simplicity

### 2.6 Output

- Save to `output/rankings_YYYY-MM-DD.csv`
- Columns: rank, symbol, name, exchange, score, market_cap, pe, roe, price

---

## Files to Create

| File | Purpose | Est. Lines |

|------|---------|------------|

| `src/aifundmanager/__init__.py` | Package init | 5 |

| `src/aifundmanager/config.py` | Constants and thresholds | 30 |

| `src/aifundmanager/models.py` | Stock dataclasses | 40 |

| `src/aifundmanager/screener.py` | TradingView integration | 80 |

| `src/aifundmanager/scorer.py` | Scoring logic | 60 |

| `src/aifundmanager/cli.py` | Entry point | 50 |

---

## Execution Order

1. Update requirements.txt with tradingview-screener
2. Create package structure and config
3. Implement screener with TradingView integration
4. Run POC validation to confirm data availability
5. Implement scorer based on actual available fields
6. Add CLI and output generation
7. Test end-to-end with real data

### To-dos

- [ ] Add tradingview-screener to requirements.txt and create package structure
- [ ] Create config.py with thresholds and scoring weights
- [ ] Create models.py with Stock and ScoredStock dataclasses
- [ ] Implement screener.py with TradingView Query for NSE/BSE
- [ ] Run POC validation to confirm available fields for Indian stocks
- [ ] Implement scorer.py with normalization and weighted scoring
- [ ] Create cli.py with screen and validate commands
- [ ] End-to-end test: generate ranked CSV output