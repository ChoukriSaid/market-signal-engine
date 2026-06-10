import logging
import requests
from config import SOLSCAN_API_KEY

log = logging.getLogger(__name__)


def get_solscan_data(token_address):
    """
    Fetch holder count and top-10 concentration from Solscan.
    Returns None gracefully if API key is missing or request fails.
    Requires a paid Solscan Pro API key — set SOLSCAN_API_KEY in .env
    """
    if not SOLSCAN_API_KEY:
        return None

    headers = {"token": SOLSCAN_API_KEY}

    try:
        # Holders
        url = f"https://pro-api.solscan.io/v2.0/token/holders?address={token_address}&page=1&page_size=10"
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json().get("data", {})

        total_holders = data.get("total", 0)
        items = data.get("items", [])

        top10_pct = None
        if items:
            meta_url = f"https://pro-api.solscan.io/v2.0/token/meta?address={token_address}"
            sr = requests.get(meta_url, headers=headers, timeout=10)
            sr.raise_for_status()
            total_supply = float(sr.json().get("data", {}).get("supply", 0))
            if total_supply > 0:
                top10_amount = sum(float(h.get("amount", 0)) for h in items[:10])
                top10_pct = (top10_amount / total_supply) * 100

        return {"holder_count": total_holders, "top10_pct": top10_pct}

    except Exception as e:
        log.error(f"[Solscan] Error fetching data for {token_address}: {e}")
        return None
