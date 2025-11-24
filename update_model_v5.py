import os

def update_env_model():
    env_path = ".env"
    if not os.path.exists(env_path):
        print("❌ .env file not found!")
        return

    with open(env_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    new_lines = []
    model_updated = False
    for line in lines:
        if line.startswith("LLM_MODEL_NAME="):
            new_lines.append("LLM_MODEL_NAME=gpt-5-mini\n")
            model_updated = True
        else:
            new_lines.append(line)
    
    if not model_updated:
        new_lines.append("LLM_MODEL_NAME=gpt-5-mini\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    
    print("✅ Updated LLM_MODEL_NAME to gpt-5-mini in .env")

if __name__ == "__main__":
    update_env_model()
