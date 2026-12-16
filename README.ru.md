# CCXT Crypto Screener

[English](./README.md) | **Русский**

Асинхронный парсер и скринер криптовалютных пар на базе [ccxt](https://github.com), FastAPI и aiogram 3.
Собирает данные по **спотовым** и **фьючерсным** USDT-парам с биржи Bybit,
рассчитывает производные метрики (волатильность, спред, годовой фандинг APR, плотность ликвидности),
отдаёт их через REST API и отправляет сигналы со свечными графиками в Telegram.

---

## Возможности

- **Спотовые пары** — цена, объём, high/low, bid/ask, VWAP и производные метрики
- **Фьючерсные пары** — всё то же самое + ставка финансирования, открытый интерес (OI), mark/index цена, funding APR
- **Асинхронность** — `asyncio` + `ccxt.async_support`, не блокирует event loop
- **Производные метрики** — волатильность, спред, позиция в дневном диапазоне, `vol_to_oi`, `liq_density`
- **FastAPI** — автодокументация Swagger (редирект на HTML-страницу с таблицей данных)
- **Aiogram** — фоновый воркер рассылки сигналов в Telegram со свечными графиками `15m` (`mplfinance`, `BytesIO`), кулдауном по монетам и обработкой лимитов API (`TelegramRetryAfter`)

---

## Установка

```bash
# 1. Клонировать репозиторий
git clone https://github.com/iizxcursed/Crypto-CCXT-parser-and-Telegram-Bot
cd Crypto-CCXT-parser-and-Telegram-Bot

# 2. Создать виртуальное окружение
python -m venv .venv

# 3. Активировать его
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

# 4. Установить зависимости
pip install -r requirements.txt
```

---

## Настройка

Создайте файл `.env` в корневой директории проекта:

```env
BOT_TOKEN=ваш_токен_telegram_бота
CHANNEL_ID=id_вашего_канала
```

Пороги фильтрации для сигналов настраиваются в `automatization/message_sender.py` (`MIN_VOLUME`, `MIN_CHANGE`, `CHECK_INTERVAL`, `COOLDOWN`).

---

## Запуск

```bash
# Запуск Telegram-бота с сигналами
python -m automatization.message_sender

# Запуск веб-сервера FastAPI
uvicorn main:app --host 0.0.0.0 --port 8000
```

