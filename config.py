import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_TOKEN   = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Solscan
SOLSCAN_API_KEY  = os.getenv("SOLSCAN_API_KEY")

# Bot behaviour
CHECK_INTERVAL   = int(os.getenv("CHECK_INTERVAL", 61))
DEBUG_FILTERS    = os.getenv("DEBUG_FILTERS", "true").lower() == "true"

# Filters
MIN_LIQUIDITY        = float(os.getenv("MIN_LIQUIDITY", 20_000))
MAX_LIQUIDITY        = float(os.getenv("MAX_LIQUIDITY", 500_000))
MIN_VOLUME_1H        = float(os.getenv("MIN_VOLUME_1H", 20_000))
MIN_VOL_LIQ_RATIO   = float(os.getenv("MIN_VOL_LIQ_RATIO", 0.3))
MIN_PRICE_CHANGE_1H  = float(os.getenv("MIN_PRICE_CHANGE_1H", 20))
MIN_AGE_HOURS        = float(os.getenv("MIN_AGE_HOURS", 1))
MAX_AGE_HOURS        = float(os.getenv("MAX_AGE_HOURS", 72))
MIN_BUY_SELL_RATIO   = float(os.getenv("MIN_BUY_SELL_RATIO", 1.1))
MAX_TOP10_HOLDER_PCT = float(os.getenv("MAX_TOP10_HOLDER_PCT", 30))
MIN_HOLDER_COUNT     = int(os.getenv("MIN_HOLDER_COUNT", 100))
