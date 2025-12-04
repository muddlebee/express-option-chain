I'll analyze the project to understand how the option chain (OI chain) is built by fetching data from KITE and utilizing Redis.

[5 tools called]

Now let me look at a few more files to get a complete picture:

[3 tools called]

Perfect! Now I have a comprehensive understanding of the project. Let me explain how the OI (Open Interest) chain is built by fetching data from KITE and utilizing Redis.

## Project Architecture: How the Option Chain (OI Chain) is Built

This project creates a real-time **Option Chain** (including Open Interest data) by fetching data from **Kite Connect APIs** and using **Redis** as a high-performance cache. Here's a detailed breakdown:

---

## 🏗️ **Architecture Overview**

The system follows a **3-layer architecture**:

1. **Data Ingestion Layer** - Fetches instruments and real-time ticks from Kite
2. **Caching Layer** - Redis stores processed data for fast retrieval
3. **API Layer** - Provides clean interfaces to fetch option chains

---

## 📊 **Data Flow: Step-by-Step**

### **Phase 1: Instrument Setup (One-time daily)**

```python
KiteInstrumentManager → Kite API → Redis
```

**What happens:**

1. **`KiteInstrumentManager.__init__()`** (lines 24-29 in `instrument_manager.py`):
   - Connects to Kite using API credentials
   - Calls `fetch_instruments()` to get ALL instruments from Kite
   - Calls `fetch_ltp()` to get Last Traded Price of underlying stocks
   - Saves last fetch timestamp

2. **`process_instruments()`** (lines 66-135):
   - Parses all instruments and filters options (segment contains 'OPT')
   - Creates a hierarchical data structure:
   
   ```
   'NFO:HDFCBANK' → {
       "23-02-2023": [
           {token: 20592386, strike_price: 1360.0, instrument_type: "CE", ...},
           {token: 20592388, strike_price: 1360.0, instrument_type: "PE", ...},
           ...
       ],
       "25-03-2023": [...]
   }
   ```

3. **Redis Storage** - Three key data structures are created:
   - **`option_token_info`** (Hash): Maps `exchange:symbol` → expiry → list of option tokens
   - **`ltp`** (Hash): Maps `NSE:SYMBOL` → last traded price
   - **`valid_option_expiry`** (Set): All valid expiry dates

---

### **Phase 2: Real-time Tick Streaming**

```python
OptionStream → Multiple WebSocket Processes → Redis
```

**What happens:**

1. **`OptionStream.__init__()`** (lines 108-144 in `option_stream.py`):
   - Takes trading symbols (e.g., `['NFO:HDFCBANK', 'NFO:RELIANCE']`)
   - Fetches all option tokens for these symbols using `KiteInstrumentFetcher`
   - Applies filters (e.g., percentage criteria to remove far OTM/ITM options)
   - Validates expiry dates and symbol formats

