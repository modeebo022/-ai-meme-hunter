import requests, time
BASE = "https://api.dexscreener.com"

def latest_profiles():
    r = requests.get(f"{BASE}/token-profiles/latest/v1", timeout=20)
    r.raise_for_status()
    data = r.json()
    return [x for x in data if x.get("chainId") == "solana"]

def token_pairs(address):
    r = requests.get(f"{BASE}/token-pairs/v1/solana/{address}", timeout=20)
    if r.status_code == 404: return []
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else []

def fetch_candidate_pairs(max_tokens=30):
    profiles = latest_profiles()[:max_tokens]
    found = []
    for item in profiles:
        address = item.get("tokenAddress")
        if not address: continue
        try:
            pairs = token_pairs(address)
            if pairs:
                # Prefer the pool with greatest reported USD liquidity.
                pairs.sort(key=lambda p: float((p.get("liquidity") or {}).get("usd") or 0), reverse=True)
                found.append(pairs[0])
            time.sleep(0.15)
        except requests.RequestException:
            continue
    return found
    def fetch_pair_price(pair_address):
        if not pair_address:
                return None

        try:
                url = f"{BASE}/latest/dex/pairs/solana/{pair_address}"
                r = requests.get(url, timeout=20)
                r.raise_for_status()
                pairs = r.json().get("pairs") or []

                if not pairs:
                        return None

                price = pairs[0].get("priceUsd")
                return float(price) if price else None

        except (requests.RequestException, ValueError):
                return None
