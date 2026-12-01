"""Zamanı gelen onaylı gönderileri Instagram ve Facebook'ta paylaşır.

Kullanım:
  python scripts/yayinla.py              # zamanı geçmiş (6 saate kadar) gönderileri paylaş
  python scripts/yayinla.py --bekle 40   # önümüzdeki 40 dk içindekileri saatini bekleyip paylaş
  python scripts/yayinla.py --kuru       # hiçbir şey paylaşmadan ne yapılacağını göster
  python scripts/yayinla.py --kontrol    # yalnızca token ve hesap bağlantısını doğrula
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
import meta  # noqa: E402

TR = dt.timezone(dt.timedelta(hours=3))
PLAN = os.path.join(os.path.dirname(__file__), "..", "plan.json")
GEC_KALMA_SINIRI = dt.timedelta(hours=3)


def simdi():
    return dt.datetime.now(TR)


def zaman(p):
    return dt.datetime.fromisoformat(p["zaman"]).replace(tzinfo=TR)


def oku():
    with open(PLAN, encoding="utf-8") as f:
        return json.load(f)


def guncel_cek():
    """Depodaki en güncel planı çeker (iş saatlerce beklerken plan değişmiş olabilir)."""
    if os.environ.get("GIT_PUSH") == "1":
        subprocess.run(["git", "checkout", "-q", "--", "plan.json"], check=False)
        subprocess.run(["git", "pull", "-q", "--rebase"], check=False)


def taze(p):
    """Gönderinin depodaki güncel hâli (yoksa None)."""
    guncel_cek()
    return next((x for x in oku()["gonderiler"] if x["id"] == p["id"]), None)


def kaydet(plan, mesaj, p=None):
    # Bellekteki planın tamamını yazmak, iş beklerken başkalarının yaptığı düzenlemeleri geri alır.
    # Bu yüzden yalnızca bu gönderinin durumu en güncel plana işlenir.
    if p is not None and os.environ.get("GIT_PUSH") == "1":
        guncel_cek()
        plan = oku()
        for x in plan["gonderiler"]:
            if x["id"] == p["id"]:
                for alan in ("durum", "sonuc", "not"):
                    if alan in p:
                        x[alan] = p[alan]
    with open(PLAN, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
        f.write("\n")
    if os.environ.get("GIT_PUSH") == "1":
        subprocess.run(["git", "add", "plan.json"], check=True)
        if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode != 0:
            subprocess.run(["git", "commit", "-q", "-m", mesaj], check=True)
            for _ in range(3):
                subprocess.run(["git", "pull", "-q", "--rebase"], check=False)
                if subprocess.run(["git", "push", "-q"]).returncode == 0:
                    break
                time.sleep(3)


def url_hazir_mi(url):
    for _ in range(10):
        try:
            r = requests.head(url, timeout=30, allow_redirects=True)
            if r.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(15)
    raise meta.MetaHata(f"Medya yayında değil: {url}")


# ---------- Instagram ----------

def ig_bekle(cid, sure=600):
    bas = time.time()
    while time.time() - bas < sure:
        d = meta.get(cid, fields="status_code,status")
        if d.get("status_code") == "FINISHED":
            return
        if d.get("status_code") in ("ERROR", "EXPIRED"):
            raise meta.MetaHata(f"Instagram medyayı işleyemedi: {d.get('status')}")
        time.sleep(10)
    raise meta.MetaHata("Instagram medya işleme zaman aşımı")


def ig_paylas(p):
    ig = meta.kimlik()["ig_id"]
    urller = [meta.medya_url(m) for m in p["medya"]]
    for u in urller + ([meta.medya_url(p["kapak"])] if p.get("kapak") else []):
        url_hazir_mi(u)
    if p["tur"] == "reels":
        veri = {"media_type": "REELS", "video_url": urller[0], "caption": p["metin"], "share_to_feed": "true"}
        if p.get("kapak"):
            veri["cover_url"] = meta.medya_url(p["kapak"])
        cid = meta.post(f"{ig}/media", veri)["id"]
    elif len(urller) > 1:
        cocuklar = []
        for u in urller:
            alan = "video_url" if u.endswith(".mp4") else "image_url"
            veri = {alan: u, "is_carousel_item": "true"}
            if alan == "video_url":
                veri["media_type"] = "VIDEO"
            c = meta.post(f"{ig}/media", veri)["id"]
            ig_bekle(c)
            cocuklar.append(c)
        cid = meta.post(f"{ig}/media", {"media_type": "CAROUSEL", "children": ",".join(cocuklar), "caption": p["metin"]})["id"]
    else:
        cid = meta.post(f"{ig}/media", {"image_url": urller[0], "caption": p["metin"]})["id"]
    ig_bekle(cid)
    mid = meta.post(f"{ig}/media_publish", {"creation_id": cid})["id"]
    try:
        link = meta.get(mid, fields="permalink").get("permalink")
    except meta.MetaHata:
        link = None
    return {"id": mid, "link": link}


# ---------- Facebook ----------

def fb_paylas(p):
    sayfa = meta.kimlik()["page_id"]
    urller = [meta.medya_url(m) for m in p["medya"]]
    if p["tur"] == "reels" or urller[0].endswith(".mp4"):
        files = None
        if p.get("kapak"):
            kapak = requests.get(meta.medya_url(p["kapak"]), timeout=60)
            kapak.raise_for_status()
            files = {"thumb": ("kapak.jpg", kapak.content, "image/jpeg")}
        j = meta.post(f"{sayfa}/videos", {"file_url": urller[0], "description": p["metin"]}, files=files)
        return {"id": j.get("id"), "link": f"https://www.facebook.com/{j.get('id')}"}
    if len(urller) > 1:
        ids = [meta.post(f"{sayfa}/photos", {"url": u, "published": "false"})["id"] for u in urller]
        veri = {"message": p["metin"]}
        for i, f in enumerate(ids):
            veri[f"attached_media[{i}]"] = json.dumps({"media_fbid": f})
        j = meta.post(f"{sayfa}/feed", veri)
        return {"id": j["id"], "link": f"https://www.facebook.com/{j['id']}"}
    j = meta.post(f"{sayfa}/photos", {"url": urller[0], "message": p["metin"]})
    pid = j.get("post_id") or j.get("id")
    return {"id": pid, "link": f"https://www.facebook.com/{pid}"}


PAYLASICI = {"instagram": ig_paylas, "facebook": fb_paylas}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bekle", type=int, default=0, help="Bu kadar dakika içindeki gönderileri saatini bekleyerek paylaş")
    ap.add_argument("--kuru", action="store_true")
    ap.add_argument("--kontrol", action="store_true")
    a = ap.parse_args()

    if a.kontrol:
        k = meta.kimlik()
        print(f"Bağlantı tamam: Facebook sayfası '{k['page_name']}', Instagram @{k['ig_user']}, {k['anahtar']}")
        return 0

    plan = oku()
    an = simdi()
    sinir = an + dt.timedelta(minutes=a.bekle)
    hata_var = False
    sira = sorted(
        (p for p in plan["gonderiler"] if p.get("onay") and p.get("durum") in ("bekliyor", "kismen")),
        key=zaman,
    )
    for p in sira:
        t = zaman(p)
        if t > sinir:
            continue
        if an - t > GEC_KALMA_SINIRI:
            if p["durum"] == "bekliyor":
                p["durum"] = "kacirildi"
                p["not"] = f"{an:%d.%m %H:%M} itibarıyla {GEC_KALMA_SINIRI} gecikti, otomatik paylaşılmadı."
                kaydet(plan, f"kaçırıldı: {p['id']}", p)
            continue
        print(f"→ {p['id']} ({p['zaman']}, {p['tur']})")
        if a.kuru:
            continue
        bekleme = (t - simdi()).total_seconds()
        if bekleme > 0:
            print(f"   {int(bekleme)} sn bekleniyor")
            time.sleep(bekleme)
        # Beklerken gönderi değiştirilmiş, onayı kaldırılmış ya da başka bir iş paylaşmış olabilir.
        if os.environ.get("GIT_PUSH") == "1":
            yeni = taze(p)
            if not yeni or not yeni.get("onay") or yeni.get("durum") not in ("bekliyor", "kismen") or zaman(yeni) > sinir:
                print("   plan değişmiş, atlanıyor")
                continue
            p = yeni
        for plt in p.get("platformlar", []):
            s = p.setdefault("sonuc", {}).setdefault(plt, {})
            if s.get("durum") == "tamam" or s.get("deneme", 0) >= 2:
                continue
            s["deneme"] = s.get("deneme", 0) + 1
            try:
                s.update(PAYLASICI[plt](p), durum="tamam", zaman=simdi().isoformat(timespec="seconds"))
                s.pop("hata", None)
                print(f"   {plt}: tamam {s.get('link') or s.get('id')}")
            except Exception as e:  # noqa: BLE001
                hata_var = True
                s.update(durum="hata", hata=str(e)[:500])
                print(f"   {plt}: HATA {e}")
            durumlar = [p["sonuc"].get(x, {}).get("durum") for x in p["platformlar"]]
            p["durum"] = "paylasildi" if all(d == "tamam" for d in durumlar) else (
                "kismen" if any(d == "tamam" for d in durumlar) else
                ("hata" if all(p["sonuc"].get(x, {}).get("deneme", 0) >= 2 for x in p["platformlar"]) else "bekliyor"))
            kaydet(plan, f"{plt} {s['durum']}: {p['id']}", p)
    return 1 if hata_var else 0


if __name__ == "__main__":
    sys.exit(main())
