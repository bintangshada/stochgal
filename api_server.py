import asyncio
import threading
import time
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from data_collector import update_cache
from signal_engine import evaluate_all, latest_signals

app = FastAPI(title="Data API")

_last_update: float = 0.0

@app.get("/status")
async def status():
    return JSONResponse(content={
        "status": "ok",
        "last_cache_update": _last_update,
        "active_signals": len(latest_signals)
    })

@app.get("/signals")
async def get_signals():
    return JSONResponse(content=latest_signals)

@app.get("/item/{symbol}")
async def get_item(symbol: str):
    data = latest_signals.get(symbol.upper())
    if data:
        return JSONResponse(content=data)
    return JSONResponse(content={"detail": "Not found"}, status_code=404)

def _background_loop():
    global _last_update
    while True:
        try:
            update_cache()
            evaluate_all()
            _last_update = time.time()
        except Exception as e:
            print(f"Background loop error: {e}")
        time.sleep(60)

def start_background():
    thread = threading.Thread(target=_background_loop, daemon=True)
    thread.start()

@app.on_event("startup")
async def startup_event():
    start_background()
