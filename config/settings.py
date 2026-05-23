import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

# --- Core Settings ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from environment variables.")

HUGGING_KEY = os.getenv("HUGGING_KEY")
if not HUGGING_KEY:
    raise ValueError("HUGGING_KEY is missing from environment variables.")

# Switched to the lightning-fast, free Llama 3.3 70B versatile model via Groq
MODEL_NAME = "llama-3.3-70b-versatile"

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(exist_ok=True)
DB_PATH = str(DB_DIR / "healthcare.db")

# --- LLM Settings ---
MAX_TOKENS = 1024
TEMPERATURE = 0.2  # Low temperature for medical safety
