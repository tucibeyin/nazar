import asyncio
from datetime import date as _date

import httpx
import structlog
from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.config import ALADHAN_URL, PRAYER_RATE_LIMIT
from app.core.rate_limit import limiter
from app.schemas.schemas import PrayerTimesResponse

router = APIRouter()
log = structlog.get_logger()


async def _fetch_aladhan(lat: float, lng: float) -> dict | None:
    """aladhan.com'dan vakitleri çeker; ulaşamazsa None döner."""
    try:
        async with httpx.AsyncClient(timeout=6, follow_redirects=True) as client:
            r = await client.get(
                ALADHAN_URL,
                params={"latitude": lat, "longitude": lng, "method": 13},
            )
            r.raise_for_status()
        return r.json()["data"]["timings"]
    except Exception as exc:
        log.warning("aladhan_fetch_failed", error=str(exc))
        return None


@router.get("/api/v1/prayer-times", response_model=PrayerTimesResponse, tags=["prayer-times"])
@limiter.limit(PRAYER_RATE_LIMIT)
async def get_prayer_times(
    request: Request,
    response: Response,
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
) -> PrayerTimesResponse:
    # ── Birincil kaynak: aladhan.com (Diyanet method 13) ──────────────────────
    t = await _fetch_aladhan(lat, lng)

    if t is None:
        # ── Yedek: yerel astronomik hesaplama ─────────────────────────────────
        log.warning("aladhan_unreachable_fallback", lat=lat, lng=lng)
        try:
            from app.services.prayer_service import prayer_times_local  # noqa: PLC0415
            t = await asyncio.get_running_loop().run_in_executor(
                None, prayer_times_local, lat, lng, _date.today()
            )
        except Exception as exc:
            log.error("prayer_times_local_error", error=str(exc))
            raise HTTPException(status_code=503, detail="Namaz vakitleri alınamadı.")

    response.headers["Cache-Control"] = "public, max-age=3600"
    log.info("prayer_times_served", lat=lat, lng=lng)
    return PrayerTimesResponse(
        imsak=t["Imsak"],
        gunes=t["Sunrise"],
        ogle=t["Dhuhr"],
        ikindi=t["Asr"],
        aksam=t["Maghrib"],
        yatsi=t["Isha"],
    )
