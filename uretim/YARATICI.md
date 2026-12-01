# Numo Yaratıcı — çalışma kılavuzu

Amaç: Numo'ya yeni takipçi getirecek, merak uyandıran, kancalı kısa videolar. İzleyiciye bir hesap yaptırmak, yorum yazdırmak, birini etiketletmek.

## Veri
- Kendi istatistiklerimiz: `docs/istatistik/son.json` (son gece), `docs/istatistik/gecmis.json` (günlük seri), `docs/istatistik/veri/<tarih>.json`. Panel: https://yusufnoon.github.io/numo-paylasim/istatistik/

## Kurallar
- Fal, kader, gelecek, kehanet dili YOK. Kişilik, ilişki, arkadaşlık, eğlence dili VAR.
- Yapay zekâdan hiç söz edilmez. Metinler insan ağzından, kısa, gündelik Türkçe.
- Hiçbir video Yusuf'un onayı olmadan plan.json'a onay:true ile girmez, TikTok'a yüklenmez.
- Görsel dil: koyu zemin #0D0F16, altın #E2C687, krem #F4EADC, başlıklar Playfair Display, metin Inter.
- Güvenli alan (1080x1920): üstten 210px, alttan 360px, sağdan 150px boş kalır.

## Formatlar (dönüşümlü kullan, aynı görünüm üst üste gelmesin)
- Koyu zemin + altın (uyum.py, siralama.py): hesap + liste, geri sayım sıralaması.
- Kâğıt-kalem (isler/yil-2026.py, ornek/kagit.py): krem çizgili kâğıt, mavi mürekkep el yazısı yazılıyormuş gibi açılır, üstte TikTok tarzı beyaz yazı kutuları. Gerçek çekime en yakın görünüm; klişe kaçmasın diye bunu sık kullan.
- Kapak için `kapak_sablon` alanıyla kendi kapak şablonunu verebilirsin (örnek: isler/yil-2026-kapak.py).
- Kanca kuralı: ilk 1 saniyede soru ya da meydan okuma ("2026 sana ne yaptı?", "En inatçı sayı hangisi?"); izleyiciye bir hesap yaptır, sonunda yorum/etiket iste.

## Müzik kütüphanesi (uretim/muzik)
- kristal: gizemli, zarif celesta (kişilik sırları, harfler)
- kalp: duygusal piyano + yaylı (aile, sevgi, dostluk)
- gunes: akustik gitar, neşeli (tatil, plan, eğlence)
- house: deep house, enerjik (iş, liderlik, hırs)
- kutu: müzik kutusu, masalsı (romantik, tatlı)
- kalimba: rahat, güneşli (sohbet, gündelik)
- sinema: sinematik, merak ve gerilim (sıralama, büyük fikir, ifşa)
- hiphop: yavaş hip-hop ritmi (trend, liste, meydan okuma)
- gece, sabah, akis: eski lo-fi parçalar, seyrek kullan.
Kural: art arda iki paylaşımda aynı parça olmaz, aynı gün aynı parça tekrar etmez. Videonun duygusuna göre seç. plan.json'daki son paylaşımların müziğine bak.

## Yeni taslak video nasıl eklenir
1. `uretim/ornek/` altındaki `uyum.py` (hesap + liste) veya `siralama.py` (geri sayım) örneğini kopyala: `uretim/isler/<ad>.py`.
   `_base.py` içindeki `an(baslangic, bitis, tur)` animasyon yardımcısını kullan; çıktı dosyası `sys.argv[1]`.
2. Yanına `uretim/isler/<ad>.json` yaz: ad, baslik, sablon, sure (saniye, 9-15), muzik (aşağıdaki kütüphaneden), kapak (ust, buyuk, size, baslik), metin (açıklama + hashtag).
3. Push et. "Taslak video üret" iş akışı videoyu, müziği ve kapağı üretir: `docs/taslak/<ad>.mp4` ve `kapak-<ad>.png`.
   Önizleme: https://yusufnoon.github.io/numo-paylasim/taslak/<ad>.mp4
4. Raporu "Numo Yaratıcı" dokümanına yaz; taslak videonun bağlantısını fikrin satırına koy.
