"""Meta Graph API ortak yardımcıları (Instagram + Facebook sayfası)."""
import os
import time
import requests

API = os.environ.get("GRAPH_API_VERSION", "v27.0")
BASE = f"https://graph.facebook.com/{API}"
PAGES_URL = os.environ.get("PAGES_URL", "https://yusufnoon.github.io/numo-paylasim")


class MetaHata(Exception):
    pass


def token():
    t = os.environ.get("META_PAGE_TOKEN", "").strip()
    if not t:
        raise MetaHata("META_PAGE_TOKEN tanımlı değil (GitHub > Settings > Secrets).")
    return t


def _cevap(r):
    try:
        j = r.json()
    except ValueError:
        raise MetaHata(f"HTTP {r.status_code}: {r.text[:300]}")
    if r.status_code >= 400 or "error" in j:
        e = j.get("error", {})
        raise MetaHata(f"{e.get('type','')} {e.get('code','')}/{e.get('error_subcode','')}: {e.get('message', r.text[:300])}")
    return j


def get(yol, **params):
    params["access_token"] = token()
    for deneme in range(3):
        r = requests.get(f"{BASE}/{yol}", params=params, timeout=60)
        if r.status_code >= 500 and deneme < 2:
            time.sleep(5)
            continue
        return _cevap(r)


def post(yol, data=None, files=None):
    data = dict(data or {})
    data["access_token"] = token()
    r = requests.post(f"{BASE}/{yol}", data=data, files=files, timeout=300)
    return _cevap(r)


_kimlik = {}


def kimlik():
    """Sayfa ve bağlı Instagram hesabının kimliklerini döndürür."""
    if not _kimlik:
        tur = "sayfa anahtarı (süresiz)"
        try:
            j = get("me", fields="id,name,instagram_business_account{id,username}")
        except MetaHata:
            tur = "kullanıcı anahtarı (süreli, sayfa anahtarıyla değiştirilmeli)"
            # Kullanıcı / sistem kullanıcısı anahtarı verilmişse sayfa anahtarına geç.
            hesaplar = get("me/accounts", fields="id,name,access_token,instagram_business_account{id,username}").get("data", [])
            j = next((h for h in hesaplar if "numo" in h.get("name", "").lower()), hesaplar[0] if hesaplar else None)
            if not j:
                raise MetaHata("Anahtarın erişebildiği bir Facebook sayfası yok.")
            os.environ["META_PAGE_TOKEN"] = j["access_token"]
        ig = j.get("instagram_business_account") or {}
        if not ig.get("id"):
            raise MetaHata("Sayfaya bağlı Instagram işletme hesabı bulunamadı.")
        _kimlik.update(anahtar=tur, page_id=j["id"], page_name=j.get("name"), ig_id=ig["id"], ig_user=ig.get("username"))
    return _kimlik


def medya_url(yol):
    return f"{PAGES_URL}/medya/{yol}"
