import os
from dotenv import load_dotenv
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
SCAN_INTERVAL_SECONDS = int(os.getenv("SCAN_INTERVAL_SECONDS", "90"))
MIN_LIQUIDITY_USD = float(os.getenv("MIN_LIQUIDITY_USD", "10000"))
MIN_VOLUME_24H_USD = float(os.getenv("MIN_VOLUME_24H_USD", "15000"))
MIN_BUYS_1H = int(os.getenv("MIN_BUYS_1H", "10"))
MAX_TOKENS_PER_SCAN = int(os.getenv("MAX_TOKENS_PER_SCAN", "30"))
DATABASE_PATH = os.getenv("DATABASE_PATH", "meme_hunter.db")
