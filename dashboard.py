import streamlit as st
import pandas as pd
from storage import init_db, get_signals

st.set_page_config(page_title="AI Meme Hunter", layout="wide")

st.title("🐉 AI Meme Hunter")
st.caption("Solana scanner | Paper trading performance")

try:
    init_db()
    rows = get_signals(1000)

    if not rows:
        st.info("No signals recorded yet.")
        st.stop()

    df = pd.DataFrame(rows)

    wins = int((df["status"] == "TARGET_HIT").sum())
    losses = int((df["status"] == "STOPPED").sum())
    opened = int((df["status"] == "OPEN").sum())

    closed = wins + losses

    win_rate = (wins / closed * 100) if closed else 0

    a, b, c, d, e = st.columns(5)

    a.metric("Total Signals", len(df))
    b.metric("Wins", wins)
    c.metric("Losses", losses)
    d.metric("Open Trades", opened)

    e.metric(
        "Observed Win Rate",
        f"{win_rate:.1f}%" if closed else "Not enough data"
    )

    st.subheader("Trading History")

    view = df[
        [
            "observed_at",
            "symbol",
            "score",
            "entry_price",
            "stop_price",
            "target_price",
            "status",
            "outcome_pct"
        ]
    ].copy()

    view["observed_at"] = pd.to_datetime(
        view["observed_at"], unit="s"
    )

    st.dataframe(
        view,
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Paper-trading results only. Win rate is not proof "
        "of future profitability. Fees and slippage are not included."
    )

except Exception as e:
    st.error(f"Dashboard error: {e}")
