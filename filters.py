import time
import logging
from config import (
    MIN_LIQUIDITY, MAX_LIQUIDITY, MIN_VOLUME_1H, MIN_VOL_LIQ_RATIO,
    MIN_PRICE_CHANGE_1H, MIN_AGE_HOURS, MAX_AGE_HOURS,
    MIN_BUY_SELL_RATIO, MAX_TOP10_HOLDER_PCT, MIN_HOLDER_COUNT
)

log = logging.getLogger(__name__)


def passes_dex_filters(pair, debug=False):
    try:
        pair_created_at = pair.get("pairCreatedAt")
        if not pair_created_at:
            if debug: log.debug("    x No pairCreatedAt")
            return False

        age_hours       = (time.time() * 1000 - pair_created_at) / 3_600_000
        liquidity       = pair.get("liquidity", {}).get("usd", 0)
        volume_1h       = pair.get("volume", {}).get("h1", 0)
        price_change_1h = pair.get("priceChange", {}).get("h1", 0)
        buys_1h         = pair.get("txns", {}).get("h1", {}).get("buys", 0)
        sells_1h        = pair.get("txns", {}).get("h1", {}).get("sells", 1)
        vol_liq_ratio   = volume_1h / liquidity if liquidity > 0 else 0
        buy_sell_ratio  = buys_1h / sells_1h if sells_1h > 0 else 0
        symbol          = pair.get("baseToken", {}).get("symbol", "???")

        if debug:
            log.debug(
                f"    {symbol} | age={age_hours:.1f}h liq=${liquidity:,.0f} "
                f"vol1h=${volume_1h:,.0f} chg={price_change_1h:.1f}% "
                f"b/s={buy_sell_ratio:.1f}x v/l={vol_liq_ratio:.2f}"
            )

        checks = [
            (MIN_AGE_HOURS <= age_hours <= MAX_AGE_HOURS,    f"Age {age_hours:.1f}h out of range"),
            (MIN_LIQUIDITY <= liquidity <= MAX_LIQUIDITY,    f"Liquidity ${liquidity:,.0f} out of range"),
            (volume_1h >= MIN_VOLUME_1H,                     f"Volume ${volume_1h:,.0f} too low"),
            (vol_liq_ratio >= MIN_VOL_LIQ_RATIO,             f"Vol/Liq {vol_liq_ratio:.2f} too low"),
            (price_change_1h >= MIN_PRICE_CHANGE_1H,         f"Price change {price_change_1h:.1f}% too low"),
            (buy_sell_ratio >= MIN_BUY_SELL_RATIO,           f"Buy/sell {buy_sell_ratio:.1f}x too low"),
        ]

        for passed, reason in checks:
            if not passed:
                if debug: log.debug(f"    x {reason}")
                return False

        return True

    except Exception as e:
        log.error(f"[Filter] DEX filter error: {e}")
        return False


def passes_solscan_filters(solscan_data, debug=False):
    if solscan_data is None:
        log.info("[Filter] No on-chain data — skipping on-chain check")
        return True

    holder_count = solscan_data.get("holder_count", 0)
    top10_pct    = solscan_data.get("top10_pct")

    if debug:
        top10_str = f"{top10_pct:.1f}%" if top10_pct else "?"
        log.debug(f"    Solscan | holders={holder_count} top10={top10_str}")

    if holder_count < MIN_HOLDER_COUNT:
        if debug: log.debug(f"    x Only {holder_count} holders")
        return False

    if top10_pct is not None and top10_pct > MAX_TOP10_HOLDER_PCT:
        if debug: log.debug(f"    x Top 10 hold {top10_pct:.1f}% — too concentrated")
        return False

    return True
