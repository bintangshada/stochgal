from typing import Dict
import os
import logging
from telegram import Bot
from telegram.error import TelegramError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
    logger.warning("Telegram token or chat ID not set. Notifications will be disabled.")
    bot = None
else:
    bot = Bot(token=TELEGRAM_TOKEN)

def send_signal(signal: Dict) -> None:
    if not bot:
        logger.info("Telegram bot not configured; skipping send.")
        return
    try:
        message = (
            f"*Forex Signal*\n"
            f"Pair: `{signal['pair']}`\n"
            f"Position: *{signal['position']}*\n"
            f"Entry: `{signal['entry']:.5f}`\n"
            f"SL: `{signal['sl']:.5f}`\n"
            f"TP: `{signal['tp']:.5f}`\n"
            f"RRR: `{signal['rrr']:.2f}`"
        )
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message, parse_mode="MarkdownV2")
        logger.info(f"Sent Telegram signal for {signal['pair']} {signal['position']}")
    except TelegramError as e:
        logger.error(f"Failed to send Telegram message: {e}")
