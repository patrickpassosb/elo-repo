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
    
    # Check if this is a PDF or PPTX file
    is_pdf = False
    is_pptx = False
    
    if message.type == "file" and message.mime_type:
        mime = message.mime_type.lower()
        is_pdf = "pdf" in mime
        is_pptx = "presentation" in mime or "powerpoint" in mime or "pptx" in mime
    elif message.media_url:
        url = message.media_url.lower()
        is_pdf = url.endswith('.pdf')
        is_pptx = url.endswith('.pptx') or url.endswith('.ppt')
    
    # If it's a PDF/PPTX and we have the bytes, extract the text
    if (is_pdf or is_pptx) and message.media_bytes:
        try:
            file_type = "PDF" if is_pdf else "PPTX"
            suffix = ".pdf" if is_pdf else ".pptx"
            logger.info(f"📄 Processing {file_type} for user {message.user_id}")
            
            # Save to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(message.media_bytes)
                tmp_path = tmp.name
            
            try:
                # Extract text
                if is_pdf:
                    extracted_text = await extract_text_from_pdf(tmp_path, max_pages=10)
                    metadata = await get_pdf_metadata(tmp_path)
                    pages_info = f"Páginas: {metadata['pages']}"
                    title_info = f"Título: {metadata['title']}"
                else:
                    from backend.app.services.pdf_service import extract_text_from_pptx
                    extracted_text = await extract_text_from_pptx(tmp_path, max_slides=15)
                    pages_info = "Slides: (extraído)"
                    title_info = "Apresentação PowerPoint"
                
                # Build context message for LLM
                doc_context = (
                    f"📄 **{file_type} Recebido**\n"
                    f"{title_info}\n"
                    f"{pages_info}\n\n"
                    f"**Conteúdo Extraído:**\n{extracted_text[:6000]}"  # Limit chars
                )
                
                # Add to user text
                if user_text:
                    user_text = f"{user_text}\n\n{doc_context}"
                else:
                    user_text = f"Por favor, analise este documento {file_type} e me explique o que ele diz de forma simples:\n\n{doc_context}"
                
                logger.info(f"✅ {file_type} extracted: {len(extracted_text)} chars")
                
            finally:
                # Clean up temp file
                try:
                    Path(tmp_path).unlink()
                except Exception:
                    pass
                    
        except Exception as e:
            logger.error(f"❌ Failed to extract document: {e}", exc_info=True)
            user_text = (
                f"{user_text}\n\n"
                f"[Recebi um arquivo mas tive dificuldade para ler. "
                f"Pode ser um arquivo corrompido ou protegido.]"
            )
    
    return await llm_service.answer_user_question(
        user_text, 
        context=message, 
        flow="oraculo", 
        bot_name=BOT_NAME
    )
