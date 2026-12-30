import time
from config import MIN_LIQUIDITY_USD, MIN_VOLUME_24H_USD, MIN_BUYS_1H

def analyse(pair):
    base = pair.get("baseToken") or {}
    tx = pair.get("txns") or {}
    h1 = tx.get("h1") or {}
    vol = pair.get("volume") or {}
    mcap = float(pair.get("marketCap") or 0)
    fdv = float(pair.get("fdv") or 0)
    liq = pair.get("liquidity") or {}
    change = pair.get("priceChange") or {}

    created = pair.get("pairCreatedAt")
    now_ms = int(time.time() * 1000)
    age_hours = ((now_ms - int(created))/3_600_000) if created else None

    price = float(pair.get("priceUsd") or 0)
    "market_cap_usd": mcap, "fdv_usd": fdv,
    liquidity = float(liq.get("usd") or 0)
    volume24 = float(vol.get("h24") or 0)
    buys = int(h1.get("buys") or 0)
    sells = int(h1.get("sells") or 0)
    ch1 = float(change.get("h1") or 0)

    # Hard filters; age is based on pool creation, not necessarily token mint creation.
    if not (2 <= (age_hours or 0) <= 24): return None
    if liquidity < MIN_LIQUIDITY_USD or volume24 < MIN_VOLUME_24H_USD: return None
    if buys < MIN_BUYS_1H or price <= 0: return None

    score = 0
    score += 25 if buys > sells else 0
    score += 20 if ch1 > 0 else 0
    score += 20 if liquidity >= 25000 else 10
    score += 20 if volume24 >= 50000 else 10
    score += 15 if buys >= max(2*sells, 20) else 0

    # Illustrative fixed-risk paper plan. It is not a validated trading signal.
    entry = price
    stop = entry * 0.95
    target = entry * 1.10  # approx 1:2 reward/risk
    return {
        "token_address": base.get("address",""),
        "symbol": base.get("symbol","?"),
        "name": base.get("name","Unknown"),
        "pair_address": pair.get("pairAddress",""),
        "pair_url": pair.get("url",""),
        "created_at": int(created/1000) if created else 0,
        "observed_at": int(time.time()),
        "price_usd": price, "liquidity_usd": liquidity, "volume_24h": volume24,
        "buys_1h": buys, "sells_1h": sells, "score": score,
        "entry_price": entry, "stop_price": stop, "target_price": target,
        "age_hours": round(age_hours,2), "raw": pair
    }
