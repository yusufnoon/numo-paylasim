import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../ornek')
from kagit import HEAD, TAIL, INK
h = HEAD.replace("{SURE}", "1").replace("animation:kamera 1s ease-out both;", "")
h += '<div style="position:absolute;top:300px;left:96px;right:150px"><span class="kutu" style="font-size:58px">Kâğıt kalem al</span></div>'
h += f'<div class="el" style="position:absolute;top:560px;left:250px;font-size:300px;line-height:1">2026</div>'
h += f'<div class="el" style="position:absolute;top:900px;left:250px;font-size:120px;line-height:1.05">sana ne<br>yaptı?</div>'
h += TAIL.replace("@numoapp.tr", "numo")
open(sys.argv[1], "w", encoding="utf-8").write(h)
