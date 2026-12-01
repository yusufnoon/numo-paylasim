"""Instagram + Facebook istatistiklerini toplar, işler ve docs/istatistik altına yazar.

Çıktılar:
  docs/istatistik/veri/GGGG-AA-GG.json  o günün ham görüntüsü
  docs/istatistik/gecmis.json           günlük hesap özetlerinin zaman serisi
  docs/istatistik/son.json              panelin okuduğu işlenmiş rapor
  docs/istatistik/tiktok.json           TikTok Studio'dan haftalık elle eklenen veriler (varsa okunur)
"""
import datetime as dt
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))
import meta  # noqa: E402

TR = dt.timezone(dt.timedelta(hours=3))
KOK = os.path.join(os.path.dirname(__file__), "..")
CIKTI = os.path.join(KOK, "docs", "istatistik")
GUVENILIR_ERISIM = 300


def dene_metrikler(yol, metrikler, **ek):
    """Desteklenmeyen metrikleri tek tek atarak elde edilebilenleri döndürür."""
    kalan = list(metrikler)
    while kalan:
        try:
            j = meta.get(f"{yol}/insights", metric=",".join(kalan), **ek)
            sonuc = {}
            for m in j.get("data", []):
                if "total_value" in m:
                    sonuc[m["name"]] = m["total_value"].get("value")
                elif m.get("values"):
                    sonuc[m["name"]] = m["values"][-1].get("value")
            return sonuc
        except meta.MetaHata as e:
            atilan = next((m for m in kalan if m in str(e)), kalan[-1])
            kalan.remove(atilan)
    return {}


def sayi(v):
    if isinstance(v, dict):
        return sum(x for x in v.values() if isinstance(x, (int, float)))
    return v if isinstance(v, (int, float)) else 0


def plan_eslesme():
    try:
        with open(os.path.join(KOK, "plan.json"), encoding="utf-8") as f:
            plan = json.load(f)
    except FileNotFoundError:
        return {}, {}
    ig, fb = {}, {}
    for p in plan.get("gonderiler", []):
        s = p.get("sonuc", {})
        if s.get("instagram", {}).get("id"):
            ig[s["instagram"]["id"]] = p
        if s.get("facebook", {}).get("id"):
            fb[str(s["facebook"]["id"])] = p
    return ig, fb


def saat_dilimi(zaman_str):
    try:
        t = dt.datetime.fromisoformat(zaman_str.replace("+0000", "+00:00")).astimezone(TR)
    except ValueError:
        return "?"
    h = t.hour + t.minute / 60
    if h < 15:
        return "Öğle (12:30)"
    if h < 19:
        return "Akşamüstü (17:30)"
    if h < 22:
        return "Akşam (20:30)"
    return "Gece (22:30)"


def mp4_suresi(yol):
    """MP4 dosyasının süresini (sn) moov/mvhd kutusundan okur; ek araç gerektirmez."""
    import struct
    try:
        with open(yol, "rb") as f:
            veri = f.read()
    except OSError:
        return None

    def kutular(bas, son):
        i = bas
        while i + 8 <= son:
            boy, tip = struct.unpack(">I4s", veri[i:i + 8])
            ust = 8
            if boy == 1:
                boy = struct.unpack(">Q", veri[i + 8:i + 16])[0]
                ust = 16
            elif boy == 0:
                boy = son - i
            if boy < ust:
                return
            yield tip, i + ust, i + boy
            i += boy

    for tip, b, s in kutular(0, len(veri)):
        if tip != b"moov":
            continue
        for tip2, b2, _ in kutular(b, s):
            if tip2 == b"mvhd":
                surum = veri[b2]
                if surum == 1:
                    olcek, sure = struct.unpack(">IQ", veri[b2 + 20:b2 + 32])
                else:
                    olcek, sure = struct.unpack(">II", veri[b2 + 12:b2 + 20])
                return round(sure / olcek, 1) if olcek else None
    return None


def video_suresi(plan_gonderi):
    """Plandaki gönderinin videosunun süresi (docs/medya altından)."""
    if not plan_gonderi:
        return None
    for m in plan_gonderi.get("medya", []):
        if m.endswith(".mp4"):
            return mp4_suresi(os.path.join(KOK, "docs", "medya", m))
    return None


