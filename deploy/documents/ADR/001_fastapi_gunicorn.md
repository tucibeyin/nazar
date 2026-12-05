# ADR-001: FastAPI + Gunicorn + UvicornWorker

**Tarih:** 2026  
**Durum:** Kabul edildi

## Bağlam

Backend framework ve süreç yöneticisi seçimi.

## Karar

FastAPI (ASGI) + Gunicorn (süreç yöneticisi) + UvicornWorker kombinasyonu.

## Gerekçe

- FastAPI async IO desteği WebSocket (hatim odaları) ve async namaz vakti proxy için gerekli.
- Gunicorn multi-process model ile VPS CPU çekirdeklerini verimli kullanır.
- UvicornWorker, Gunicorn'un battle-tested süreç yönetimini ASGI ile birleştirir.
- SIGHUP ile sıfır-kesinti yeniden yükleme (graceful restart) deploy akışını basitleştirir.
- Alternatif olan tam Uvicorn (tek süreç) veya Django bu gereksinimleri karşılamaz.

## Sonuçlar

- `gunicorn.conf.py`: `workers = min(CPU*2+1, 9)`, `max_requests=1000` bellek sızıntısı önlemi.
- `nazar-api.service`: `ExecReload=/bin/kill -s HUP $MAINPID` graceful reload.
