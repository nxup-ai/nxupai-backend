# app/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