2. **`OptionStream.start()`** (lines 146-177):
   - **Parallel Processing**: Creates up to 3 separate **Python processes**
   - Each process handles up to 3000 tokens (Kite's limit)
   - Each process establishes a **WebSocket connection** to Kite

3. **`OptionChainTicker`** (lines 27-94 in `option_stream.py`):
   - **`on_connect()`**: Subscribes to tokens in FULL mode (includes OI, depth, volume)
   - **`on_ticks()`**: Receives real-time ticks from Kite WebSocket
   - **`handle_ticks()`**: Stores each tick in Redis:
   
   ```python
   # Line 78
   self.db.hset('ticks', tick['instrument_token'], json.dumps(tick))
   ```

**Redis Storage:**
- **`ticks`** (Hash): Maps `instrument_token` → complete tick data (including OI, bid/ask, volume, etc.)

---

### **Phase 3: Option Chain Construction**

```python
OptionChainCreator → Redis (reads ticks) → Redis (writes option_chain)
```

**What happens:**

1. **`create_option_chain()`** (lines 49-122 in `option_chain.py`):
   - Runs continuously in a loop (line 258-263 in `option_stream.py`)
   - For each trading symbol:
     - Fetches `option_token_info` from Redis
     - For each token, fetches the latest **tick** from Redis
     - Extracts option details: OI, premium, bid/ask, depth, volume
     - Groups by strike price (CE and PE together)

2. **Data Transformation** (lines 90-122):
   ```python
   strike_price_instrument_type_map = {
       1600.0: {
           'ce': {oi: 398750, premium: 65.0, bid_price: 63.4, ...},
           'pe': {oi: 1410200, premium: 4.55, bid_price: 4.55, ...}
       },
       1650.0: {...}
   }
   ```

3. **Redis Storage:**
   - **`option_chain`** (Hash): Maps `exchange:symbol` → complete option chain JSON

---

### **Phase 4: Data Retrieval**

```python
OptionChainFetcher → Redis → User Application
```

**What happens:**

1. **`get_option_chain()`** (lines 21-30 in `option_chain.py`):
   - Simple Redis hash lookup
   - Returns complete option chain in ~3ms
   - Includes: underlying value, all strikes, CE/PE data, OI, Greeks, depth

---

## 🔑 **Key Redis Data Structures**

| Redis Key | Type | Purpose | Example |
|-----------|------|---------|---------|
| `option_token_info` | Hash | Maps symbols to their option tokens | `NFO:HDFCBANK` → token list |
| `ltp` | Hash | Last traded prices of underlying stocks | `NSE:HDFCBANK` → 1653.0 |
| `valid_option_expiry` | Set | All valid expiry dates | `{"23-02-2023", "25-03-2023"}` |
| `ticks` | Hash | Real-time tick data for each token | `20592386` → tick JSON |
| `option_chain` | Hash | Constructed option chains | `NFO:HDFCBANK` → option chain JSON |
| `option_chain_config` | String | Metadata (last instrument fetch time) | `{"instrument_last_fetch_time": "..."}` |

---

## 🚀 **Performance Optimizations**

1. **Parallel WebSocket Connections**: Uses Python multiprocessing to handle 9000 tokens simultaneously (3 processes × 3000 tokens)

2. **Threaded Tick Handling**: Each tick batch is processed in a separate thread to avoid blocking WebSocket (line 65 in `option_stream.py`)

3. **Redis as Hot Cache**: Sub-millisecond lookups for option chains

4. **Percentage Filtering**: Reduces token count by filtering far OTM/ITM options (lines 213-262 in `instrument_manager.py`)

5. **Sorted Strike Prices**: Options are pre-sorted by strike price for faster rendering (lines 131-133 in `instrument_manager.py`)

---

## 📈 **Open Interest (OI) Data Flow**

The **OI (Open Interest)** specifically comes from:

1. **Kite WebSocket Tick** (FULL mode) contains:
   - `oi`: Current open interest
   - `oi_day_high`: Day's highest OI
   - `oi_day_low`: Day's lowest OI

2. **Stored in Redis** via `handle_ticks()` (line 78 in `option_stream.py`)

3. **Extracted in Option Chain** via `get_option_detail()` (lines 125-152 in `option_chain.py`):
   ```python
   'oi': tick['oi'],
   'oi_day_high': tick['oi_day_high'],
   'oi_day_low': tick['oi_day_low'],
   ```

---

## 🔄 **Complete Lifecycle**

```
┌─────────────────────────────────────────────────────────┐
│  1. KiteInstrumentManager (Daily)                       │
│     - Fetch all instruments from Kite                   │
│     - Store in Redis: option_token_info, ltp            │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│  2. OptionStream.start() (Real-time)                    │
│     - Create 3 WebSocket processes                      │
│     - Subscribe to 9000 tokens                          │
│     - Store ticks in Redis continuously                 │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│  3. OptionChainCreator (Background Loop)                │
│     - Read ticks from Redis                             │
│     - Build option chain structure                      │
│     - Store in Redis: option_chain                      │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│  4. OptionChainFetcher (User API)                       │
│     - Read option_chain from Redis                      │
│     - Return to user application                        │
└─────────────────────────────────────────────────────────┘
```

---

## 💡 **Design Rationale**

**Why this architecture works:**

1. **Separation of Concerns**: Instrument management, streaming, and chain construction are independent
2. **Scalability**: Multiple processes handle Kite's 9000 token limit
3. **Low Latency**: Redis provides sub-millisecond access to option chains
4. **Resilience**: Process health checks and auto-restart on failures (lines 217-246 in `option_stream.py`)
5. **Flexibility**: Supports all exchanges (NFO, MCX, CDS, BCD) with the same architecture

This is a well-architected system that efficiently bridges Kite's WebSocket API with a high-performance caching layer to deliver real-time option chains with minimal latency! 🎯dc91bc4a-ac26-4a9e-881b-d88f1380063b

Cursor: Building OI chain with KITE and Redis