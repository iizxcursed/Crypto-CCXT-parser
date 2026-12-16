from fastapi import FastAPI, APIRouter, Query, HTTPException
from app.ccxt_parser import count_trading_pairs
from app.spot_pairs.spot_parser import get_spot_pairs, get_info_about_spot
from app.futures_pairs.futures_parser import get_futures_pairs, get_info_about_futures
from fastapi.responses import FileResponse, RedirectResponse

app = FastAPI(title="CCXT Crypto Screener")


def check_data(data):
    if data is None:
        raise HTTPException(status_code=502, detail='Couldnt reach')
    if not data:
        raise HTTPException(
            status_code=404, detail='We couldnt find any pairs')
    return data

# ------------------------ REDIRECTING TO HTML !!LOCAL!! SITE -----------------------------------
@app.get("/futures", tags=["Pages"])
async def futures_page():
    return FileResponse("templates/futures.html")

@app.get("/spot", tags=["Pages"])
async def spot_page():
    return FileResponse("templates/spot.html")


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/futures")

# ------------------------ TOTAL TRADING_PAIRS -----------------------------------
collect_router = APIRouter(
    prefix='/get_data', tags=["Number of trading pairs"])


@collect_router.get('/Trading_pairs/number')
async def get_number_of_mixed_trading_pairs():
    data = await count_trading_pairs()
    return check_data(data)


# ------------------------------- SPOT -------------------------------------------------
collect_router1 = APIRouter(prefix='/get_data', tags=["Spot trading pairs"])


@collect_router1.get('/Trading_pairs/Spot')
async def collect_spot():
    data = await get_spot_pairs()
    return check_data(data)


@collect_router1.get('/Trading_pairs/Spot/Info')
async def collect_spot_data(
        min_volume: int = Query(default=0, ge=0),
        limit: int = Query(default=0, ge=0, le=500)):
    data = await get_info_about_spot(min_volume=min_volume, limit=limit)
    return check_data(data)


# -------------------------------- FUTURES ------------------------------------------
collect_router2 = APIRouter(prefix='/get_data', tags=["Futures Trading pairs"])


@collect_router2.get('/Trading_pairs/Futures')
async def collect_futures():
    data = await get_futures_pairs()
    return check_data(data)

@collect_router2.get('/Trading_pairs/Futures/Info')
async def collect_futures_data(
        min_volume: int = Query(default=0, ge=0),
        limit: int = Query(default=0, ge=0, le=9999)):
    data = await get_info_about_futures(min_volume = min_volume, limit = limit)
    return check_data(data)

app.include_router(collect_router)
app.include_router(collect_router1)
app.include_router(collect_router2)
