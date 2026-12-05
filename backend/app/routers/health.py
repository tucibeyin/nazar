from fastapi import APIRouter

from app.config import VERSION
from app.data import AYETLER
from app.schemas.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
async def health_check() -> HealthResponse:
    return HealthResponse(status="ok", ayet_count=len(AYETLER), version=VERSION)
