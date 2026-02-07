import os
from google import genai

def get_key():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        try:
            env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "API keys", ".env")
            if os.path.exists(env_path):
                with open(env_path, "r") as f:
                    for line in f:
                        if line.startswith("GEMINI_API_KEY="):
                            return line.strip().split("=", 1)[1]
        except Exception:
            pass
    return api_key

client = genai.Client(api_key=get_key())
try:
    models = client.models.list()
    print("Available models:")
    for m in models:
        print(m.name)
except Exception as e:
    print(f"Error: {e}")
