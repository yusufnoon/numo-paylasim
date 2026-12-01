"""Numo video/kapak çizici. Kullanım:
  python uretim/render.py png <in.html> <out.png>
  python uretim/render.py mp4 <in.html> <out.mp4> <saniye>
"""
import os, re, sys, subprocess, tempfile, pathlib
from playwright.sync_api import sync_playwright
KOK = pathlib.Path(__file__).resolve().parent
LOGO = {"8dcfb4d74789f77168a692bd35937eca": "numo-dikey-altin.png", "ec43c0b7421060ed99f0a54c3c7fc6d9": "numo-yatay-altin.png",
        "abb49b28209afe35248a0f1836ac5c4a": "numo-yatay-koyu.png"}

def sade_html(src):
    m = re.search(r"<helmet>(.*?)</helmet>", src, re.S)
    helmet = re.sub(r"<link[^>]*>", "", m.group(1)) if m else ""
    b = re.search(r"</helmet>(.*?)</x-dc>", src, re.S)
    body = b.group(1) if b else src
    body = body.replace("{{accent}}", "#E2C687")
    for k, v in LOGO.items():
        body = body.replace(f"/_blob/{k}", (KOK / "logo" / v).as_uri())
    fonts = "".join(f'<link rel="stylesheet" href="{(KOK / "fonts" / c).as_uri()}">' for c in ["500.css", "600.css", "500-italic.css", "600-italic.css"])
    return f'<!doctype html><html lang="tr"><head><meta charset="utf-8">{fonts}{helmet}</head><body>{body}</body></html>'

def main():
    mod, inp, out = sys.argv[1], sys.argv[2], sys.argv[3]
    tmp = pathlib.Path(tempfile.mkdtemp()) / "sayfa.html"
    tmp.write_text(sade_html(pathlib.Path(inp).read_text(encoding="utf-8")), encoding="utf-8")
    with sync_playwright() as p:
        tarayici = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None, args=["--allow-file-access-from-files"])
        s = tarayici.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        s.goto(tmp.as_uri()); s.evaluate("document.fonts.ready"); s.wait_for_timeout(400)
        if mod == "png":
            s.screenshot(path=out, clip={"x": 0, "y": 0, "width": 1080, "height": 1920})
        else:
            sure = float(sys.argv[4]); fps = 30
            kareler = pathlib.Path(tempfile.mkdtemp())
            s.evaluate("document.getAnimations().forEach(a => a.pause())")
            for i in range(int(sure * fps)):
                s.evaluate(f"document.getAnimations().forEach(a => a.currentTime = {i * 1000.0 / fps})")
                s.screenshot(path=str(kareler / f"f{i:05d}.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1920})
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(kareler / "f%05d.png"),
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
        tarayici.close()

if __name__ == "__main__":
    main()
