import os
import sys
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# .env fayllarni yuklash (tekegram/.env va zaxira sifatida lokal ai antigravity/.env)
load_dotenv()

_BUNDLED_AI_DIR = os.path.join(BASE_DIR, "ai_antigravity")
_DESKTOP_AI_DIR = r"C:\Users\user\Desktop\ai antigravity"

_env_ai_dir = os.getenv("AI_ANTIGRAVITY_DIR", "").strip()
if _env_ai_dir and os.path.exists(os.path.join(_env_ai_dir, "app.py")):
    AI_ANTIGRAVITY_DIR = _env_ai_dir
elif os.path.exists(os.path.join(_BUNDLED_AI_DIR, "app.py")):
    AI_ANTIGRAVITY_DIR = _BUNDLED_AI_DIR
else:
    AI_ANTIGRAVITY_DIR = _DESKTOP_AI_DIR

for _env_candidate in (
    os.path.join(AI_ANTIGRAVITY_DIR, ".env"),
    os.path.join(_DESKTOP_AI_DIR, ".env"),
):
    if os.path.exists(_env_candidate):
        load_dotenv(_env_candidate, override=False)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
AI_ANTIGRAVITY_URL = os.getenv("AI_ANTIGRAVITY_URL", "http://127.0.0.1:2001").strip().rstrip("/")

if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
    print("\n" + "=" * 50)
    print("XATOLIK: BOT_TOKEN topilmadi yoki kiritilmadi!")
    print("Iltimos, .env faylini oching va Telegram @BotFather dan")
    print("olgan bot tokeningizni kiriting:")
    print("BOT_TOKEN=123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ")
    print("=" * 50 + "\n")
