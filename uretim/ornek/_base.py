HEAD = """<!doctype html><html lang="tr"><head><meta charset="utf-8"></head><body><x-dc><helmet><style>
body{margin:0;background:#0D0F16}
@keyframes in{0%{opacity:0;transform:translateY(36px)}100%{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(1.25)}100%{opacity:1;transform:none}}
@keyframes out{0%{opacity:1}100%{opacity:0}}
@keyframes glow{0%,100%{text-shadow:0 0 0 rgba(226,198,135,0)}50%{text-shadow:0 0 60px rgba(226,198,135,.55)}}
.a{opacity:0}
.serif{font-family:'Playfair Display',Georgia,serif}
.gold{color:#E2C687}
</style></helmet>
<div style="width:1080px;height:1920px;position:relative;overflow:hidden;background:#0D0F16;font-family:Inter,system-ui,sans-serif;color:#F4EADC">
"""
TAIL = """<span style="position:absolute;left:96px;bottom:390px;font-size:30px;color:#8C8A86;letter-spacing:.02em">@numoapp.tr</span>
</div></x-dc></body></html>"""
def an(start, end=None, kind='in', dur=.6):
    s = f"animation:{kind} {dur}s cubic-bezier(.16,.8,.24,1) {start}s both"
    if end is not None: s += f",out .35s linear {end}s forwards"
    return s
