import asyncio
import logging

from fetcher import get_new_solana_tokens, get_token_details
from scorer import compute_score
from filters import passes_dex_filters, passes_solscan_filters
from alerter import send_alert, format_alert
from onchain import get_solscan_data
from state import load_alerted, save_alerted
from config import CHECK_INTERVAL, DEBUG_FILTERS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)


async def main():
    log.info("=" * 50)
    log.info("  Real-Time Market Signal Engine v2")
    log.info("=" * 50)

    alerted_tokens = load_alerted()
    log.info(f"  Loaded {len(alerted_tokens)} previously alerted tokens")

    while True:
        log.info(f"Scanning... ({len(alerted_tokens)} tokens already alerted)")
        tokens = get_new_solana_tokens()
        passed_dex = 0
        alerts_sent = 0

        for token in tokens:
            address = token.get("tokenAddress")
            if not address or address in alerted_tokens:
                continue

            pair = get_token_details(address)
            if not pair:
                continue

            if not passes_dex_filters(pair, debug=DEBUG_FILTERS):
                continue

            passed_dex += 1
            symbol = pair.get("baseToken", {}).get("symbol", address)
            log.info(f"  PASSED DEX filters: {symbol}")

            # On-chain check (requires paid Solscan API key — see .env.example)
            solscan_data = get_solscan_data(address)
            if not passes_solscan_filters(solscan_data, debug=DEBUG_FILTERS):
                log.info(f"  FAILED on-chain filters: {symbol}")
                continue

            score = compute_score(pair, solscan_data)
            message = format_alert(pair, solscan_data, score)

            await send_alert(message)
            alerted_tokens.add(address)
            save_alerted(alerted_tokens)

            alerts_sent += 1
            log.info(f"  ALERT SENT: {symbol} | score={score}/8")

        log.info(f"  Cycle done — DEX passed: {passed_dex} | Alerts sent: {alerts_sent}")
        await asyncio.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
