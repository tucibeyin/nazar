# Nazar & Ferahlama — CLAUDE.md

## Proje Özeti

Flutter mobil uygulama + FastAPI backend. Kamera ile fotoğraf çeker, SHA-256 hash üretir, backend'den Kuran ayeti alır, sesli okur.

## Klasör Yapısı

```
nazar/
├── backend/                 # FastAPI backend
│   ├── main.py              # App girişi (router mount)
│   ├── gunicorn.conf.py     # Gunicorn üretim ayarları
│   ├── pyproject.toml       # ruff + pyright config
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── build_db.py          # quran_data.json üretici
│   ├── quran_data.json      # Kuran verisi
│   ├── app/
│   │   ├── config.py        # Merkezi env var okuma
│   │   ├── database.py      # SQLite (hatim odaları)
│   │   ├── data.py          # AYETLER, ESMAUL_HUSNA, PAKETLER
│   │   ├── core/            # logger, middleware, rate_limit
│   │   ├── routers/         # health, nazar, esma, prayer, packages, hatim
│   │   ├── schemas/         # Pydantic modelleri
│   │   └── services/        # prayer_service (yerel hesaplama)
│   └── tests/
│       └── test_api.py
├── deploy/                  # Altyapı ve operasyon (nodeDE)
│   ├── cluster.yaml         # Tek-node yapılandırma (SoT)
│   ├── documents/
│   │   ├── 00_README.md     # Deploy dizini rehberi
│   │   ├── 01_architecture.md
│   │   └── ADR/             # Mimari karar kayıtları
│   ├── nodeDE/
│   │   ├── specs.md         # Sunucu özellikleri
│   │   ├── systemd/         # nazar-api.service
│   │   └── resources/       # nginx.conf, logrotate, disk-check, .env.template
│   └── scripts/
│       ├── bootstrap_nodeDE.sh  # İlk kurulum
│       └── deploy.sh           # Rutin deploy (git pull + health + rollback)
├── .github/workflows/       # CI/CD pipeline
└── mobile/
    └── lib/
        ├── config/          # app_constants.dart, theme.dart, api_config.dart
        ├── core/            # logger.dart
        ├── models/          # ayet.dart
        ├── providers/       # service_providers.dart (Riverpod)
        ├── screens/         # home_screen.dart (UI orchestration)
        ├── services/        # api_service.dart, audio_service.dart
        ├── utils/           # hash_util.dart
        └── widgets/
            ├── painters/    # Tüm CustomPainter sınıfları
            ├── camera_frame_widget.dart
            ├── result_panel_widget.dart
            ├── tesbih_widget.dart
            └── analyzing_indicator.dart
```

## Renk Paleti (Topkapı El Yazması)

`lib/config/app_constants.dart` dosyasında tanımlı:
- `kBg` (0xFFF3E8CE) — parşömen sarısı
- `kGreen` (0xFF1B4B3E) — zümrüt yeşili
- `kGold` (0xFFC9A84C) — Osmanlı altını
- `kIndigo` (0xFF1A3A5C) — lapis lazuli

## Mimari Kurallar

- **Servis katmanı** (`services/`): Tüm I/O (HTTP, ses) buraya. Widget bağımlılığı yok.
- **Provider** (`providers/`): Riverpod ile DI. `ref.read(apiServiceProvider)` ile erişim.
- **Painter** (`widgets/painters/`): Sadece çizim mantığı. Hiçbir iş mantığı içermez.
- **Widget** (`widgets/`): Saf görsel bileşen. State taşımaz.
- **Screen** (`screens/`): State yönetimi burada. Servisler `ref.read()` ile çekilir.

## Analiz Akışı

```
camera → (shutter flash) → analyzing → (hash + API fetch) → playing → camera
```

`AppViewState` enum: `camera | analyzing | playing`

## Önemli Notlar

- `Ayet.fromJson`: tam tip güvenceli (is num / is String kontrolleri)
- `ApiService`: 3 deneme, exponential backoff, kullanıcı dostu hata mesajları
- `HashUtil.fromBytes`: SHA-256 → ilk 8 bayt → int64 → abs()
- deploy.sh: credentials **asla** kodda olmaz, env var kullanılır

## Gizli Ayarlar (dart-define)

API key ve base URL `--dart-define-from-file` ile enjekte edilir:

```
mobile/dart_defines.json        ← git-ignored, gerçek değerler
mobile/dart_defines.example.json ← şablon, repo'da
```

İlk kurulum:
```bash
cp mobile/dart_defines.example.json mobile/dart_defines.json
# dart_defines.json içine API_KEY değerini gir
```

## Deploy Akışı

```
local: git push origin main
  → nodeDE: bash deploy/scripts/deploy.sh
```

İlk kurulum: `ssh root@<nodeDE-IP> "bash -s" < deploy/scripts/bootstrap_nodeDE.sh`

Mimari detaylar: `deploy/documents/01_architecture.md`  
Sunucu specs: `deploy/nodeDEE/specs.md`

## Komutlar

```bash
# Backend (backend/ dizininden)
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
pytest tests/ -v

# Flutter — Makefile kısayolları (proje kökünden)
make run           # debug
make run-profile   # profiling
make build-apk     # Android release
make build-ipa     # iOS release
make clean         # flutter clean + pub get
make test          # flutter test
make analyze       # flutter analyze

# Flutter — doğrudan (mobile/ içinden)
flutter run --dart-define-from-file=dart_defines.json
flutter build ipa --release --dart-define-from-file=dart_defines.json
./deploy.sh <build_no>   # APPLE_ID ve APP_SPECIFIC_PASS env var gerekli
```
