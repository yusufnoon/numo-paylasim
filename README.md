# Numo paylaşım

Numo'nun Instagram ve Facebook paylaşımlarını takvime göre otomatik yapar, her gece istatistikleri toplar.

- **Takvim:** `plan.json` — yalnızca `"onay": true` olan gönderiler paylaşılır. Saatler İstanbul saatidir.
- **Medya:** `docs/medya/` (GitHub Pages üzerinden Meta'ya verilir).
- **Paylaşım:** `.github/workflows/yayin.yml` — 15 dakikada bir yoklar, saati gelen onaylı gönderiyi paylaşır (12:30, 17:30, 20:30, 22:30).
- **İstatistik:** `.github/workflows/istatistik.yml` — her gece 00:40 (06:40 yedek). `gecmis.json` satırı verinin ait olduğu günün (dünün) tarihini taşır; `olcum` ölçüm anıdır. Reels için video süresi ve tamamlama oranı (ort. izlenme ÷ süre) hesaplanır; erişimi 300'ün altındaki gönderilerin oranları güvenilir sayılmaz. Panel: https://yusufnoon.github.io/numo-paylasim/istatistik/
- **Anahtar:** `META_PAGE_TOKEN` GitHub Secrets'ta durur, kodda ya da dosyada yer almaz.

Depo herkese açık olduğu için GitHub Actions dakikaları ücretsizdir.
- **Görselden reels:** `python uretim/gorsel_reels.py uretim/gorsel-reels/<ad>.json` — 4:5 görseli öğeleri sırayla beliren 12 sn'lik 9:16 müzikli reels'e çevirir, kapağıyla birlikte `docs/medya` altına yazar.
