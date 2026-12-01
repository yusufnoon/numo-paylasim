"""uretim/isler/*.json içindeki taslak işleri videoya çevirir -> docs/taslak/
İş dosyası: {"ad": "trend-uyum", "sablon": "uretim/isler/trend-uyum.py", "sure": 14, "muzik": "sabah",
             "kapak": {...kapak.py json...}, "metin": "açıklama", "baslik": "kısa ad"}"""
import json, pathlib, subprocess, sys
KOK = pathlib.Path(__file__).resolve().parent; DEPO = KOK.parent; CIKTI = DEPO / "docs" / "taslak"; CIKTI.mkdir(parents=True, exist_ok=True)
def calis(*a): subprocess.run([str(x) for x in a], check=True)
yeni = []
for is_ in sorted((KOK / "isler").glob("*.json")):
    j = json.loads(is_.read_text(encoding="utf-8")); ad = j["ad"]
    if (CIKTI / f"{ad}.mp4").exists() and "--hepsi" not in sys.argv: continue
    tmp = CIKTI / f".{ad}"; tmp.mkdir(exist_ok=True)
    calis(sys.executable, DEPO / j["sablon"], tmp / "video.html")
    calis(sys.executable, KOK / "render.py", "mp4", tmp / "video.html", tmp / "ham.mp4", j["sure"])
    sure = float(j["sure"]); af = "anull" if abs(sure - 12) < 0.05 else f"afade=t=out:st={max(0, sure - 0.6)}:d=0.6"
    calis("ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", tmp / "ham.mp4", "-stream_loop", "-1", "-i", KOK / "muzik" / f"{j.get('muzik', 'gece')}.m4a",
          "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-t", str(sure), "-movflags", "+faststart", CIKTI / f"{ad}.mp4")
    if j.get("kapak_sablon"):
        calis(sys.executable, DEPO / j["kapak_sablon"], tmp / "kapak.html")
    else:
        calis(sys.executable, KOK / "kapak.py", json.dumps(j["kapak"], ensure_ascii=False), tmp / "kapak.html")
    calis(sys.executable, KOK / "render.py", "png", tmp / "kapak.html", CIKTI / f"kapak-{ad}.png")
    calis("ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", CIKTI / f"kapak-{ad}.png", "-q:v", "2", CIKTI / f"kapak-{ad}.jpg")
    for f in tmp.iterdir(): f.unlink()
    tmp.rmdir(); yeni.append(ad); print("hazır:", ad)
print("yeni taslak:", yeni or "yok")
