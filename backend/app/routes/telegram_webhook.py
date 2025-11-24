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
        try:
            file_obj = await (msg.voice or msg.audio).get_file()
            file_bytes = await file_obj.download_as_bytearray()
            
            # Save to temp file for STT
            import tempfile
            from backend.app.services.stt_service import transcribe_audio
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as tmp:
                tmp.write(file_bytes)
                tmp_path = tmp.name
            
            try:
                # Transcribe
                transcription = await transcribe_audio(tmp_path)
                logger.info(f"Audio transcribed: {transcription}")
                
                # Return as TEXT message so it can be routed to ELO/VOTOS
                return NormalizedMessage(
                    user_id=user_id,
                    type="text", # Treat as text for intent detection
                    text=transcription,
                    platform="telegram"
                )
            finally:
                # Cleanup
                try:
                    os.unlink(tmp_path)
                except:
                    pass
                    
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
            return NormalizedMessage(
                user_id=user_id,
                type="text",
                text="[Erro ao processar áudio]",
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
        mime_type = msg.document.mime_type or ""
        file_name = msg.document.file_name or ""
        
        # Check for PDF by mime type OR extension
        if "pdf" in mime_type.lower() or file_name.lower().endswith(".pdf"):
            file_obj = await msg.document.get_file()
            file_bytes = await file_obj.download_as_bytearray()
            
            return NormalizedMessage(
                user_id=user_id,
                type="file",
                media_bytes=bytes(file_bytes),
                mime_type="application/pdf", # Force correct mime type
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

    # Detect if user wants audio
    response_mode = "auto"
    user_text = message.text.lower() if message.text else ""
    if any(k in user_text for k in ["áudio", "audio", "voz", "falar", "falando", "ouvir"]):
        response_mode = "texto+audio"
        logger.info(f"User asked for audio (detected keywords). Setting mode={response_mode}")

    # Send response back to Telegram
    await send_response(
        to=chat_id,  # Use chat_id for Telegram response
        text=response_text,
        mode=response_mode,
        platform="telegram",
    )
