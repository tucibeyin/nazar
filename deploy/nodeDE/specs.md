# nodeDE — Sunucu Özellikleri

| Alan        | Değer                          |
|-------------|-------------------------------|
| Rol         | Backend API (tek node)         |
| Domain      | nazar.tucibeyin.com           |
| App Dizini  | /var/www/nazar                |
| OS          | Ubuntu 22.04 LTS              |
| Kullanıcı   | tucibeyin                     |

## Çalışan Servisler

| Servis  | Port  | Açıklama                       |
|---------|-------|-------------------------------|
| nginx   | 80, 443 | Reverse proxy + TLS + media |
| nazar   | 8014  | FastAPI (Gunicorn)            |

## Dosya Konumları

| Dosya                              | Konum                                    |
|------------------------------------|------------------------------------------|
| Uygulama dizini                    | /var/www/nazar                           |
| Python venv                        | /var/www/nazar/venv                      |
| Ortam değişkenleri                 | /var/www/nazar/.env                      |
| Kuran verisi                       | /var/www/nazar/quran_data.json           |
| Hatim veritabanı                   | /var/www/nazar/hatim.db                  |
| MP3 medya                          | /var/www/nazar/media/                    |
| systemd unit                       | /etc/systemd/system/nazar.service        |
| nginx site config                  | /etc/nginx/sites-available/nazar         |
| SSL sertifikası                    | /etc/letsencrypt/live/nazar.tucibeyin.com/ |
| Loglar                             | journalctl -u nazar                      |

## Kurulum Referansı

İlk kurulum için: `deploy/scripts/bootstrap_nodeDE.sh`  
Rutin deploy için: `deploy/scripts/deploy.sh`
