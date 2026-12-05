# ADR-002: SHA-256 Hash ile Ayet Seçimi

**Tarih:** 2026  
**Durum:** Kabul edildi

## Bağlam

Fotoğraftan ayet seçme algoritması.

## Karar

`SHA-256(fotoğraf_baytları)` → ilk 8 bayt → `int64` → `abs()` → `% len(AYETLER)`.

## Gerekçe

- **Tekrarlanabilirlik:** Aynı fotoğraf her zaman aynı ayeti verir.
- **Dağılım:** SHA-256 çıktısı uniform dağılımlıdır — ayetler eşit seçilir.
- **Basitlik:** Backend sadece bir int alır; fotoğraf asla sunucuya gönderilmez (gizlilik).
- **Hız:** Hash hesabı Flutter'da milisaniye sürer, ek round-trip yoktur.
- Alternatif olan sunucu tarafı görüntü analizi gizlilik riski ve gecikme yaratır.

## Sonuçlar

- `mobile/lib/utils/hash_util.dart`: `fromBytes()` SHA-256 → int64 → abs.
- `GET /api/v1/nazar/{hash_sayisi}`: Backend sadece modulo işlemi yapar.
- Ayet değişikliği için `quran_data.json` güncellenir, algoritma değişmez.
