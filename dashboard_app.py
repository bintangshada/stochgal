import streamlit as st
import requests
import os
from datetime import datetime

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Forex Signal Dashboard", layout="wide")

st.title("🌐 Forex Signal Dashboard")
st.caption(f"Data source: {API_URL}")

def fetch_status():
    try:
        resp = requests.get(f"{API_URL}/status")
        return resp.json()
    except Exception as e:
        st.error(f"Unable to reach API: {e}")
        return None

def fetch_signals():
    try:
        resp = requests.get(f"{API_URL}/signals")
        return resp.json()
    except Exception as e:
        st.error(f"Unable to fetch signals: {e}")
        return {}

status = fetch_status()
if status:
    last_update = datetime.fromtimestamp(status.get("last_cache_update", 0))
    st.metric(label="API Health", value=status.get("status", "unknown"))
    st.metric(label="Last Cache Refresh", value=last_update.strftime("%Y-%m-%d %H:%M:%S"))
    st.metric(label="Active Signals", value=status.get("active_signals", 0))

signals = fetch_signals()
if signals:
    df = []
    for sym, sig in signals.items():
        df.append({
            "Pair": sym,
            "Position": sig["position"],
            "Entry": f"{sig['entry']:.5f}",
            "SL": f"{sig['sl']:.5f}",
            "TP": f"{sig['tp']:.5f}",
            "RRR": f"{sig['rrr']:.2f}",
        })
    import pandas as pd
    df = pd.DataFrame(df)
    st.subheader("Active Trade Signals")
    st.dataframe(df)
else:
    st.info("No active signals at the moment.")
