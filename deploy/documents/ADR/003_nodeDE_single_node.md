# ADR-003: Tek Node Deployment (nodeDE)

**Tarih:** 2026  
**Durum:** Kabul edildi

## Bağlam

Deploy topolojisi seçimi.

## Karar

Tek VPS (nodeDE) üzerinde tüm backend: nginx + Gunicorn + SQLite + statik medya.

## Gerekçe

- Nazar API durumsuz (stateless) — her istek bağımsız; yatay ölçekleme gerekmez.
- SQLite hatim odaları için yeterli; eşzamanlı yazma düşük, `aiosqlite` ile async.
- Statik MP3 dosyaları nginx tarafından direkt servis edilir, Gunicorn yük almaz.
- Çoklu node topolojisi (teqlif gibi) bu iş yükü için gereksiz operasyonel yük getirir.
- Ölçekleme gerektiğinde: SQLite → PostgreSQL, tek node → load balancer önüne ikinci node.

## Sonuçlar

- `cluster.yaml`: `node: nodeDE` tanımı.
- Yedeklilik yok — SLA düşük (%99+ yetersiz ise mimari revize edilmeli).
- Hatim.db `/var/www/nazar/hatim.db` yolunda; deploy sırasında korunur (git-ignored).
