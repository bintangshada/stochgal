import os
import pandas as pd
import logging
from alpha_vantage.foreignexchange import ForeignExchange

AV_KEY = os.getenv("ALPHAVANTAGE_KEY")
if not AV_KEY:
    raise RuntimeError("Set ALPHAVANTAGE_KEY in your .env file")

TIMEFRAMES = {
    "D1": "FX_DAILY",
    "H4": "FX_INTRADAY",
    "H1": "FX_INTRADAY",
    "M15": "FX_INTRADAY",
}
PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD"]

_candle_cache: dict[str, dict[str, pd.DataFrame]] = {}

logger = logging.getLogger(__name__)

fx = ForeignExchange(key=AV_KEY, output_format='pandas')

def _intraday(symbol: str, interval: str, outputsize: str = "compact") -> pd.DataFrame:
    data, _ = fx.get_currency_intraday(
        from_symbol=symbol[:3],
        to_symbol=symbol[3:],
        interval=interval,
        outputsize=outputsize,
    )
    data = data.rename(columns=lambda c: c.split('. ')[1])
    data.index = pd.to_datetime(data.index)
    data = data.astype(float)
    data = data.reset_index().rename(columns={"index": "time"})
    data["tick_volume"] = 0
    return data[["time", "open", "high", "low", "close", "tick_volume"]]

def fetch_candles(symbol: str, timeframe: str, n: int = 500) -> pd.DataFrame:
    if timeframe not in TIMEFRAMES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    if timeframe == "D1":
        data, _ = fx.get_currency_daily(
            from_symbol=symbol[:3],
            to_symbol=symbol[3:],
            outputsize="compact",
        )
        data = data.rename(columns=lambda c: c.split('. ')[1])
        data.index = pd.to_datetime(data.index)
        data = data.astype(float)
        data = data.reset_index().rename(columns={"index": "time"})
        data["tick_volume"] = 0
        df = data[["time", "open", "high", "low", "close", "tick_volume"]]
    else:
        interval_map = {"M15": "15min", "H1": "60min", "H4": "60min"}
        interval = interval_map[timeframe]
        df = _intraday(symbol, interval=interval, outputsize="compact")
        if timeframe == "H4":
            df = (
                df.set_index("time")
                .resample("4H")
                .agg({"open": "first", "high": "max", "low": "min", "close": "last", "tick_volume": "sum"})
                .dropna()
                .reset_index()
            )
    df = df.sort_values("time", ascending=False).head(n).reset_index(drop=True)
    return df

def update_cache() -> None:
    for pair in PAIRS:
        if pair not in _candle_cache:
            _candle_cache[pair] = {}
        for tf_name in TIMEFRAMES.keys():
            try:
                df = fetch_candles(pair, tf_name, n=500)
                _candle_cache[pair][tf_name] = df
            except Exception as e:
                logger.error(f"Error fetching {pair} {tf_name}: {e}")

def get_cached(symbol: str, timeframe: str) -> pd.DataFrame:
    return _candle_cache.get(symbol, {}).get(timeframe)
