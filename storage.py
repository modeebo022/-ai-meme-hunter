import os
import requests

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

def headers():
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Supabase credentials are missing")

    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    }

def api_url():
    return f"{SUPABASE_URL}/rest/v1/signals"

def init_db():
    response = requests.get(
        api_url(),
        headers=headers(),
        params={"select": "id", "limit": "1"},
        timeout=20
    )
    response.raise_for_status()

def add_signal(s):
    data = {
        "token_address": s["token_address"],
        "symbol": s["symbol"],
        "name": s["name"],
        "pair_address": s["pair_address"],
        "pair_url": s["pair_url"],
        "created_at": s["created_at"],
        "observed_at": s["observed_at"],
        "price_usd": s["price_usd"],
        "liquidity_usd": s["liquidity_usd"],
        "volume_24h": s["volume_24h"],
        "buys_1h": s["buys_1h"],
        "sells_1h": s["sells_1h"],
        "score": s["score"],
        "entry_price": s["entry_price"],
        "stop_price": s["stop_price"],
        "target_price": s["target_price"],
        "raw_json": s.get("raw", {})
    }

    response = requests.post(
        api_url(),
        headers={
            **headers(),
            "Prefer": "resolution=ignore-duplicates,return=minimal"
        },
        params={
            "on_conflict": "token_address,pair_address,observed_at"
        },
        json=data,
        timeout=20
    )
    response.raise_for_status()

def get_signals(limit=500):
    response = requests.get(
        api_url(),
        headers=headers(),
        params={
            "select": "*",
            "order": "observed_at.desc",
            "limit": limit
        },
        timeout=20
    )
    response.raise_for_status()
    return response.json()

def update_open_outcomes(current_prices):
    response = requests.get(
        api_url(),
        headers=headers(),
        params={"status": "ilike.open", "select": "*"},
        timeout=20
    )
    response.raise_for_status()

    for row in response.json():
        price = current_prices.get(row["token_address"])

        if price is None:
            continue

        entry = row["entry_price"]

        if not entry:
            continue

        new_status = None

        if price <= row["stop_price"]:
            new_status = "STOPPED"
        elif price >= row["target_price"]:
            new_status = "TARGET_HIT"

        if new_status:
            requests.patch(
                api_url(),
                headers=headers(),
                params={"id": f"eq.{row['id']}"},
                json={
                    "status": new_status,
                    "outcome_pct": (price / entry - 1) * 100
                },
                timeout=20
            ).raise_for_status()
