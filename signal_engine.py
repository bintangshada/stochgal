import pandas as pd
from typing import Optional, Dict
from indicators import calculate_stochastic, point_of_control, nearest_support_resistance
from data_collector import get_cached

STOCH_K = 8
STOCH_D = 3
STOCH_SMOOTH_K = 3
RRR_MIN = 1.5

latest_signals: Dict[str, Dict] = {}

def _check_stoch_momentum(df: pd.DataFrame, timeframe: str) -> bool:
    stoch_df = calculate_stochastic(df, k_period=STOCH_K, d_period=STOCH_D, smooth_k=STOCH_SMOOTH_K)
    latest = stoch_df.iloc[-1]
    if latest['stoch_k'] < latest['stoch_d'] and latest['stoch_k'] > 80:
        return False
    if latest['stoch_k'] > latest['stoch_d'] and latest['stoch_k'] < 20:
        return True
    return None

def _evaluate_pair(symbol: str) -> Optional[Dict]:
    df_d1 = get_cached(symbol, "D1")
    df_h4 = get_cached(symbol, "H4")
    df_h1 = get_cached(symbol, "H1")
    df_m15 = get_cached(symbol, "M15")
    if any(d is None for d in [df_d1, df_h4, df_h1, df_m15]):
        return None
    current_price = df_m15['close'].iloc[-1]
    sr = nearest_support_resistance(df_m15, current_price)
    r1 = sr.get("R1")
    s1 = sr.get("S1")
    momentum_h1 = _check_stoch_momentum(df_h1, "H1")
    momentum_m15 = _check_stoch_momentum(df_m15, "M15")
    if momentum_h1 is None or momentum_m15 is None:
        return None
    poc_price = point_of_control(df_h4)
    def rrr(entry, tp, sl):
        if tp is None or sl is None:
            return 0
        return abs(tp - entry) / abs(entry - sl)
    if r1 and abs(current_price - r1) < 0.0001:
        if not momentum_h1 and not momentum_m15:
            tp = poc_price
            sl = r1 - (tp - r1) / RRR_MIN
            if rrr(r1, tp, sl) >= RRR_MIN:
                return {"pair": symbol, "position": "SELL", "entry": r1, "sl": sl, "tp": tp, "rrr": rrr(r1, tp, sl)}
    if s1 and abs(current_price - s1) < 0.0001:
        if momentum_h1 and momentum_m15:
            tp = poc_price
            sl = s1 + (tp - s1) / RRR_MIN
            if rrr(s1, tp, sl) >= RRR_MIN:
                return {"pair": symbol, "position": "BUY", "entry": s1, "sl": sl, "tp": tp, "rrr": rrr(s1, tp, sl)}
    return None

def evaluate_all() -> None:
    from data_collector import PAIRS
    for sym in PAIRS:
        signal = _evaluate_pair(sym)
        if signal:
            latest_signals[sym] = signal
        else:
            latest_signals.pop(sym, None)
