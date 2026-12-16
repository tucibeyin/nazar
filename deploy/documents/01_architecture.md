# Nazar — Mimari Dokümanı

## 1. Genel Bakış

Nazar, mobil kamera uygulamasından alınan fotoğrafın SHA-256 hash'i ile Kuran ayeti seçen ve
sesli okuyan bir Flutter mobil uygulamasıdır. Backend tek sunucu (nodeDE) üzerinde çalışır.
Ses dosyaları backend'den geçmez; mobil client doğrudan everyayah.com CDN'inden indirir.

```
[Flutter Mobil]
     │
     │  HTTPS / WSS
     ▼
[nginx :443]
     │
     │  HTTP proxy
     ▼
[Gunicorn :8014]  UvicornWorker
     │
     ▼
[FastAPI app]
     ├── GET  /api/v1/nazar/{hash}              → Ayet seçimi (mp3_url CDN linki döner)
     ├── GET  /api/v1/hatim/{index}             → Sıralı ayet (hatim için)
     ├── GET  /api/v1/esmaul-husna              → Esmaü'l-Hüsna listesi
     ├── GET  /api/v1/prayer-times              → Namaz vakitleri (aladhan.com proxy)
     ├── GET  /api/v1/packages                  → Terapi paket listesi
     ├── GET  /api/v1/packages/{id}             → Paket detayı
     ├── POST /api/v1/hatim-halkasi/create      → Hatim halkası odası oluştur
     ├── GET  /api/v1/hatim-halkasi/{code}      → Hatim odası sorgula
     ├── PATCH /api/v1/hatim-halkasi/{code}/juz/{num} → Cüz durumu güncelle
     ├── WS  /ws/hatim-halkasi/{code}           → Canlı hatim senkronizasyonu
     └── GET  /health                           → Health check
     │
     ├── [quran_data.json]  → Bellek içi ayet listesi (AYETLER)
     └── [hatim.db]         → SQLite — hatim odaları ve cüz durumları

[Flutter Mobil]  ──(mp3_url)──▶  [everyayah.com CDN]
     Ses dosyası backend'e hiç uğramaz; mobil doğrudan CDN'den indirir.
```

---

## 2. Node Envanteri

| Node   | Rol           | Domain                   | Port |
|--------|---------------|--------------------------|------|
| nodeDE | Backend + API | nazar.tucibeyin.com      | 443  |

---

## 3. İstek Akışı

### 3.1 Nazar (Ayet Seçimi + Ses)

```
Flutter kamera → (shutter flash) → SHA-256 hash
  → hash'in ilk 8 baytı → int64 → abs()
  → GET /api/v1/nazar/{hash_sayisi}
  → hash % len(AYETLER) → ayet index
  → AyetResponse { id, sure_isim, arapca, meal, mp3_url }
  → mp3_url: "https://everyayah.com/data/Alafasy_128kbps/XXXXXX.mp3"
  → Flutter: http.GET mp3_url → temp dosya → AudioPlayer
```

Ses trafiği nodeDE'ye hiç gelmez; bant genişliği ve depolama sıfır.

### 3.2 Hatim (Sıralı Kuran Okuma)

```
Flutter → GET /api/v1/hatim/{index}
  → index % len(AYETLER) → ayet
  → HatimAyetResponse { ...AyetResponse, index, total }
  → Flutter: aynı CDN akışı
```

### 3.3 Namaz Vakitleri

```
Flutter → GET /api/v1/prayer-times?lat=X&lng=Y
  → Günlük cache (date key)
  → cache miss → aladhan.com API çağrısı
  → PrayerTimesResponse
```

### 3.4 Hatim Halkası (WebSocket)

```
Flutter → POST /api/v1/hatim-halkasi/create → room_code
        → WS  /ws/hatim-halkasi/{room_code}
        → PATCH /api/v1/hatim-halkasi/{room_code}/juz/{num} → tüm bağlı istemcilere broadcast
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
      ├── [2/4] pip install -r backend/requirements.txt
      ├── [3/4] systemctl restart nazar
      └── [4/4] health check × 6 / 5s aralık
                 ✓ → tamamlandı
                 ✗ → git reset --hard + pip + restart (otomatik rollback)
```

---

## 6. Veri Depolama

| Veri               | Depolama               | Notlar                                           |
|--------------------|------------------------|--------------------------------------------------|
| Kuran ayetleri     | quran_data.json        | Belleğe yüklenir, değişmez                       |
| Hatim odaları      | hatim.db (SQLite)      | /var/www/nazar/hatim.db                          |
| MP3 ses dosyaları  | everyayah.com CDN      | Mobil doğrudan indirir, sunucuda depolanmaz      |
| Namaz vakitleri    | Bellek cache (dict)    | Günlük, process restart'ta sıfırlanır            |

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
