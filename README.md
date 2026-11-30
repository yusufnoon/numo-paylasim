# Numo paylaşım

Numo'nun Instagram ve Facebook paylaşımlarını takvime göre otomatik yapar, her gece istatistikleri toplar.

- **Takvim:** `plan.json` — yalnızca `"onay": true` olan gönderiler paylaşılır. Saatler İstanbul saatidir.
- **Medya:** `docs/medya/` (GitHub Pages üzerinden Meta'ya verilir).
- **Paylaşım:** `.github/workflows/yayin.yml` — günde yalnızca 3 kez (12:30, 17:30, 20:30).
- **İstatistik:** `.github/workflows/istatistik.yml` — her gece 00:40. Panel: https://yusufnoon.github.io/numo-paylasim/istatistik/
- **Anahtar:** `META_PAGE_TOKEN` GitHub Secrets'ta durur, kodda ya da dosyada yer almaz.

Depo herkese açık olduğu için GitHub Actions dakikaları ücretsizdir.
