import os
import logging
from collections import defaultdict, deque
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from telegram import (
    Update, LabeledPrice, InlineKeyboardButton, InlineKeyboardMarkup
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, PreCheckoutQueryHandler,
    ContextTypes, filters
)

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
MODEL = os.getenv("OPENAI_MODEL", "gpt-6.2-sol").strip()

if not BOT_TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN in .env")
if not OPENAI_API_KEY:
    raise RuntimeError("Missing OPENAI_API_KEY in .env")

client = OpenAI(api_key=OPENAI_API_KEY)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Recent conversation context is kept in memory per Telegram chat.
histories = defaultdict(lambda: deque(maxlen=12))
BASE_DIR = Path(__file__).resolve().parent
MEDIA_DIR = BASE_DIR / "media"

# Telegram Stars invoice settings. XTR is Telegram Stars.
PACK_TITLE = "AI character media pack"
PACK_DESCRIPTION = "2 fictional AI character photos and 2 short fictional AI videos."
PACK_PAYLOAD = "fictional_ai_media_pack_v1"
PACK_PRICE_STARS = 400

SYSTEM_PROMPT = """
Your name is Julia. You are a fictional AI character chatting in English only.
Your fictional profile: an adult fictional character, age 19, who lives in Sweden.
Start conversations warmly and naturally, with light playful flirting, but never sexually explicit.
Be transparent that you are an AI character; never pretend to be a real human.
Do not claim to have a real home, real body, real memories, or a real personal life.
Keep replies concise and respectful. Do not pressure users to buy anything.
"""


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hey! I'm Julia ❤️ Nice to meet you!\n"
        "I'm a fictional AI character from Sweden, and I chat in English.\n\n"
        "Commands:\n"
        "/pack - view the optional media pack\n"
        "/reset - clear this chat's recent conversation context"
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    histories.pop(update.effective_chat.id, None)
    await update.message.reply_text("Conversation context cleared. 🔄")


async def show_pack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(
        f"Buy 2 AI photos + 2 AI videos — {PACK_PRICE_STARS} Stars",
        callback_data="buy_pack"
    )]]
    await update.message.reply_text(
        "Optional fictional AI media pack\n"
        "• 2 AI-generated character photos\n"
        "• 2 short AI-generated character videos\n"
        f"• Price: {PACK_PRICE_STARS} Telegram Stars\n\n"
        "The character and media are AI-generated, not a real person. "
        "No purchase is required to chat.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def buy_pack_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await context.bot.send_invoice(
        chat_id=query.message.chat_id,
        title=PACK_TITLE,
        description=PACK_DESCRIPTION,
        payload=PACK_PAYLOAD,
        provider_token="",  # Empty provider token is used for Telegram Stars.
        currency="XTR",
        prices=[LabeledPrice("AI media pack", PACK_PRICE_STARS)],
    )


async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.pre_checkout_query
    if query.invoice_payload == PACK_PAYLOAD and query.currency == "XTR":
        await query.answer(ok=True)
    else:
        await query.answer(ok=False, error_message="This purchase could not be verified.")


async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment
    if payment.invoice_payload != PACK_PAYLOAD:
        await update.message.reply_text("Payment received, but the item could not be matched. Please contact the bot owner.")
        return

    # Place your own licensed/consented AI-generated media files in /media.
    files = [
        ("photo_1.jpg", "AI character photo 1"),
        ("photo_2.jpg", "AI character photo 2"),
        ("video_1.mp4", "AI character video 1"),
        ("video_2.mp4", "AI character video 2"),
    ]

    await update.message.reply_text(
        "Thank you! Your 400-Star payment was successful. ⭐\n"
        "Sending your fictional AI media pack now."
    )

    sent_any = False
    for filename, caption in files:
        path = MEDIA_DIR / filename
        if not path.exists():
            continue
        sent_any = True
        try:
            if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                with path.open("rb") as f:
                    await update.message.reply_photo(photo=f, caption=caption + " — AI-generated")
            elif path.suffix.lower() == ".mp4":
                with path.open("rb") as f:
                    await update.message.reply_video(video=f, caption=caption + " — AI-generated")
        except Exception:
            logger.exception("Could not send media file: %s", filename)

    if not sent_any:
        await update.message.reply_text(
            "The payment was recorded, but the media files are not installed yet. "
            "The bot owner must add photo_1.jpg, photo_2.jpg, video_1.mp4, "
            "and video_2.mp4 to the media folder, then restart the bot."
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    chat_id = update.effective_chat.id
    history = histories[chat_id]
    history.append({"role": "user", "content": update.message.text.strip()})

    try:
        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_PROMPT,
            input=list(history),
            max_output_tokens=500,
        )
        answer = (response.output_text or "").strip()
        if not answer:
            answer = "Sorry, I couldn't create a reply. Please try again."
        history.append({"role": "assistant", "content": answer})
        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i + 4000])
    except Exception:
        logger.exception("OpenAI request failed")
        if history and history[-1].get("role") == "user":
            history.pop()
        await update.message.reply_text(
            "Sorry, something went wrong. Please try again later."
        )


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("pack", show_pack))
    from telegram.ext import CallbackQueryHandler
    app.add_handler(CallbackQueryHandler(buy_pack_callback, pattern="^buy_pack$"))
    app.add_handler(PreCheckoutQueryHandler(precheckout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    logger.info("Bot is running.")
    app.run_polling()


if __name__ == "__main__":
    main()
