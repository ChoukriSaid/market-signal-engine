import logging
from telegram import Bot
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

log = logging.getLogger(__name__)


def format_alert(pair, solscan_data, score):
    name       = pair.get("baseToken", {}).get("name", "Unknown")
    symbol     = pair.get("baseToken", {}).get("symbol", "???")
    address    = pair.get("baseToken", {}).get("address", "")
    price      = pair.get("priceUsd", "?")
    liquidity  = pair.get("liquidity", {}).get("usd", 0)
    volume_1h  = pair.get("volume", {}).get("h1", 0)
    change_1h  = pair.get("priceChange", {}).get("h1", 0)
    change_6h  = pair.get("priceChange", {}).get("h6", 0)
    change_24h = pair.get("priceChange", {}).get("h24", 0)
    buys_1h    = pair.get("txns", {}).get("h1", {}).get("buys", 0)
    sells_1h   = pair.get("txns", {}).get("h1", {}).get("sells", 0)
    fdv        = pair.get("fdv", 0)
    vol_liq    = (volume_1h / liquidity * 100) if liquidity > 0 else 0

    holder_count = solscan_data.get("holder_count", "?") if solscan_data else "?"
    top10_str    = f"{solscan_data['top10_pct']:.1f}%" if solscan_data and solscan_data.get("top10_pct") else "?"

    conviction = f"[{'#' * score}{'.' * (8 - score)}] {score}/8"

    def fmt_change(val):
        return f"{'+' if val > 0 else ''}{val:.1f}%"

    return (
        f"SIGNAL — {name} (${symbol})\n"
        f"{'─' * 30}\n"
        f"Price:      ${price}\n"
        f"FDV:        ${fdv:,.0f}\n"
        f"Liquidity:  ${liquidity:,.0f}\n"
        f"Volume 1h:  ${volume_1h:,.0f}\n"
        f"Vol/Liq:    {vol_liq:.0f}%\n"
        f"{'─' * 30}\n"
        f"Price change\n"
        f"  1h:  {fmt_change(change_1h)}\n"
        f"  6h:  {fmt_change(change_6h)}\n"
        f"  24h: {fmt_change(change_24h)}\n"
        f"{'─' * 30}\n"
        f"Buys / Sells (1h): {buys_1h} / {sells_1h}\n"
        f"Holders:           {holder_count}\n"
        f"Top 10 hold:       {top10_str}\n"
        f"{'─' * 30}\n"
        f"Conviction: {conviction}\n"
        f"{'─' * 30}\n"
        f"DEX:    https://dexscreener.com/solana/{address}\n"
        f"Chain:  https://solscan.io/token/{address}\n"
        f"Safety: https://rugcheck.xyz/tokens/{address}\n"
    )


async def send_alert(message):
    try:
        bot = Bot(token=TELEGRAM_TOKEN)
        await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
    except Exception as e:
        log.error(f"[Alerter] Failed to send Telegram message: {e}")
