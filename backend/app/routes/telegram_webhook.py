import logging
import os
from typing import Optional, Dict, Any
from fastapi import APIRouter, Request, HTTPException, Depends
from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

from backend.app.core.router.intents import detect_intent, Intent
from backend.app.core.flows.elo_flow import handle_message as handle_elo
from backend.app.core.flows.votos_flow import handle_message as handle_votos
from backend.app.core.flows.oraculo_flow import handle_message as handle_oraculo
from backend.app.services.response_service import send_response
from backend.app.models.schemas import NormalizedMessage

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize Bot
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
bot = Bot(token=TELEGRAM_TOKEN) if TELEGRAM_TOKEN else None

@router.post("/webhook/telegram")
async def telegram_webhook(request: Request):
    """
    Handle incoming Telegram updates.
    """
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set")
        raise HTTPException(status_code=500, detail="Telegram not configured")

    try:
        data = await request.json()
        update = Update.de_json(data, bot)
        
        if not update.message:
            return {"status": "ignored", "reason": "no_message"}

        # Extract user info
        user_id = str(update.effective_user.id)
        chat_id = str(update.effective_chat.id)
        
        # Normalize message
        normalized_msg = await _normalize_telegram_message(update, user_id)
        
        if not normalized_msg:
            return {"status": "ignored", "reason": "empty_message"}

        # Dispatch
        await _dispatch_message(normalized_msg, chat_id)
        
        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Error processing Telegram webhook: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

async def _normalize_telegram_message(update: Update, user_id: str) -> Optional[NormalizedMessage]:
    """
    Convert Telegram update to NormalizedMessage.
    """
    msg = update.message
    
    # 1. Text
    if msg.text:
        return NormalizedMessage(
            user_id=user_id,
            type="text",
            text=msg.text,
            platform="telegram"
        )
    
    # 2. Voice/Audio
    if msg.voice or msg.audio:
        file_obj = await (msg.voice or msg.audio).get_file()
        file_bytes = await file_obj.download_as_bytearray()
        
        return NormalizedMessage(
            user_id=user_id,
            type="audio",
            media_bytes=bytes(file_bytes),
            mime_type="audio/ogg", # Telegram uses OGG for voice
            platform="telegram"
        )
        
    # 3. Photo
    if msg.photo:
        # Get largest photo
        photo = msg.photo[-1]
        file_obj = await photo.get_file()
        file_bytes = await file_obj.download_as_bytearray()
        
        return NormalizedMessage(
            user_id=user_id,
            type="image",
            media_bytes=bytes(file_bytes),
            mime_type="image/jpeg",
            platform="telegram"
        )

    # 4. Document (PDF)
    if msg.document:
        mime_type = msg.document.mime_type
        if mime_type == "application/pdf":
            file_obj = await msg.document.get_file()
            file_bytes = await file_obj.download_as_bytearray()
            
            return NormalizedMessage(
                user_id=user_id,
                type="file",
                media_bytes=bytes(file_bytes),
                mime_type=mime_type,
                platform="telegram"
            )
            
    return None

async def _dispatch_message(message: NormalizedMessage, chat_id: str):
    """
    Route message to appropriate flow.
    """
    intent = detect_intent(message)
    logger.info(f"Telegram Intent: {intent} for user {message.user_id}")

    response_text = ""
    
    if intent == Intent.ELO:
        response_text = await handle_elo(message)
    elif intent == Intent.VOTOS:
        response_text = await handle_votos(message)
    elif intent == Intent.ORACULO:
        response_text = await handle_oraculo(message)
    else:
        response_text = "Desculpe, não entendi."

    # Send response back to Telegram
    await send_response(
        to=chat_id,  # Use chat_id for Telegram response
        text=response_text,
        platform="telegram",
    )
