import logging
import tempfile
from pathlib import Path

from backend.app.core.config.bot_identity import BOT_NAME
from backend.app.models.schemas import NormalizedMessage
from backend.app.services import llm_service
from backend.app.services.pdf_service import extract_text_from_pdf, get_pdf_metadata

logger = logging.getLogger("elo.oraculo")


async def handle_message(message: NormalizedMessage) -> str:
    """
    Handle Oracle Mode flow (documents, media, etc).
    Now with PDF text extraction support!
    """
    user_text = message.text or ""
    
    # Check if this is a PDF file
    is_pdf = False
    if message.type == "file" and message.mime_type:
        is_pdf = "pdf" in message.mime_type.lower()
    elif message.media_url:
        is_pdf = message.media_url.lower().endswith('.pdf')
    
    # If it's a PDF and we have the bytes, extract the text
    if is_pdf and message.media_bytes:
        try:
            logger.info(f"📄 Processing PDF for user {message.user_id}")
            
            # Save PDF to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(message.media_bytes)
                tmp_path = tmp.name
            
            try:
                # Extract text (limit to first 10 pages for hackathon demo)
                pdf_text = await extract_text_from_pdf(tmp_path, max_pages=10)
                
                # Get metadata
                metadata = await get_pdf_metadata(tmp_path)
                
                # Build context message for LLM
                pdf_context = (
                    f"📄 **PDF Recebido**\n"
                    f"Título: {metadata['title']}\n"
                    f"Páginas: {metadata['pages']}\n\n"
                    f"**Conteúdo Extraído:**\n{pdf_text[:4000]}"  # Limit to 4000 chars
                )
                
                # Add to user text
                if user_text:
                    user_text = f"{user_text}\n\n{pdf_context}"
                else:
                    user_text = f"Por favor, analise este documento PDF e me explique o que ele diz de forma simples:\n\n{pdf_context}"
                
                logger.info(f"✅ PDF extracted: {len(pdf_text)} chars, {metadata['pages']} pages")
                
            finally:
                # Clean up temp file
                try:
                    Path(tmp_path).unlink()
                except Exception:
                    pass
                    
        except Exception as e:
            logger.error(f"❌ Failed to extract PDF: {e}", exc_info=True)
            user_text = (
                f"{user_text}\n\n"
                f"[Recebi um PDF mas tive dificuldade para ler. "
                f"Pode ser um PDF escaneado (imagem) ou protegido. "
                f"Se possível, me envie o texto diretamente ou tire uma foto das páginas.]"
            )
    
    return await llm_service.answer_user_question(
        user_text, 
        context=message, 
        flow="oraculo", 
        bot_name=BOT_NAME
    )
