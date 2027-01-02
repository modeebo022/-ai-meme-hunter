import requests

RUGCHECK_URL = "https://api.rugcheck.xyz/v1"


def check_token_security(token_address):
    if not token_address:
        return {
            "available": False,
            "safe": False,
            "reason": "Missing token address"
        }

    try:
        url = f"{RUGCHECK_URL}/tokens/{token_address}/report"

        response = requests.get(url, timeout=20)
        response.raise_for_status()

        data = response.json()

        token = data.get("token") or {}
        risks = data.get("risks") or []
        holders = data.get("topHolders") or []

        mint_authority = token.get("mintAuthority")
        freeze_authority = token.get("freezeAuthority")

        score = float(data.get("score_normalised") or 0)

        top10 = sum(
            float(holder.get("pct") or 0)
            for holder in holders[:10]
        )

        danger_risks = [
            risk.get("name")
            for risk in risks
            if str(risk.get("level", "")).lower() == "danger"
        ]

        warnings = []

        if mint_authority:
            warnings.append("Mint authority active")

        if freeze_authority:
            warnings.append("Freeze authority active")

        if top10 >= 50:
            warnings.append("Top 10 holders own 50% or more")

        if score > 40:
            warnings.append("High RugCheck risk score")

        if danger_risks:
            warnings.extend(danger_risks)

        safe = len(warnings) == 0

        return {
            "available": True,
            "safe": safe,
            "risk_score": score,
            "top10_holder_pct": round(top10, 2),
            "mint_authority": mint_authority,
            "freeze_authority": freeze_authority,
            "warnings": warnings
        }

    except (requests.RequestException, ValueError, TypeError):
        return {
            "available": False,
            "safe": False,
            "reason": "Security check unavailable"
        }
