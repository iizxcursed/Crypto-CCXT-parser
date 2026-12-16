import pandas as pd
import asyncio
import ccxt.async_support as ccxt


async def load_market():
    exchange = ccxt.bybit({'timeout': 10000})
    try:    
        markets = await exchange.load_markets()
        return markets
    except (ccxt.NetworkError, ccxt.ExchangeError) as e:
        print(f"Ошибка сети или биржи: {e}")
        return None
    except Exception as e:
        print(f"Непредвиденная ошибка: {e}")
        return None
    finally:
        await exchange.close()
        
        
async def count_trading_pairs():
    data = await load_market()
    if data is not None:
        symbols = len(list(data.keys()))
        return f'We have found {symbols} trading pairs'
        

async def load_crypto_info(category: str):
    exchange = ccxt.bybit({'timeout': 10000})
    try:
        return await exchange.fetch_tickers(params={'category': category})
    except (ccxt.NetworkError, ccxt.ExchangeError) as e:
        print(f"Ошибка сети или биржи: {e}")
        return None
    except Exception as e:
        print(f"Непредвиденная ошибка: {e}")
        return None
    finally:
        await exchange.close()


async def show_chart(symbol: str, timeframe: str = '15m', limit: int = 80):
    exchange = ccxt.bybit({'timeout': 10000})
    try:    
        get_candles = await exchange.fetch_ohlcv(symbol, timeframe= timeframe, limit= limit)
        return get_candles
    except (ccxt.NetworkError, ccxt.ExchangeError) as e:
        print(f"Ошибка сети или биржи: {e}")
        return None
    except Exception as e:
        print(f"Непредвиденная ошибка: {e}")
        return None
    finally:
        await exchange.close()