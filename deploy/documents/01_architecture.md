# Nazar — Mimari Dokümanı

## 1. Genel Bakış

Nazar, mobil kamera uygulamasından alınan fotoğrafın SHA-256 hash'i ile Kuran ayeti seçen ve
sesli okuyan bir Flutter mobil uygulamasıdır. Backend tek sunucu (nodeDE) üzerinde çalışır.

```
[Flutter Mobil]
     │
     │  HTTPS / WSS
     ▼
[nginx :443]  ─── /media/ ──→  static MP3 (bypass Gunicorn)
     │
     │  HTTP proxy
     ▼
[Gunicorn :8014]  UvicornWorker
     │
     ▼
[FastAPI app]
     ├── GET  /api/v1/nazar/{hash}     → Ayet seçimi
     ├── GET  /api/v1/esma/{hash}      → Esmaü'l-Hüsna
     ├── GET  /api/v1/prayer-times     → Namaz vakitleri (aladhan.com proxy)
     ├── GET  /api/v1/hatim/packages   → Hatim paket listesi
     ├── POST /api/v1/hatim/room       → Hatim odası oluştur
     ├── GET  /api/v1/hatim/room/{id}  → Hatim odası sorgula
     ├── PATCH /api/v1/hatim/{id}/juz  → Cüz güncelle
     ├── WS  /ws/hatim/{room_code}     → Canlı hatim senkronizasyonu
     └── GET  /health                  → Health check
     │
     ├── [quran_data.json]  → Bellek içi ayet listesi (AYETLER)
     └── [hatim.db]         → SQLite — hatim odaları ve cüz durumları
```

---

## 2. Node Envanteri

| Node  | Rol           | Domain                   | Port |
|-------|---------------|--------------------------|------|
| nodeDE | Backend + API | nazar.tucibeyin.com      | 443  |

---

## 3. İstek Akışı

### 3.1 Nazar (Ayet Seçimi)

```
Flutter kamera → (shutter flash) → SHA-256 hash
  → hash'in ilk 8 baytı → int64 → abs()
  → GET /api/v1/nazar/{hash_sayisi}
  → hash % len(AYETLER) → ayet index
  → AyetResponse (ayet_no, sure_no, arapca, turkce, mp3_url)
  → Flutter sesli oynatma
```

### 3.2 Namaz Vakitleri

```
Flutter → GET /api/v1/prayer-times?lat=X&lng=Y
  → Günlük cache (date key)
  → cache miss → aladhan.com API çağrısı
  → Türkçe vakti hesapla
  → PrayerTimesResponse
```

### 3.3 Hatim (WebSocket)

```
Flutter → POST /api/v1/hatim/room → room_code
        → WS /ws/hatim/{room_code}
        → PATCH /api/v1/hatim/{room_code}/juz  → broadcast all
```

---

## 4. Güvenlik Katmanları

| Katman        | Mekanizma                                      |
|---------------|------------------------------------------------|
| TLS           | Let's Encrypt, HSTS 1 yıl                     |
| Rate Limit    | nginx: 20 r/s burst 50 / API: slowapi          |
| Auth          | X-API-Key header (ApiKeyMiddleware)            |
| CORS          | Sadece ALLOWED_ORIGINS listesi                 |
| WebSocket     | secrets.token_hex(4) token ile handshake       |
| Sistem        | NoNewPrivileges, PrivateTmp, ProtectSystem     |
| Disk          | %85 eşiğinde syslog uyarısı (disk-check.sh)   |

---

## 5. Deploy Akışı

```
local: git push origin main
  → nodeDE: bash deploy/scripts/deploy.sh
      ├── [1/4] git pull origin main
      ├── [2/4] pip install -r requirements.txt
      ├── [3/4] systemctl reload nazar  (SIGHUP — sıfır-kesinti)
      └── [4/4] health check × 6 / 5s aralık
                 ✓ → tamamlandı
                 ✗ → git reset --hard + pip + reload (otomatik rollback)
```

---

## 6. Veri Depolama

| Veri               | Depolama               | Notlar                              |
|--------------------|------------------------|-------------------------------------|
| Kuran ayetleri     | quran_data.json        | Belleğe yüklenir, değişmez          |
| Hatim odaları      | hatim.db (SQLite)      | /var/www/nazar/hatim.db             |
| MP3 ses dosyaları  | /var/www/nazar/media/  | nginx tarafından direkt servis edilir |
| Namaz vakitleri    | Bellek cache (dict)    | Günlük, process restart'ta sıfırlanır |

---

## 7. Bağımlılıklar

```
fastapi          — ASGI web framework
gunicorn         — WSGI/ASGI process manager
uvicorn          — ASGI server (Gunicorn worker)
slowapi          — Rate limiting
structlog        — JSON yapılandırmalı loglama
httpx            — Async HTTP client (aladhan.com)
python-dotenv    — .env yükleme
aiosqlite        — Async SQLite (hatim.db)
```
