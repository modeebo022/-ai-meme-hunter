import time, logging
from config import SCAN_INTERVAL_SECONDS, MAX_TOKENS_PER_SCAN
from market import fetch_candidate_pairs, fetch_pair_price
from strategy import analyse
from storage import init_db, add_signal, update_open_outcomes, get_signals
from telegram_alerts import send_signal

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def run_once():
    pairs = fetch_candidate_pairs(MAX_TOKENS_PER_SCAN)
    current = {}
    for pair in pairs:
        s = analyse(pair)
        if not s: continue
        current[s["token_address"]] = s["price_usd"]
        add_signal(s)
        if s["score"] >= 60:
            try: send_signal(s)
            except Exception as e: logging.warning("Telegram alert failed: %s", e)
        logging.info("%s score=%s", s["symbol"], s["score"])
    open_signals = [
    s for s in get_signals(1000)
    if str(s.get("status", "")).upper() == "OPEN"
    ]

    open_prices = {}

    for signal in open_signals:
        price = fetch_pair_price(signal.get("pair_address"))

        if price is not None:
            open_prices[signal["token_address"]] = price

    update_open_outcomes(open_prices)

if __name__ == "__main__":
    init_db()
    logging.info("AI Meme Hunter scanner running in PAPER mode. No wallet execution.")
    while True:
        try: run_once()
        except Exception: logging.exception("Scan failed")
        time.sleep(SCAN_INTERVAL_SECONDS)
