import secrets

import structlog
from fastapi import APIRouter, HTTPException, Query, Request, Response, WebSocket, WebSocketDisconnect

from app.config import API_KEY, HALKA_RATE_LIMIT
from app.core.rate_limit import limiter
from app.database import create_room, get_room, update_juz
from app.schemas.schemas import JuzResponse, JuzUpdateRequest, RoomResponse

router = APIRouter()
log = structlog.get_logger()


class _WsConnectionManager:
    """Oda koduna göre WebSocket bağlantılarını yönetir."""

    def __init__(self) -> None:
        self._rooms: dict[str, set[WebSocket]] = {}

    async def connect(self, room_code: str, ws: WebSocket) -> None:
        await ws.accept()
        self._rooms.setdefault(room_code, set()).add(ws)

    def disconnect(self, room_code: str, ws: WebSocket) -> None:
        room = self._rooms.get(room_code)
        if room:
            room.discard(ws)
            if not room:
                del self._rooms[room_code]

    async def broadcast(self, room_code: str, payload: dict) -> None:
        for ws in list(self._rooms.get(room_code, set())):
            try:
                await ws.send_json(payload)
            except Exception:
                self.disconnect(room_code, ws)


_ws_manager = _WsConnectionManager()


@router.post(
    "/api/v1/hatim-halkasi/create",
    response_model=RoomResponse,
    status_code=201,
    tags=["hatim-halkasi"],
)
@limiter.limit(HALKA_RATE_LIMIT)
async def create_hatim_room(request: Request) -> RoomResponse:
    try:
        room = await create_room()
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    log.info("hatim_room_created", code=room["code"])
    return RoomResponse(**room)


@router.get(
    "/api/v1/hatim-halkasi/{room_code}",
    response_model=RoomResponse,
    tags=["hatim-halkasi"],
)
@limiter.limit(HALKA_RATE_LIMIT)
async def get_hatim_room(
    request: Request, response: Response, room_code: str
) -> RoomResponse:
    room = await get_room(room_code.upper())
    if room is None:
        raise HTTPException(status_code=404, detail="Oda bulunamadı.")
    response.headers["Cache-Control"] = "no-store"
    return RoomResponse(**room)


@router.patch(
    "/api/v1/hatim-halkasi/{room_code}/juz/{juz_num}",
    response_model=JuzResponse,
    tags=["hatim-halkasi"],
)
@limiter.limit(HALKA_RATE_LIMIT)
async def update_hatim_juz(
    request: Request,
    room_code: str,
    juz_num: int,
    body: JuzUpdateRequest,
) -> JuzResponse:
    if not 1 <= juz_num <= 30:
        raise HTTPException(status_code=422, detail="Cüz numarası 1–30 arasında olmalı.")
    code = room_code.upper()
    updated = await update_juz(code, juz_num, body.durum)
    if not updated:
        raise HTTPException(status_code=404, detail="Cüz bulunamadı.")
    log.info("juz_updated", room=code, juz=juz_num, durum=body.durum)
    if updated_room := await get_room(code):
        await _ws_manager.broadcast(code, updated_room)
    return JuzResponse(juz_num=juz_num, durum=body.durum)


@router.websocket("/ws/hatim-halkasi/{room_code}")
async def ws_hatim_room(
    ws: WebSocket, room_code: str, api_key: str = Query(default="")
) -> None:
    if API_KEY and not secrets.compare_digest(api_key, API_KEY):
        await ws.close(code=4001)
        return

    code = room_code.upper()
    room = await get_room(code)
    if room is None:
        await ws.close(code=4004)
        return

    await _ws_manager.connect(code, ws)
    try:
        await ws.send_json(room)
        while True:
            await ws.receive_text()
    except (WebSocketDisconnect, Exception):
        pass
    finally:
        _ws_manager.disconnect(code, ws)