def instagram(eslesme):
    k = meta.kimlik()
    ig = k["ig_id"]
    hesap = meta.get(ig, fields="username,followers_count,follows_count,media_count")
    bugun = dt.datetime.now(TR).date()
    since = int(dt.datetime.combine(bugun - dt.timedelta(days=1), dt.time(), TR).timestamp())
    until = int(dt.datetime.combine(bugun, dt.time(), TR).timestamp())
    hesap["dun"] = dene_metrikler(
        ig, ["reach", "views", "accounts_engaged", "total_interactions", "likes", "comments",
             "shares", "saves", "profile_views", "follows_and_unfollows", "website_clicks"],
        period="day", metric_type="total_value", since=since, until=until)

    gonderiler = []
    j = meta.get(f"{ig}/media", fields="id,caption,media_type,media_product_type,permalink,timestamp,like_count,comments_count", limit=50)
    for m in j.get("data", []):
        reels = m.get("media_product_type") == "REELS"
        metr = ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"]
        if reels:
            metr += ["ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
        else:
            metr += ["profile_visits", "follows"]
        ins = dene_metrikler(m["id"], metr)
        p = eslesme.get(m["id"])
        ek = {}
        if reels:
            sure = video_suresi(p)
            ort_ms = sayi(ins.get("ig_reels_avg_watch_time"))
            ek["sure_sn"] = sure
            # Ortalama izlenme süresi / video süresi. Tekrar izlemeler yüzünden %100'ü geçebilir.
            ek["tamamlama_orani"] = round(100 * ort_ms / 1000 / sure, 1) if sure and ort_ms else None
        gonderiler.append({
            **ek,
            "platform": "instagram",
            "id": m["id"],
            "plan_id": p["id"] if p else None,
            "tur": "Reels" if reels else ("Kaydırmalı" if m.get("media_type") == "CAROUSEL_ALBUM" else "Görsel"),
            "zaman": m.get("timestamp"),
            "link": m.get("permalink"),
            "baslik": (m.get("caption") or "").split("\n")[0][:90],
            "begeni": m.get("like_count", 0),
            "yorum": m.get("comments_count", 0),
            **{k2: sayi(v) for k2, v in ins.items()},
        })
    return hesap, gonderiler


def facebook(eslesme):
    k = meta.kimlik()
    sayfa = k["page_id"]
    try:
        hesap = meta.get(sayfa, fields="name,followers_count,fan_count")
    except meta.MetaHata as e:
        hesap = {"hata": str(e)[:200]}
    hesap["dun"] = dene_metrikler(
        sayfa, ["page_views_total", "page_post_engagements", "page_impressions_unique", "page_media_view", "page_follows"],
        period="day")
    # Sayfanın tüm gönderilerini okumak ek izin istiyor; olmazsa otomasyonun paylaştıklarına bakılır.
    alanlar = "id,message,created_time,permalink_url,shares,reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)"
    ham = []
    for uc in ("published_posts", "posts"):
        try:
            ham = meta.get(f"{sayfa}/{uc}", fields=alanlar, limit=50).get("data", [])
            break
        except meta.MetaHata:
            continue
    if not ham:
        for pid in eslesme:
            try:
                ham.append(meta.get(pid, fields=alanlar))
            except meta.MetaHata:
                pass
    gonderiler = []
    for g in ham:
        ins = dene_metrikler(g["id"], ["post_impressions_unique", "post_media_view", "post_clicks", "post_video_views"])
        p = eslesme.get(g["id"])
        reaksiyon = g.get("reactions", {}).get("summary", {}).get("total_count", 0)
        yorum = g.get("comments", {}).get("summary", {}).get("total_count", 0)
        paylasim = g.get("shares", {}).get("count", 0)
        gonderiler.append({
            "platform": "facebook",
            "id": g["id"],
            "plan_id": p["id"] if p else None,
            "tur": {"reels": "Reels", "gorsel": "Görsel"}.get((p or {}).get("tur"), "Gönderi"),
            "zaman": g.get("created_time"),
            "link": g.get("permalink_url"),
            "baslik": (g.get("message") or "").split("\n")[0][:90],
            "begeni": reaksiyon,
            "yorum": yorum,
            "shares": paylasim,
            "reach": sayi(ins.get("post_impressions_unique")),
            "views": sayi(ins.get("post_media_view")) or sayi(ins.get("post_video_views")),
            "tiklama": sayi(ins.get("post_clicks")),
            "total_interactions": reaksiyon + yorum + paylasim,
        })
    return hesap, gonderiler


def isle(gonderiler):
    """Etkileşim oranı, kaydetme/paylaşma oranı, format ve saat kırılımı."""
    for g in gonderiler:
        erisim = g.get("reach") or 0
        etk = g.get("total_interactions") or (g.get("begeni", 0) + g.get("yorum", 0) + g.get("shares", 0) + g.get("saved", 0))
        g["total_interactions"] = etk
        g["etkilesim_orani"] = round(100 * etk / erisim, 2) if erisim else None
        g["kaydetme_orani"] = round(100 * (g.get("saved") or 0) / erisim, 2) if erisim else None
        g["paylasma_orani"] = round(100 * (g.get("shares") or 0) / erisim, 2) if erisim else None
        g["saat_dilimi"] = saat_dilimi(g.get("zaman") or "")
        # 300 erişimin altında tek bir kaydetme bile oranı uçurur; bu gönderilerin oranları gürültüdür.
        g["guvenilir"] = erisim >= GUVENILIR_ERISIM

    def ort(grup, alan, basamak=2):
        v = [g[alan] for g in grup if g.get(alan) is not None]
        return round(statistics.mean(v), basamak) if v else None

    def ozet(grup):
        return {
            "adet": len(grup),
            "ort_erisim": round(statistics.mean([g.get("reach") or 0 for g in grup])) if grup else 0,
            "ort_izlenme": round(statistics.mean([g.get("views") or 0 for g in grup])) if grup else 0,
            "ort_etkilesim_orani": ort(grup, "etkilesim_orani"),
            "ort_tamamlama_orani": ort(grup, "tamamlama_orani", 1),
            "ort_kaydetme_orani": ort(grup, "kaydetme_orani"),
            "ort_paylasma_orani": ort(grup, "paylasma_orani"),
            "toplam_kaydetme": sum(g.get("saved") or 0 for g in grup),
            "toplam_paylasma": sum(g.get("shares") or 0 for g in grup),
        }

    kirilim = {}
    for anahtar in ("platform", "tur", "saat_dilimi"):
        gruplar = {}
        for g in gonderiler:
            gruplar.setdefault(g.get(anahtar) or "?", []).append(g)
        kirilim[anahtar] = {k: ozet(v) for k, v in gruplar.items()}
    def puan(g):
        return (g.get("shares") or 0) * 3 + (g.get("saved") or 0) * 2 + (g.get("total_interactions") or 0)

    # Önce yeterli erişimi olanlar, erişim başına puana göre (reklama aday seçimi buna dayanır);
    # hiç yoksa mutlak puana göre.
    guvenilir = [g for g in gonderiler if g.get("guvenilir")]
    if guvenilir:
        en_iyi = sorted(guvenilir, key=lambda g: (puan(g) / g["reach"], g["reach"]), reverse=True)[:5]
    else:
        en_iyi = sorted((g for g in gonderiler if g.get("reach")), key=lambda g: (puan(g), g.get("reach") or 0), reverse=True)[:5]
    return kirilim, [g["id"] for g in en_iyi]


def main():
    os.makedirs(os.path.join(CIKTI, "veri"), exist_ok=True)
    ig_es, fb_es = plan_eslesme()
    bugun = dt.datetime.now(TR).date().isoformat()
    hatalar = []
    ig_hesap, ig_g, fb_hesap, fb_g = {}, [], {}, []
    try:
        ig_hesap, ig_g = instagram(ig_es)
    except meta.MetaHata as e:
        hatalar.append(f"instagram: {e}")
    try:
        fb_hesap, fb_g = facebook(fb_es)
    except meta.MetaHata as e:
        hatalar.append(f"facebook: {e}")
    gonderiler = ig_g + fb_g
    kirilim, en_iyi = isle(gonderiler)

    tiktok = None
    tt_yol = os.path.join(CIKTI, "tiktok.json")
    if os.path.exists(tt_yol):
        with open(tt_yol, encoding="utf-8") as f:
            tiktok = json.load(f)

    gecmis_yol = os.path.join(CIKTI, "gecmis.json")
    gecmis = json.load(open(gecmis_yol, encoding="utf-8")) if os.path.exists(gecmis_yol) else []
    # Hesap metrikleri ("dun") bir önceki güne ait; satır o günün tarihiyle yazılır.
    # Takipçi sayısı ölçüm anındadır (normalde 00:40, yani günün bitişi).
    veri_gunu = (dt.datetime.now(TR).date() - dt.timedelta(days=1)).isoformat()
    gecmis = [g for g in gecmis if g["tarih"] != veri_gunu]
    gecmis.append({
        "tarih": veri_gunu,
        "olcum": dt.datetime.now(TR).isoformat(timespec="minutes"),
        "ig_takipci": ig_hesap.get("followers_count"),
        "fb_takipci": fb_hesap.get("followers_count"),
        "ig_erisim": sayi(ig_hesap.get("dun", {}).get("reach")),
        "ig_izlenme": sayi(ig_hesap.get("dun", {}).get("views")),
        "ig_etkilesim": sayi(ig_hesap.get("dun", {}).get("total_interactions")),
        "ig_profil": sayi(ig_hesap.get("dun", {}).get("profile_views")),
        "fb_etkilesim": sayi(fb_hesap.get("dun", {}).get("page_post_engagements")),
        "tiktok_takipci": (tiktok or {}).get("takipci"),
    })
    gecmis.sort(key=lambda g: g["tarih"])

    rapor = {
        "guncelleme": dt.datetime.now(TR).isoformat(timespec="minutes"),
        "veri_gunu": veri_gunu,
        "hatalar": hatalar,
        "instagram": ig_hesap,
        "facebook": fb_hesap,
        "tiktok": tiktok,
        "gonderiler": sorted(gonderiler, key=lambda g: g.get("zaman") or "", reverse=True),
        "kirilim": kirilim,
        "en_iyi": en_iyi,
    }
    for yol, veri in ((os.path.join(CIKTI, "veri", f"{bugun}.json"), rapor), (os.path.join(CIKTI, "son.json"), rapor), (os.path.join(CIKTI, "veri", "son.json"), rapor), (gecmis_yol, gecmis)):
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=1)
    print(f"{len(gonderiler)} gönderi işlendi. Hatalar: {hatalar or 'yok'}")
    return 1 if hatalar and not gonderiler else 0


if __name__ == "__main__":
    sys.exit(main())
