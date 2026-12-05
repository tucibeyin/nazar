from fastapi import APIRouter, Request, Response

from app.config import RATE_LIMIT
from app.core.rate_limit import limiter
from app.data import ESMAUL_HUSNA
from app.schemas.schemas import EsmaResponse

router = APIRouter()


@router.get("/api/v1/esmaul-husna", response_model=list[EsmaResponse], tags=["esmaul-husna"])
@limiter.limit(RATE_LIMIT)
async def get_esmaul_husna(request: Request, response: Response) -> list[EsmaResponse]:
    response.headers["Cache-Control"] = "public, max-age=86400, immutable"
    return ESMAUL_HUSNA  # type: ignore[return-value]
