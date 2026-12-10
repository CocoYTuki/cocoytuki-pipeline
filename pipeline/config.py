"""Central configuration. Everything sensitive comes from environment variables (GitHub Secrets)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
STATE = ROOT / "state"
ASSETS = ROOT / "assets"

# --- Secrets -------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")          # research (read-only)
YT_CLIENT_ID = os.getenv("YT_CLIENT_ID", "")                # upload (OAuth)
YT_CLIENT_SECRET = os.getenv("YT_CLIENT_SECRET", "")
YT_REFRESH_TOKEN = os.getenv("YT_REFRESH_TOKEN", "")

# --- Models (override without touching code) ------------------------------
TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-2.5-flash")
IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
TTS_MODEL = os.getenv("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
TTS_VOICE = os.getenv("GEMINI_TTS_VOICE", "Puck")

# --- Channel ---------------------------------------------------------------
CHANNEL_NAME = "Coco y Tuki"
LANGUAGE = "es"
CATEGORY_ID = "10"          # Music
PRIVACY = os.getenv("UPLOAD_PRIVACY", "private")  # always private until you approve it
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"

WIDTH, HEIGHT, FPS = 1920, 1080, 30
MIN_SECONDS, MAX_SECONDS = 60, 300

CHARACTERS = (
    "Coco: a small, friendly brown cartoon monkey with big round eyes, a light tan face and belly, "
    "a long curly tail, always smiling. Tuki: a cheerful cartoon toucan with black feathers, a white "
    "chest, big blue-ringed eyes and a huge orange-yellow beak. Bright, soft 2D children's animation "
    "style, thick clean outlines, warm jungle colors, no text in the image."
)

SEARCH_QUERIES = [
    "canciones infantiles",
    "canciones para niños",
    "canciones infantiles animales",
    "canciones infantiles educativas",
    "canción de los colores para niños",
    "canción de los números para niños",
    "canciones infantiles para bailar",
    "rondas infantiles",
]

# Names/brands that must never appear (copyright / reused-content risk).
BLOCKED_TERMS = [
    "peppa", "paw patrol", "patrulla canina", "bluey", "cocomelon", "baby shark", "pinkfong",
    "disney", "pixar", "mickey", "minnie", "frozen", "elsa", "spiderman", "spider-man",
    "pokemon", "pokémon", "mario", "sonic", "barbie", "dora", "plim plim", "cantajuego",
    "reino infantil", "la vaca lola", "zenón", "zenon", "bob esponja", "toy story",
]

for d in (OUT, STATE, ASSETS):
    d.mkdir(parents=True, exist_ok=True)
