import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

def send_signal(s):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID: return
    text = (
        f"🧪 PAPER SIGNAL — {s['symbol']} ({s['name']})\\n"
        f"Score: {s['score']}/100 | Pool age: {s['age_hours']}h\\n"
        f"Entry: ${s['entry_price']:.10g}\\n"
        f"Stop: ${s['stop_price']:.10g}\\n"
        f"Target: ${s['target_price']:.10g}\\n"
        f"Liquidity: ${s['liquidity_usd']:,.0f} | 24h vol: ${s['volume_24h']:,.0f}\\n"
        f"1h buys/sells: {s['buys_1h']}/{s['sells_1h']}\\n"
        f"Security: UNVERIFIED — do not treat this as safe.\\n"
        f"{s['pair_url']}"
    )
    requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                  json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=15).raise_for_status()
