# Architecture Overview:

┌─────────────────────────────────────────────────────────┐
│  Kite WebSocket (Real-time Ticks)                       │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│  REDIS (Hot Storage)                                     │
│  - Latest ticks (last 5 min)                            │
│  - Current option chain                                 │
│  - Real-time queries                                    │
│  TTL: 5-10 minutes                                      │
└────────────────┬────────────────────────────────────────┘
                 │
                 │ Background Writer Process
                 │ (Every 1-5 minutes)
                 ▼
┌─────────────────────────────────────────────────────────┐
│  PARQUET FILES + DUCKDB (Cold Storage)                  │
│  - Historical ticks (partitioned by date/symbol)        │
│  - Computed candles (1m, 5m, 15m, etc.)                │
│  - SMC indicators                                       │
│  - Analytical queries                                   │
└─────────────────────────────────────────────────────────┘