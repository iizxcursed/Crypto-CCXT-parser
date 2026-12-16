# CCXT Crypto Screener

**English** | [Русский](./README.ru.md)

Asynchronous cryptocurrency pairs parser built on [ccxt](https://github.com/ccxt/ccxt), FastAPI, and aiogram 3.
Collects data on **spot** and **futures** USDT pairs from the Bybit exchange,
computes derived metrics (volatility, spread, funding APR, liquidity density),
exposes them via a REST API, and sends real-time signal alerts with candlestick charts to Telegram.

---

## Features

- **Spot pairs** — price, volume, high/low, bid/ask, VWAP and derived metrics
- **Futures pairs** — same as above + funding rate, open interest, mark/index price, funding APR
- **Asynchronous** — `asyncio` + `ccxt.async_support`, does not block the event loop
- **Derived metrics** — volatility, spread, range position, `vol_to_oi`, `liq_density`
- **FastAPI** — Swagger auto-docs (redirecting to html page with table-data)
- **Aiogram** — background Telegram alert worker with `15m` candlestick charts (`mplfinance`, `BytesIO`), per-symbol cooldowns, and rate-limit handling (`TelegramRetryAfter`)

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/iizxcursed/Crypto-CCXT-parser-and-Telegram-Bot
cd Crypto-CCXT-parser-and-Telegram-Bot

# 2. Create a virtual environment
python -m venv .venv

# 3. Activate it
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

---

## Configuration

Create a `.env` file in the root directory:

```env
BOT_TOKEN=your_telegram_bot_token
CHANNEL_ID=your_channel_id
```

Screening thresholds can be adjusted in `automatization/message_sender.py` (`MIN_VOLUME`, `MIN_CHANGE`, `CHECK_INTERVAL`, `COOLDOWN`).

---

## Usage

```bash
# Start Telegram signal bot
python -m automatization.message_sender

# Start FastAPI web server
uvicorn main:app --host 0.0.0.0 --port 8000
```
