"""4:5 bir görseli öğeleri sırayla beliren 9:16 müzikli reels'e çevirir.

Kullanım:
  python uretim/gorsel_reels.py uretim/gorsel-reels/sohbet-dmv.json

İş dosyası:
  {"gorsel": "03-12/sohbet-dmv.jpg",        # docs/medya altından
   "cikti": "03-12/sohbet-dmv",              # -> docs/medya/<cikti>.mp4 ve <cikti>-kapak.jpg
   "sure": 12, "muzik": "akis", "ust": 230,  # görselin 1920'lik karede üst boşluğu
   "ogeler": [{"kutu": [x0, y0, x1, y1], "t": 1.0, "ornek_x": 945}, ...]}

Her öğe t saniyesine kadar gizlidir (yeri her satırda ornek_x sütunundaki renkle doldurulur,
varsayılan x0-4), sonra 0,35 sn'de aşağıdan kayarak belirir. Kare boyunca hafif yakınlaşma olur.
Görselin üstü ve altı ilk/son satır uzatılarak 1080x1920'ye tamamlanır.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

KOK = pathlib.Path(__file__).resolve().parent
MEDYA = KOK.parent / "docs" / "medya"
W, H, FPS = 1080, 1920, 30
GIRIS, KAYMA, YAKINLASMA = 0.35, 28, 0.035


def yumusak(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def main(is_yolu):
    j = json.loads(pathlib.Path(is_yolu).read_text(encoding="utf-8"))
    gorsel = np.asarray(Image.open(MEDYA / j["gorsel"]).convert("RGB"))
    gh, gw = gorsel.shape[:2]
    ust = j.get("ust", (H - gh) // 2)
    sure = float(j.get("sure", 12))

    # 9:16 tuval: görsel + üst/alt satır uzatma
    tuval = np.empty((H, W, 3), np.uint8)
    tuval[:ust] = gorsel[0]
    tuval[ust:ust + gh] = gorsel
    tuval[ust + gh:] = gorsel[-1]

    # Öğelerin gizlendiği taban
    taban = tuval.copy()
    ogeler = []
    for o in j["ogeler"]:
        x0, y0, x1, y1 = o["kutu"]
        y0 += ust
        y1 += ust
        ox = o.get("ornek_x", x0 - 4)
        parca = tuval[y0:y1, x0:x1].copy()
        taban[y0:y1, x0:x1] = tuval[y0:y1, ox:ox + 1]
        ogeler.append((x0, y0, x1, y1, float(o["t"]), parca))

    tmp = pathlib.Path(tempfile.mkdtemp())
    ham = tmp / "ham.mp4"
    ff = subprocess.Popen(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(ham)],
        stdin=subprocess.PIPE)
    son_kare = None
    for i in range(int(sure * FPS)):
        t = i / FPS
        kare = taban.copy()
        for x0, y0, x1, y1, bas, parca in ogeler:
            if t < bas:
                continue
            a = yumusak((t - bas) / GIRIS)
            dy = int(round((1 - a) * KAYMA))
            hedef = kare[y0 + dy:y1 + dy, x0:x1]
            p = parca[:hedef.shape[0]]
            kare[y0 + dy:y0 + dy + p.shape[0], x0:x1] = (p * a + hedef[:p.shape[0]] * (1 - a)).astype(np.uint8)
        son_kare = kare
        z = 1 + YAKINLASMA * (t / sure)
        if z > 1.0005:
            img = Image.fromarray(kare)
            cw, ch = W / z, H / z
            img = img.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
            kare = np.asarray(img)
        ff.stdin.write(kare.tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg hata verdi")

    cikti = MEDYA / f"{j['cikti']}.mp4"
    af = "anull" if abs(sure - 12) < 0.05 else f"afade=t=out:st={max(0, sure - 0.6)}:d=0.6"
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(ham), "-stream_loop", "-1",
                    "-i", str(KOK / "muzik" / f"{j.get('muzik', 'gece')}.m4a"), "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-t", str(sure), "-movflags", "+faststart",
                    str(cikti)], check=True)
    Image.fromarray(son_kare).save(MEDYA / f"{j['cikti']}-kapak.jpg", quality=92)
    print("hazır:", cikti.relative_to(MEDYA))


if __name__ == "__main__":
    for yol in sys.argv[1:]:
        main(yol)
