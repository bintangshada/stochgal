import pandas as pd
import numpy as np
from ta.momentum import stoch

def calculate_stochastic(df: pd.DataFrame, k_period: int = 8, d_period: int = 3, smooth_k: int = 3) -> pd.DataFrame:
    stoch_k = stoch(df['high'], df['low'], df['close'], n=k_period, d_n=d_period)
    if smooth_k > 1:
        stoch_k = stoch_k.rolling(smooth_k).mean()
    stoch_d = stoch_k.rolling(d_period).mean()
    result = df.copy()
    result['stoch_k'] = stoch_k
    result['stoch_d'] = stoch_d
    return result

def point_of_control(df: pd.DataFrame, price_bin: float = 0.0001) -> float:
    min_price = df['low'].min()
    max_price = df['high'].max()
    bins = np.arange(min_price, max_price + price_bin, price_bin)
    hist, edges = np.histogram(df['close'], bins=bins, weights=df['tick_volume'])
    max_idx = np.argmax(hist)
    poc_price = (edges[max_idx] + edges[max_idx + 1]) / 2
    return poc_price

def nearest_support_resistance(df: pd.DataFrame, current_price: float) -> dict:
    recent = df.tail(20)
    r1 = recent['high'].max()
    s1 = recent['low'].min()
    if r1 <= current_price:
        r1 = None
    if s1 >= current_price:
        s1 = None
    return {"R1": r1, "S1": s1}
