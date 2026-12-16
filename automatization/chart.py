import mplfinance
import pandas as pd
import matplotlib.pyplot as plt
from io import BytesIO

def build_chart(candles, symbol):
    df = pd.DataFrame(candles, columns= ['timestamp', 'Open', 'High', 'Low', 'Close', 'Volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'],unit='ms')
    df.set_index('timestamp', inplace= True)
    buf = BytesIO()
    mplfinance.plot(df, type = 'candle', datetime_format='%H:%M', style = 'nightclouds', volume=False, title =symbol, savefig = dict(fname=buf, format='png', bbox_inches='tight'))
    plt.close('all')
    buf.seek(0)
    return buf