# 📈 Binance Futures Testnet – Trading Bot CLI

A production-style Python CLI application for placing **MARKET** and **LIMIT** orders on the **Binance USDT-M Futures Testnet**. Built as a clean, interview-quality backend engineering project demonstrating proper software structure, validation, logging, error handling, and user-friendly terminal output.

---

## ✨ Features

- Place **MARKET** and **LIMIT** orders (BUY / SELL)
- Full CLI interface powered by `argparse`
- Input validation with descriptive error messages
- Coloured, formatted terminal output via `rich`
- Rotating file-based logging to `logs/trading.log`
- Proper exception handling for API, network, and auth errors
- Clean modular project structure

---

## 🛠 Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.11+ | Language |
| python-binance | Binance API client |
| python-dotenv | Environment variable management |
| rich | Terminal UI / coloured output |
| argparse | CLI argument parsing |
| logging | Structured file logging |

---

## 📦 Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourname/trading-bot.git
cd trading-bot
```

### 2. Create and activate a virtual environment

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Binance Futures Testnet Setup

### Step 1 – Register / log in to the Testnet

Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com) and sign in with your GitHub account.

### Step 2 – Generate API keys

1. Click your profile icon → **API Key**
2. Click **Generate API Key**
3. Copy both the **API Key** and **Secret Key** — the secret is shown only once

### Step 3 – Fund your testnet account

On the testnet dashboard, click **Assets → USDT → Deposit** to receive free test USDT.

---

## ⚙️ Configuration

Copy the example env file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> ⚠️ Never commit `.env` to version control. It is already listed in `.gitignore`.

---

## 🚀 Usage

### Place a MARKET order

```bash
# Buy 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# Sell 0.05 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.05
```

### Place a LIMIT order

```bash
# Buy 0.01 BTC at $58,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 58000

# Sell 0.1 ETH at $3,200.50
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200.50
```

### CLI Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--symbol` | ✅ | Trading pair (e.g. `BTCUSDT`) |
| `--side` | ✅ | `BUY` or `SELL` |
| `--type` | ✅ | `MARKET` or `LIMIT` |
| `--quantity` | ✅ | Order size (must be > 0) |
| `--price` | ⚠️ LIMIT only | Limit price (must be > 0) |

---

## 🖥 Example Output

```
──────────── Binance Futures Testnet – Trading Bot ────────────
2024-01-15 10:23:41 UTC

╭─────────────────── 📋  Order Request ───────────────────╮
│ Symbol    │ BTCUSDT                                      │
│ Side      │ BUY                                          │
│ Type      │ MARKET                                       │
│ Quantity  │ 0.01                                         │
╰──────────────────────────────────────────────────────────╯

╭────────────────── ✅  Order Response ───────────────────╮
│ Order ID       │ 3279987241                              │
│ Symbol         │ BTCUSDT                                 │
│ Side           │ BUY                                     │
│ Type           │ MARKET                                  │
│ Quantity       │ 0.01                                    │
│ Avg Fill Price │ 42381.50                                │
│ Status         │ FILLED                                  │
╰──────────────────────────────────────────────────────────╯

╭──────────────────────────────────────────────────────────╮
│  Order placed successfully!                              │
│  MARKET BUY on BTCUSDT submitted to Binance Testnet.     │
╰──────────────────────────────────────────────────────────╯
```

---

## 📁 Project Structure

```
trading_bot/
│
├── bot/                    # Core business logic package
│   ├── __init__.py
│   ├── client.py           # Binance Futures Testnet client wrapper
│   ├── orders.py           # place_market_order / place_limit_order
│   ├── validators.py       # CLI input validation
│   └── logging_config.py   # Rotating file logging setup
│
├── logs/                   # Auto-created; stores trading.log
│
├── cli.py                  # Main entrypoint – argparse + rich UI
├── .env.example            # Template for API credentials
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

---

## ⚠️ Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing `--price` on LIMIT order | Validation error before any API call |
| Quantity ≤ 0 | Validation error with clear message |
| Invalid symbol format | Validation error with guidance |
| Missing `.env` credentials | `EnvironmentError` with setup hint |
| Binance API error (e.g. bad symbol) | `BinanceAPIException` caught, code + message printed |
| Network timeout / DNS failure | `BinanceRequestException` caught, network error printed |
| Any other exception | Generic catch-all; exits with code 1 |

All errors are printed in a red `rich` panel in the terminal **and** written to `logs/trading.log`.

---

## 📄 Logging

Logs are written to `logs/trading.log` with rotating file handler (5 MB max, 3 backups).

Each line follows this format:

```
2024-01-15 10:23:41 | INFO     | bot.orders | Placing MARKET BUY order | symbol=BTCUSDT | qty=0.01
2024-01-15 10:23:42 | INFO     | bot.orders | MARKET order response: {'orderId': 327998724, ...}
```

Log levels used:

| Level | Used for |
|-------|----------|
| `DEBUG` | Detailed flow (validation steps, symbol info) |
| `INFO` | Order requests, responses, client init |
| `WARNING` | Validation failures, missing optional data |
| `ERROR` | API errors, network failures, exceptions |

---

## 📝 Notes

- This bot targets **Testnet only** — no real funds are at risk.
- `python-binance` is configured with `testnet=True` which points all futures requests to `testnet.binancefuture.com`.
- Default `timeInForce` for LIMIT orders is `GTC` (Good Till Cancelled).

---

## 📜 License

MIT
