"""Kâğıt / defter görünümü için ortak parçalar (krem çizgili kâğıt, mavi mürekkep el yazısı, TikTok tarzı yazı kutuları)."""
INK = "#1F2E5A"
HEAD = """<!doctype html><html lang="tr"><head><meta charset="utf-8"></head><body><x-dc><helmet><style>
body{margin:0;background:#EFE6D6}
@keyframes yaz{0%{clip-path:inset(-20% 100% -20% 0)}100%{clip-path:inset(-20% -2% -20% 0)}}
@keyframes cik{0%{opacity:0;transform:translateY(24px) scale(.96)}100%{opacity:1;transform:none}}
@keyframes sil{0%{opacity:1}100%{opacity:0}}
@keyframes ciz{0%{stroke-dashoffset:1}100%{stroke-dashoffset:0}}
@keyframes kamera{0%{transform:scale(1.05) rotate(-.7deg)}100%{transform:scale(1) rotate(0deg)}}
.el{font-family:Caveat,cursive;font-weight:700;color:""" + INK + """;white-space:nowrap}
.kutu{display:inline-block;background:#fff;color:#111;font-family:Inter,system-ui,sans-serif;font-weight:600;border-radius:14px;padding:12px 22px;box-shadow:0 6px 18px rgba(0,0,0,.12);line-height:1.25}
</style></helmet>
<div style="width:1080px;height:1920px;position:relative;overflow:hidden;background:#EFE6D6">
<div style="position:absolute;inset:-60px;animation:kamera {SURE}s ease-out both;
 background:
  radial-gradient(ellipse at 50% 45%, rgba(255,255,255,.0) 55%, rgba(80,60,30,.22) 100%),
  repeating-linear-gradient(180deg, transparent 0 101px, rgba(98,128,182,.30) 101px 103px),
  linear-gradient(90deg, transparent 0 196px, rgba(205,90,90,.45) 196px 199px, transparent 199px),
  #F4EDE0">
<svg width="1200" height="2040" style="position:absolute;inset:0;opacity:.18;mix-blend-mode:multiply"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .28  0 0 0 0 .2  0 0 0 .9 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>
</div>
"""
TAIL = """<span class="el" style="position:absolute;left:250px;bottom:400px;font-size:40px;opacity:.7">@numoapp.tr</span>
</div></x-dc></body></html>"""

def yazi(metin, top, left, bas, sure, boy=72, cikis=None, ekstra=""):
    """El yazısı satırı: soldan sağa yazılıyormuş gibi açılır."""
    an = f"animation:yaz {sure}s steps({max(8, int(sure * 30))}) {bas}s both"
    if cikis is not None: an += f",sil .4s linear {cikis}s forwards"
    return f'<div class="el" style="position:absolute;top:{top}px;left:{left}px;font-size:{boy}px;{an};{ekstra}">{metin}</div>'

def kutu(metin, top, bas, cikis=None, boy=46, left=96):
    an = f"animation:cik .45s cubic-bezier(.16,.8,.24,1) {bas}s both"
    if cikis is not None: an += f",sil .3s linear {cikis}s forwards"
    return f'<div style="position:absolute;top:{top}px;left:{left}px;right:150px;{an}"><span class="kutu" style="font-size:{boy}px">{metin}</span></div>'

def daire(cx, cy, rx, ry, bas, sure=.6):
    return (f'<svg style="position:absolute;left:{cx-rx-20}px;top:{cy-ry-20}px" width="{2*rx+40}" height="{2*ry+40}">'
            f'<ellipse cx="{rx+20}" cy="{ry+20}" rx="{rx}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" '
            f'pathLength="1" stroke-dasharray="1" style="animation:ciz {sure}s ease-out {bas}s both" transform="rotate(-8 {rx+20} {ry+20})"/></svg>')
