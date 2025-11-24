"""Script de diagnóstico para verificar configuração do bot."""
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("DIAGNÓSTICO DO BOT ELO - CONFIGURAÇÃO")
print("=" * 60)

# Azure OpenAI
print("\n[AZURE OPENAI]")
azure_key = os.getenv("AZURE_OPENAI_API_KEY")
azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
azure_deployment = os.getenv("AZURE_DEPLOYMENT_NAME")
azure_version = os.getenv("AZURE_OPENAI_API_VERSION")

print(f"  API Key: {'✅ Configurada' if azure_key else '❌ NÃO configurada'}")
if azure_key:
    print(f"    (primeiros 10 chars: {azure_key[:10]}...)")
print(f"  Endpoint: {azure_endpoint or '❌ NÃO configurado'}")
print(f"  Deployment: {azure_deployment or '❌ NÃO configurado'}")
print(f"  API Version: {azure_version or '❌ NÃO configurada'}")

# OpenAI público
print("\n[OPENAI PÚBLICO]")
openai_key = os.getenv("OPENAI_API_KEY")
openai_base = os.getenv("OPENAI_API_BASE")
print(f"  API Key: {'✅ Configurada' if openai_key else '❌ NÃO configurada'}")
if openai_key:
    print(f"    (primeiros 10 chars: {openai_key[:10]}...)")
print(f"  Base URL: {openai_base or 'Padrão (https://api.openai.com/v1)'}")

# Providers
print("\n[PROVIDERS ATIVOS]")
llm_provider = os.getenv("LLM_PROVIDER", "azure")
tts_provider = os.getenv("TTS_PROVIDER", "azure")
stt_provider = os.getenv("STT_PROVIDER", "azure")

print(f"  LLM Provider: {llm_provider.upper()}")
print(f"  TTS Provider: {tts_provider.upper()}")
print(f"  STT Provider: {stt_provider.upper()}")

# Modelos
print("\n[MODELOS]")
llm_model = os.getenv("LLM_MODEL_NAME", "gpt-5-mini")
print(f"  LLM Model: {llm_model}")

# Telegram
print("\n[TELEGRAM]")
telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
print(f"  Bot Token: {'✅ Configurado' if telegram_token else '❌ NÃO configurado'}")
if telegram_token:
    print(f"    (primeiros 10 chars: {telegram_token[:10]}...)")

# Resumo
print("\n" + "=" * 60)
print("RESUMO")
print("=" * 60)

if llm_provider == "azure":
    if azure_key and azure_endpoint:
        print("✅ Bot configurado para usar AZURE OPENAI")
        print(f"   Endpoint: {azure_endpoint}")
        print(f"   Deployment: {azure_deployment}")
    else:
        print("⚠️  Bot configurado para AZURE mas credenciais incompletas!")
        if not azure_key:
            print("   ❌ Falta: AZURE_OPENAI_API_KEY")
        if not azure_endpoint:
            print("   ❌ Falta: AZURE_OPENAI_ENDPOINT")
else:
    if openai_key:
        print("✅ Bot configurado para usar OPENAI PÚBLICO")
    else:
        print("⚠️  Bot configurado para OPENAI mas falta API KEY!")

if not telegram_token:
    print("⚠️  TELEGRAM_BOT_TOKEN não configurado!")

print("=" * 60)
