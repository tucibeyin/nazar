from fastapi import APIRouter, HTTPException, Request, Response

from app.config import RATE_LIMIT
from app.core.rate_limit import limiter
from app.data import PACKAGES_RESPONSE, TERAPI_PAKETLERI_MAP, ayet_lookup
from app.schemas.schemas import AyetResponse, PackageDetailResponse, PackageResponse

router = APIRouter()


@router.get("/api/v1/packages", response_model=list[PackageResponse], tags=["packages"])
@limiter.limit(RATE_LIMIT)
async def get_packages(request: Request, response: Response) -> list[PackageResponse]:
    response.headers["Cache-Control"] = "public, max-age=3600"
    return PACKAGES_RESPONSE  # type: ignore[return-value]


@router.get("/api/v1/packages/{package_id}", response_model=PackageDetailResponse, tags=["packages"])
@limiter.limit(RATE_LIMIT)
async def get_package_detail(
    request: Request, response: Response, package_id: str
) -> PackageDetailResponse:
    paket = TERAPI_PAKETLERI_MAP.get(package_id)
    if paket is None:
        raise HTTPException(status_code=404, detail="Paket bulunamadı.")
    ayetler = [
        AyetResponse.from_raw(raw)
        for ref in paket["ayet_refs"]
        if (raw := ayet_lookup.get(ref))
    ]
    response.headers["Cache-Control"] = "public, max-age=3600"
    return PackageDetailResponse(
        id=paket["id"],
        isim=paket["isim"],
        aciklama=paket["aciklama"],
        icon=paket["icon"],
        ayetler=ayetler,
    )
