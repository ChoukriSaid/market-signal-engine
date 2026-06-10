def compute_score(pair, solscan_data):
    """
    Conviction score out of 8.
    Each criterion adds 1 or 2 points based on signal strength.
    """
    score = 0

    liquidity   = pair.get("liquidity", {}).get("usd", 0)
    volume_1h   = pair.get("volume", {}).get("h1", 0)
    change_1h   = pair.get("priceChange", {}).get("h1", 0)
    buys_1h     = pair.get("txns", {}).get("h1", {}).get("buys", 0)
    sells_1h    = pair.get("txns", {}).get("h1", {}).get("sells", 1)
    vol_liq_pct = (volume_1h / liquidity * 100) if liquidity > 0 else 0

    # Price momentum
    if change_1h > 50:   score += 2
    elif change_1h > 20: score += 1

    # Buy pressure
    if buys_1h > sells_1h * 1.5:   score += 2
    elif buys_1h > sells_1h * 1.2: score += 1

    # Volume intensity
    if vol_liq_pct > 80:   score += 2
    elif vol_liq_pct > 50: score += 1

    # On-chain distribution (if available)
    if solscan_data:
        holder_count = solscan_data.get("holder_count", 0)
        top10_pct    = solscan_data.get("top10_pct")

        if holder_count > 500:   score += 2
        elif holder_count > 200: score += 1

        if top10_pct is not None and top10_pct < 20:
            score += 1

    return min(score, 8)
