import pandas as pd
import numpy as np
from app.ccxt_parser import load_market, load_crypto_info


async def get_spot_pairs():
    data = await load_market()
    return [
        symbol
        for symbol, info in data.items()
        if info.get('spot') and info.get('active') is True
    ]


async def get_info_about_spot(min_volume: int = 0, limit: int = 0):
    spot_tickers = await load_crypto_info(category='spot')
    if not spot_tickers:
        return []

    rows = []
    for symbol, ticker in spot_tickers.items():
        if not symbol.endswith('/USDT'):
            continue

        rows.append({
            'symbol':      symbol,
            'price':       ticker.get('last'),
            'percentage':  ticker.get('percentage'),
            'volume_24h':  ticker.get('quoteVolume'),
            'high':        ticker.get('high'),
            'low':         ticker.get('low'),
            'bid':         ticker.get('bid'),
            'ask':         ticker.get('ask'),
            'vwap':        ticker.get('vwap'),
            'base_volume': ticker.get('baseVolume'),
        })

    if not rows:
        return []

    df = pd.DataFrame(rows)


    num_cols = ['price', 'high', 'low', 'bid', 'ask', 'vwap',
                'base_volume', 'volume_24h', 'percentage']
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')


    df = df[df['volume_24h'] > min_volume].copy()
    df['volatility_%'] = ((df['high'] - df['low']) / df['low'].replace(0, np.nan) * 100).round(3)
    df['spread_%']     = ((df['ask'] - df['bid']) / df['bid'].replace(0, np.nan) * 100).round(4)
    df['vwap_diff_%']  = ((df['price'] - df['vwap']) / df['vwap'].replace(0, np.nan) * 100).round(2)
    df['range_pos_%']  = ((df['price'] - df['low']) / (df['high'] - df['low']).replace(0, np.nan) * 100).round(1)
    df['to_high_%']    = ((df['high'] - df['price']) / df['price'].replace(0, np.nan) * 100).round(2)
    df['to_low_%']     = ((df['price'] - df['low'])  / df['price'].replace(0, np.nan) * 100).round(2)
    df['calc_vwap']    = (df['volume_24h'] / df['base_volume'].replace(0, np.nan)).round(6)
    df['vwap'] = df['vwap'].round(6)
    df = df[df['volatility_%'] > 0].copy()


    df = df.sort_values(by='volume_24h', ascending=False)
    if limit > 0:
        df = df.head(limit)


    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=['volume_24h', 'price', 'high', 'low'])


    return df.where(pd.notna(df), None).to_dict(orient='records')