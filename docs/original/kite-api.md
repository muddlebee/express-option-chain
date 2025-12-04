Great question! Let me identify exactly which Kite Connect APIs are being used in this project.

[3 tools called]

Perfect! Now I can provide a comprehensive answer about which specific Kite APIs are being used. Let me create a clear summary:

## 🔌 **Kite Connect APIs Used in This Project**

Based on the code analysis, here are the **exact Kite Connect APIs** being used:

---

## **1. KiteConnect REST API** (HTTP-based)

### **A. `instruments()` API**
- **File**: `instrument_manager.py` (line 33)
- **Code**:

```33:33:src/expressoptionchain/instrument_manager.py
        self.instruments = self.connector.kite_client.instruments()
```

- **Purpose**: Fetches the complete list of ALL tradable instruments across all exchanges
- **Returns**: List of dictionaries containing instrument details (token, name, exchange, strike, expiry, lot size, etc.)
- **Frequency**: Once per day (cached in Redis)
- **Documentation**: [Kite Connect - Instruments](https://kite.trade/docs/connect/v3/market-quotes/#instruments)

---

### **B. `ltp()` API** (Last Traded Price)
- **File**: `kite_connector.py` (line 38) & `instrument_manager.py` (line 48)
- **Code**:

```33:38:src/expressoptionchain/kite_connector.py
    def get_ltp(self, trading_symbols: list[str]) -> dict[str, dict[str, float]]:
        '''
        :param trading_symbols: list of trading symbols of format exchange:trading_symbol e.g. NSE:ACC
        :return: map of trading symbol to the ltp quote e.g. {'NSE:ACC': {'instrument_token': 5633, 'last_price': 1880.4}}
        '''
        return self.kite_client.ltp(trading_symbols)
```

- **Purpose**: Fetches Last Traded Price for underlying stocks (used for filtering options)
- **Returns**: Dictionary mapping symbols to their LTP
- **Frequency**: Once during initialization
- **Documentation**: [Kite Connect - Quote/LTP](https://kite.trade/docs/connect/v3/market-quotes/#quote-ltp)

---

### **C. `profile()` API**
- **File**: `kite_connector.py` (line 26)
- **Code**:

```24:26:src/expressoptionchain/kite_connector.py
    @staticmethod
    def check_connection():
        KiteConnectionManager.__kite_client.profile()
```

- **Purpose**: Validates API credentials and checks connection health
- **Returns**: User profile information
- **Frequency**: Once during initialization
- **Documentation**: [Kite Connect - User Profile](https://kite.trade/docs/connect/v3/user/#profile)

---

## **2. KiteTicker WebSocket API** (Real-time Streaming)

### **WebSocket Streaming**
- **File**: `option_stream.py` (lines 162-166, 200)
- **Code**:

```162:166:src/expressoptionchain/option_stream.py
            kws = KiteTicker(self.secrets['api_key'], self.secrets['access_token'])
            kws.on_connect = ticker.on_connect
            kws.on_ticks = ticker.on_ticks
            kws.on_close = ticker.on_close
            p = Process(target=kws.connect)
```

- **Purpose**: Establishes WebSocket connection for real-time tick data
- **Subscription Mode**: **FULL MODE** (line 54)

```46:55:src/expressoptionchain/option_stream.py
    def subscribe(self, ws):
        """
        Subscribes the token in full mode.
        """
        log.debug(f'subscribing to tokens: {self.tokens}, size: {len(self.tokens)}')
        log.info(f'subscribing to tokens, size: {len(self.tokens)}')
        ws.subscribe(self.tokens)
        log.debug('setting mode')
        ws.set_mode(ws.MODE_FULL, self.tokens)
        log.info('finished subscribing to tokens')
```

- **Data Received**: Complete tick data including:
  - `last_price` (premium)
  - `oi` (Open Interest)
  - `oi_day_high`, `oi_day_low`
  - `volume_traded`
  - `depth` (5-level bid/ask order book)
  - `ohlc` (Open, High, Low, Close)
  - `total_buy_quantity`, `total_sell_quantity`
  - `last_trade_time`, `exchange_timestamp`
  - `change` (percentage change)

- **Limits**: 
  - Max 3 WebSocket connections per access token
  - Max 3000 tokens per connection
  - **Total: 9,000 tokens max**

- **Documentation**: [Kite Connect - WebSocket](https://kite.trade/docs/connect/v3/websocket/)

---

## **3. NOT USED: Historical Data API** ❌

**Important**: This project does **NOT** use Kite's Historical Data API. Here's why:

- **No `historical_data()` calls** found in the codebase
- **Real-time only**: The system streams live ticks via WebSocket
- **No candle data**: No OHLC historical data is fetched
- **Design choice**: Focuses on real-time option chain, not historical analysis

If you need historical data, you would need to add:
```python
# NOT currently implemented
kite.historical_data(
    instrument_token, 
    from_date, 
    to_date, 
    interval='minute'
)
```

---

## **📊 API Usage Summary Table**

| API | Type | Purpose | Frequency | File Location |
|-----|------|---------|-----------|---------------|
| `instruments()` | REST | Fetch all instruments | Daily | `instrument_manager.py:33` |
| `ltp()` | REST | Get last traded prices | Once at startup | `kite_connector.py:38` |
| `profile()` | REST | Validate credentials | Once at startup | `kite_connector.py:26` |
| `KiteTicker` | WebSocket | Real-time tick streaming | Continuous | `option_stream.py:162` |
| `historical_data()` | REST | ❌ **NOT USED** | N/A | N/A |

---

## **🔄 Complete API Flow**

```
┌─────────────────────────────────────────────────────────┐
│  INITIALIZATION (Once per day)                          │
├─────────────────────────────────────────────────────────┤
│  1. profile() → Validate credentials                    │
│  2. instruments() → Fetch all instruments (217 stocks)  │
│  3. ltp() → Get underlying stock prices                 │
│  4. Store in Redis                                      │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│  REAL-TIME STREAMING (Continuous)                       │
├─────────────────────────────────────────────────────────┤
│  1. KiteTicker.connect() → Establish WebSocket          │
│  2. ws.subscribe(tokens) → Subscribe to 3000 tokens     │
│  3. ws.set_mode(MODE_FULL) → Get complete tick data     │
│  4. on_ticks() → Receive real-time updates              │
│  5. Store ticks in Redis                                │
│  6. Build option chain from ticks                       │
└─────────────────────────────────────────────────────────┘
```

---

## **💡 Key Insights**

1. **Minimal REST API Usage**: Only 3 REST endpoints used, all during initialization
2. **WebSocket-Heavy**: 99% of data comes from WebSocket streaming
3. **No Historical Data**: Project is purely real-time focused
4. **Efficient Design**: Leverages WebSocket's low latency for option chain updates
5. **Redis as Bridge**: Decouples WebSocket streaming from option chain construction

This architecture is optimized for **real-time option chain monitoring** rather than historical analysis or backtesting! 🚀