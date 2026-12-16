import time
import asyncio

from os import getenv
from dotenv import load_dotenv
from aiogram import Bot
from aiogram.exceptions import TelegramRetryAfter
from aiogram.types import BufferedInputFile
from app.futures_pairs.futures_parser import get_info_about_futures
from app.ccxt_parser import show_chart
from automatization.chart import build_chart
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta, timezone
load_dotenv()



MIN_VOLUME = 1000000 #1M$
MIN_CHANGE = 4 # %
CHECK_INTERVAL = 1800 #30 Minutes
COOLDOWN = 7200 #2 Hours
TOKEN = getenv("BOT_TOKEN")
CHANNEL_ID = getenv('CHANNEL_ID')

time_dict = {}

async def send_signal_post(bot, candles, symbol, text):
    if candles:
        chart_buf = build_chart(candles,symbol)   
        photo = BufferedInputFile(chart_buf.read(), filename='chart.png')
        await bot.send_photo(CHANNEL_ID, photo=photo, caption=text, parse_mode="HTML")
    else: 
        await bot.send_message(CHANNEL_ID, text=text, parse_mode="HTML")


async def get_signal_data() -> list[dict]:
    data = await get_info_about_futures(min_volume = MIN_VOLUME)
    if data:
        return data
    return []


async def cleaned_signals() -> list[dict]:
    clean_data = await get_signal_data()
    if not clean_data:
        return []
    current_time = time.time()
    rows = []
    for item in clean_data:
        pct = item.get('percentage')
        symbol = item.get('symbol')
        if pct is not None and abs(pct) >= MIN_CHANGE:
            if current_time - time_dict.get(symbol,0) < COOLDOWN:
                continue
            time_dict[symbol] = current_time
            rows.append(item)
    return rows



async def telegram_bot_message():
    bot = Bot(token = TOKEN)
    try:  
        while True:
            try:   
                data = await cleaned_signals()
                for item in data:
                    try:    
                        symbol = item['symbol'].split(':')[0]
                        candles = await show_chart(item['symbol'])
                        pct = item['percentage']
                        direction = "🟢 LONG" if pct > 0 else "🔴 SHORT"
                        utc_time = datetime.now(timezone.utc)
                        rus_time = datetime.now(timezone(timedelta(hours=3)))
                        text = (
                                f"<b>#{symbol}</b> | {direction}\n\n"
                                f"💰 <b>Цена:</b> <code>${item['price']}</code> (<b>{pct:+.2f}%</b>)\n"
                                f"📊 <b>Объём 24ч:</b> ${item['volume_24h']:,.0f}\n"
                                f"📈 <b>OI:</b> ${(item.get('open_interest_$') or 0):,.0f}\n"
                                f"💸 <b>Funding:</b> {item.get('funding_rate') or 0}%\n"
                                f"🕒 <b>[UTC]Time:</b> {utc_time.strftime('%H:%M')}\n"
                                f"🕒 <b>[MSK]Time:</b> {rus_time.strftime('%H:%M')}\n"
                                f"⚡️Если не шаришь за UTC - добавь +3 часа и график получится по МСК⚡️"
    )
                        
                        await send_signal_post(bot,candles,symbol,text)
                        await asyncio.sleep(3.5)
                    except TelegramRetryAfter as e:
                        print(f"Флуд-лимит, жду {e.retry_after} сек...")
                        await asyncio.sleep(e.retry_after)
                        await send_signal_post(bot,candles,symbol, text)
            except Exception as e:
                print(f'Error {e}')
            await asyncio.sleep(CHECK_INTERVAL)
    finally:
        await bot.session.close()
if __name__ == '__main__':
    asyncio.run(telegram_bot_message())