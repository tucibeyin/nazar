"""Nazar API — merkezi yapılandırma. Tüm env var okumalar buradan yapılır."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

VERSION = "1.0.0"

RATE_LIMIT: str         = os.getenv("RATE_LIMIT", "30/minute")
PRAYER_RATE_LIMIT: str  = os.getenv("PRAYER_RATE_LIMIT", "10/minute")
HALKA_RATE_LIMIT: str   = os.getenv("HALKA_RATE_LIMIT", "20/minute")
API_KEY: str            = os.getenv("API_KEY", "")
DEV_MODE: bool          = os.getenv("DEV_MODE", "").lower() in ("1", "true", "yes")
ALADHAN_URL: str        = "https://api.aladhan.com/v1/timings"

ALLOWED_ORIGINS: list[str] = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "https://nazar.tucibeyin.com").split(",")
    if o.strip()
]
