import structlog
from fastapi import APIRouter, HTTPException, Request, Response
from slowapi.util import get_remote_address

from app.config import RATE_LIMIT
from app.core.rate_limit import limiter
from app.data import AYETLER
from app.schemas.schemas import AyetResponse, HatimAyetResponse

router = APIRouter()
log = structlog.get_logger()


@router.get("/api/v1/nazar/{hash_sayisi}", response_model=AyetResponse, tags=["nazar"])
@limiter.limit(RATE_LIMIT)
async def get_ayet(request: Request, response: Response, hash_sayisi: int) -> AyetResponse:
    if hash_sayisi < 0:
        raise HTTPException(status_code=422, detail="Hash negatif olamaz.")
    if not AYETLER:
        raise HTTPException(status_code=503, detail="Ayet veritabanı boş.")
    secilen_index = hash_sayisi % len(AYETLER)
    raw = AYETLER[secilen_index]
    response.headers["Cache-Control"] = "public, max-age=86400, immutable"
    log.info("ayet_served", index=secilen_index, remote=get_remote_address(request))
    return AyetResponse.from_raw(raw)


@router.get("/api/v1/hatim/{index}", response_model=HatimAyetResponse, tags=["hatim"])
@limiter.limit(RATE_LIMIT)
async def get_hatim_ayet(request: Request, response: Response, index: int) -> HatimAyetResponse:
    if index < 0:
        raise HTTPException(status_code=422, detail="Index negatif olamaz.")
    if not AYETLER:
        raise HTTPException(status_code=503, detail="Ayet veritabanı boş.")
    actual = index % len(AYETLER)
    raw = AYETLER[actual]
    response.headers["Cache-Control"] = "public, max-age=86400, immutable"
    log.info("hatim_ayet_served", index=actual, remote=get_remote_address(request))
    return HatimAyetResponse.from_raw(raw, index=actual, total=len(AYETLER))
