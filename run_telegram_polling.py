import asyncio
import logging
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# Setup environment
from dotenv import load_dotenv
load_dotenv()

# Import internal logic
# We need to add the project root to python path if running as script
import sys
sys.path.append(os.getcwd())

from backend.app.routes.telegram_webhook import _dispatch_message, _normalize_telegram_message

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def handle_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming updates via polling."""
    if not update.message:
        return

    user_id = str(update.effective_user.id)
    chat_id = str(update.effective_chat.id)
    
    logger.info(f"Received message from {user_id}")

    try:
        # Normalize
        normalized_msg = await _normalize_telegram_message(update, user_id)
        
        if normalized_msg:
            # Dispatch
            await _dispatch_message(normalized_msg, chat_id)
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        await context.bot.send_message(chat_id=chat_id, text="Ocorreu um erro interno.")

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not found in .env")
        print("Please add it to your .env file.")
        return

    print("🚀 Starting Telegram Bot (Polling Mode)...")
    print("Press Ctrl+C to stop")

    application = ApplicationBuilder().token(token).build()

    # Handle all messages (Text, Audio, Photo, Document)
    # filters.ALL covers everything
    application.add_handler(MessageHandler(filters.ALL, handle_update))

    application.run_polling()

if __name__ == '__main__':
    main()
