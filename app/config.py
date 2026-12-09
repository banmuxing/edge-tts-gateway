import os

APP_NAME = "Edge TTS Gateway"
VERSION = "3.0.0"
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "3978"))

DEFAULT_VOICE = os.getenv("DEFAULT_VOICE", "zh-CN-XiaoxiaoNeural")
DEFAULT_RATE = os.getenv("DEFAULT_RATE", "+0%")
DEFAULT_PITCH = os.getenv("DEFAULT_PITCH", "+0Hz")
DEFAULT_VOLUME = os.getenv("DEFAULT_VOLUME", "+0%")

VOICE_CACHE_FILE = os.getenv("VOICE_CACHE_FILE", "/app/data/voices.json")
VOICE_CACHE_EXPIRE = int(os.getenv("VOICE_CACHE_EXPIRE", "86400"))
API_KEY = os.getenv("API_KEY", "").strip()
ALLOW_ORIGINS = [x.strip() for x in os.getenv("ALLOW_ORIGINS", "*").split(",") if x.strip()]
MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", "5000"))
