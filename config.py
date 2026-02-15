import os
from dotenv import load_dotenv

load_dotenv()  # Загрузка из .env в os.environ

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN not found in .env")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in .env")
