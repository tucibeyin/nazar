#!/usr/bin/env bash
# Kuran ses dosyalarını everyayah.com'dan indirir.
# Kullanım (backend/ dizininden):
#   bash download_audio.sh
#
# Reciter: Mishary Rashid Alafasy (128kbps) — değiştirmek için RECITER değişkenini düzenle.
# Örnek reciterlar: Alafasy_128kbps, Abdul_Basit_Murattal_192kbps, Husary_128kbps
set -euo pipefail

RECITER="${RECITER:-Alafasy_128kbps}"
BASE_URL="https://everyayah.com/data/$RECITER"
MEDIA_DIR="$(dirname "$0")/media/quran_audio"
DATA_FILE="$(dirname "$0")/quran_data.json"
PARALLEL="${PARALLEL:-8}"   # eşzamanlı indirme sayısı

mkdir -p "$MEDIA_DIR"

# quran_data.json'dan tüm dosya adlarını çıkar
mapfile -t FILES < <(python3 -c "
import json, sys
with open('$DATA_FILE') as f:
    data = json.load(f)
for d in data:
    print(d['mp3_url'].split('/')[-1])
" | sort -u)

TOTAL=${#FILES[@]}
echo "▸ $TOTAL dosya indirilecek ($RECITER)"
echo "  Hedef: $MEDIA_DIR"
echo ""

DOWNLOADED=0
SKIPPED=0
FAILED=0

# xargs ile paralel indirme
printf '%s\n' "${FILES[@]}" | xargs -P "$PARALLEL" -I{} bash -c '
  FILE="{}"
  DEST="'"$MEDIA_DIR"'/$FILE"
  URL="'"$BASE_URL"'/$FILE"
  if [ -f "$DEST" ]; then
    echo "  SKIP $FILE"
    exit 0
  fi
  if curl -sf --retry 3 --retry-delay 1 -o "$DEST" "$URL"; then
    echo "  OK   $FILE"
  else
    echo "  FAIL $FILE"
    rm -f "$DEST"
  fi
'

# Özet
DOWNLOADED=$(find "$MEDIA_DIR" -name "*.mp3" | wc -l | tr -d ' ')
echo ""
echo "✓ Tamamlandı: $DOWNLOADED / $TOTAL dosya mevcut"
if [ "$DOWNLOADED" -lt "$TOTAL" ]; then
  echo "  Eksik dosyalar için tekrar çalıştır (kaldığı yerden devam eder)."
fi
