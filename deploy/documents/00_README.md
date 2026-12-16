# deploy/ — Nazar Altyapı Dizini

Bu dizin nazar'ın tek canlı sunucusu **nodeDE**'ye ait tüm operasyonel dosyaları içerir.

## Dizin Yapısı

```
deploy/
├── cluster.yaml                    ← Tek-node yapılandırma (SoT)
├── documents/
│   ├── 00_README.md                ← Bu dosya
│   ├── 01_architecture.md          ← Mimari dokümanı
│   └── ADR/                        ← Mimari kararlar
│       ├── 001_fastapi_gunicorn.md
│       ├── 002_sha256_hash.md
│       └── 003_nodeDE_single_node.md
├── nodeDE/
│   ├── specs.md                    ← Sunucu özellikleri ve servis listesi
│   ├── systemd/
│   │   └── nazar-api.service       ← systemd unit dosyası
│   └── resources/
│       ├── nginx.conf              ← nginx site konfigürasyonu
│       ├── logrotate-nazar.conf    ← Log rotasyon
│       ├── disk-check.sh           ← Disk alarm scripti
│       └── .env.template           ← Ortam değişkenleri şablonu
└── scripts/
    ├── bootstrap_nodeDE.sh          ← İlk kurulum (bir kez çalıştırılır)
    └── deploy.sh                   ← Rutin deploy (git pull + health + rollback)
```

## İlk Kurulum

```bash
# Sunucuya root olarak bağlan, scripti çalıştır:
ssh root@<nodeDE-IP> "bash -s" < deploy/scripts/bootstrap_nodeDE.sh
```

## Rutin Deploy

```bash
# Sunucuda /var/www/nazar içinden:
bash deploy/scripts/deploy.sh
```

## Servis Yönetimi

```bash
systemctl status nazar
systemctl restart nazar
journalctl -u nazar -f
```
