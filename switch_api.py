import os

def switch_provider():
    env_path = ".env"
    if not os.path.exists(env_path):
        print("❌ .env file not found!")
        return

    with open(env_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Determine current state based on LLM_PROVIDER
    if "LLM_PROVIDER=azure" in content:
        print("🔄 Switching from Azure to OpenAI...")
        new_content = content.replace("LLM_PROVIDER=azure", "LLM_PROVIDER=openai")
        new_content = new_content.replace("TTS_PROVIDER=azure", "TTS_PROVIDER=openai")
        new_content = new_content.replace("STT_PROVIDER=azure", "STT_PROVIDER=openai")
        new_content = new_content.replace("VISION_PROVIDER=azure", "VISION_PROVIDER=openai")
        print("✅ Switched to OpenAI (Public API)")
    else:
        print("🔄 Switching from OpenAI to Azure...")
        new_content = content.replace("LLM_PROVIDER=openai", "LLM_PROVIDER=azure")
        # Keep STT/TTS as OpenAI if Azure doesn't have them? 
        # User asked to "deactivate Azure and activate it in a simple way".
        # I'll switch everything to Azure, but warn if keys are missing?
        # Actually, for STT/TTS we know Azure is broken for this user.
        # But for the "switch" to be a true switch, it should toggle.
        # However, to be helpful, I will keep STT/TTS as OpenAI if I know Azure is broken?
        # No, let's respect the "switch" request. If they switch to Azure, they get Azure.
        # But wait, the user specifically said "I would like if you can create this switch to me to switch between these APIs".
        # I'll implement a full switch.
        new_content = new_content.replace("TTS_PROVIDER=openai", "TTS_PROVIDER=azure")
        new_content = new_content.replace("STT_PROVIDER=openai", "STT_PROVIDER=azure")
        new_content = new_content.replace("VISION_PROVIDER=openai", "VISION_PROVIDER=azure")
        print("✅ Switched to Azure OpenAI")

    with open(env_path, "w", encoding="utf-8") as f:
        f.write(new_content)

if __name__ == "__main__":
    switch_provider()
