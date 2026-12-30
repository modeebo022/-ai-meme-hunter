import streamlit as st
import pandas as pd
from storage import init_db, get_signals

st.set_page_config(page_title="AI Meme Hunter", layout="wide")
init_db()
st.title("🐉 AI Meme Hunter")
st.caption("Solana scanner • Paper trading only • Security status is unverified")
rows = get_signals(1000)
if not rows:
    st.info("No signals yet. Start scanner.py in another terminal.")
    st.stop()

df = pd.DataFrame(rows)
a,b,c,d = st.columns(4)
a.metric("Signals", len(df))
closed = df[df["status"].isin(["STOPPED","TARGET_HIT"])]
wins = int((closed["status"] == "TARGET_HIT").sum())
losses = int((closed["status"] == "STOPPED").sum())
wr = (wins/(wins+losses)*100) if wins+losses else 0
b.metric("Closed trades", wins+losses)
c.metric("Observed win rate", f"{wr:.1f}%" if wins+losses else "Not enough data")
d.metric("Open paper signals", int((df["status"]=="OPEN").sum()))

st.subheader("Latest signals")
view = df[["observed_at","symbol","score","price_usd","liquidity_usd","volume_24h",
           "buys_1h","sells_1h","status","outcome_pct","pair_url"]].copy()
view["observed_at"] = pd.to_datetime(view["observed_at"], unit="s")
st.dataframe(view, use_container_width=True, hide_index=True)
st.warning("Win rate is meaningful only after enough closed trades and realistic fees/slippage. "
           "Repeated scans of the same market conditions are not independent trades.")
