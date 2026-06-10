import time
import logging
import requests

log = logging.getLogger(__name__)

SOURCES = [
    "https://api.dexscreener.com/token-boosts/latest/v1",
    "https://api.dexscreener.com/token-profiles/latest/v1",
]

def _get_with_retry(url, retries=3, backoff=5, timeout=10):
    """GET request with exponential backoff on failure."""
    for attempt in range(retries):
        try:
            r = requests.get(url, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except requests.exceptions.HTTPError as e:
            if r.status_code == 429:
                wait = backoff * (2 ** attempt)
                log.warning(f"Rate limited by {url}. Waiting {wait}s...")
                time.sleep(wait)
            else:
                log.error(f"HTTP error {r.status_code} for {url}: {e}")
                return None
        except Exception as e:
            log.error(f"Request failed ({attempt+1}/{retries}) for {url}: {e}")
            time.sleep(backoff)
    return None


def get_new_solana_tokens():
    for url in SOURCES:
        data = _get_with_retry(url)
        if not data:
            continue
        tokens = [t for t in data if t.get("chainId") == "solana"]
        if tokens:
            log.info(f"  Source: {url.split('/')[-2]} -> {len(tokens)} tokens")
            return tokens
    return []


def get_token_details(token_address):
    url = f"https://api.dexscreener.com/latest/dex/tokens/{token_address}"
    data = _get_with_retry(url)
    if not data:
        return None
    pairs = data.get("pairs", [])
    if not pairs:
        return None
    return max(pairs, key=lambda p: p.get("liquidity", {}).get("usd", 0))
