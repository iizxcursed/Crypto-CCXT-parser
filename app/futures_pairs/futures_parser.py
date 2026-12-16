import pandas as pd
import numpy as np
from app.ccxt_parser import load_market, load_crypto_info


async def get_futures_pairs():
    data = await load_market()
    return [
        symbol
        for symbol, info in data.items()
        if info.get('swap') and info.get('active') is True
    ]


async def get_info_about_futures(min_volume: int = 0, limit: int = 0):
    futures_tickers = await load_crypto_info(category='linear')
    if not futures_tickers:
        return []

    rows = []
    for symbol, ticker in futures_tickers.items():
        if not symbol.endswith('/USDT:USDT'):
            continue

        info = ticker.get('info', {}) or {}
        rows.append({
            'symbol':         symbol,
            'price':          ticker.get('last'),
            'funding_rate':   info.get('fundingRate'),
            'open_interest_$': info.get('openInterestValue'),
            'percentage':     ticker.get('percentage'),
            'volume_24h':     ticker.get('quoteVolume'),
            'high':           ticker.get('high'),
            'low':            ticker.get('low'),
            'bid':            ticker.get('bid'),
            'ask':            ticker.get('ask'),
            'vwap':           ticker.get('vwap'),
            'base_volume':    ticker.get('baseVolume'),
            'index_price':    info.get('indexPrice'),
            'mark_price':     info.get('markPrice'),
        })

    if not rows:
        return []

    df = pd.DataFrame(rows)


    num_cols = ['price', 'high', 'low', 'bid', 'ask', 'vwap',
                'base_volume', 'volume_24h', 'percentage',
                'funding_rate', 'open_interest_$', 'index_price', 'mark_price']
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')


    df = df[df['volume_24h'] > min_volume].copy()


    df['funding_rate'] = df['funding_rate'] * 100
    df['index_diff_%'] = ((df['price'] - df['index_price']) / df['index_price'].replace(0, np.nan) * 100).round(3)
    df['mark_diff_%']  = ((df['price'] - df['mark_price'])  / df['mark_price'].replace(0, np.nan)  * 100).round(3)
    df['vol_to_oi']    = (df['volume_24h'] / df['open_interest_$'].replace(0, np.nan)).round(4)
    df['volatility_%'] = ((df['high'] - df['low']) / df['low'].replace(0, np.nan) * 100).round(3)
    df['spread_%']     = ((df['ask'] - df['bid']) / df['bid'].replace(0, np.nan) * 100).round(4)
    df['vwap_diff_%']  = ((df['price'] - df['vwap']) / df['vwap'].replace(0, np.nan) * 100).round(2)
    df['range_pos_%']  = ((df['price'] - df['low']) / (df['high'] - df['low']).replace(0, np.nan) * 100).round(1)
    df['to_high_%']    = ((df['high'] - df['price']) / df['price'].replace(0, np.nan) * 100).round(2)
    df['to_low_%']     = ((df['price'] - df['low'])  / df['price'].replace(0, np.nan) * 100).round(2)
    df['calc_vwap']    = (df['volume_24h'] / df['base_volume'].replace(0, np.nan)).round(6)


    df['funding_APR_%'] = (df['funding_rate'] * 3 * 365).round(4)

  
    df['funding_rate']    = df['funding_rate'].round(4)
    df['open_interest_$'] = df['open_interest_$'].round(0)
    df['index_price']     = df['index_price'].round(6)
    df['mark_price']      = df['mark_price'].round(6)
    df['vwap']            = df['vwap'].round(6)

    df = df[df['volatility_%'] > 0].copy()
    df['liq_density_$'] = (df['volume_24h'] / df['volatility_%']).round(0)


    df = df.sort_values(by='volume_24h', ascending=False)
    if limit > 0:
        df = df.head(limit)

    df = df.replace([np.inf, -np.inf], np.nan)


    df = df.dropna(subset=['volume_24h', 'price', 'high', 'low'])


    return df.where(pd.notna(df), None).to_dict(orient='records')