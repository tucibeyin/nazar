"""Nazar API — FastAPI uygulama girişi."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from starlette.middleware.gzip import GZipMiddleware

from app.config import ALLOWED_ORIGINS, API_KEY, DEV_MODE, VERSION
from app.core.logger import configure_logging
from app.core.middleware import ApiKeyMiddleware, TimingMiddleware
from app.core.rate_limit import limiter
from app.database import init_db
from app.routers import esma, hatim, health, nazar, packages, prayer

configure_logging(dev_mode=DEV_MODE)


@asynccontextmanager
async def _lifespan(_app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Nazar API",
    version=VERSION,
    docs_url=None,
    redoc_url=None,
    lifespan=_lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Accept", "Content-Type", "X-API-Key"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(TimingMiddleware)
app.add_middleware(ApiKeyMiddleware, api_key=API_KEY)

app.include_router(health.router)
app.include_router(nazar.router)
app.include_router(esma.router)
app.include_router(prayer.router)
app.include_router(packages.router)
app.include_router(hatim.router)

# Prodüksiyonda nginx /media/ rotasını doğrudan karşılar.
# Geliştirme ortamında FastAPI servis eder.
_media_path = Path(__file__).parent / "media"
if _media_path.exists():
    app.mount("/media", StaticFiles(directory=str(_media_path), check_dir=False), name="media")
