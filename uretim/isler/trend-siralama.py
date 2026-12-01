import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../ornek'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import HEAD, TAIL, an
rank = [("8","Asla geri adım atmaz."),("1","Fikrini değiştirmek? Zor."),("4","Kural kuraldır."),("7","Susar ama ikna olmaz."),
("5","Bugün ikna, yarın vazgeçer."),("9","Haklıysan hak verir."),("3","Tartışmayı şakaya çevirir."),("6","Kırılmasın diye susar."),("2","Sen nasıl istersen.")]
h = HEAD
h += f'<div class="a serif" style="position:absolute;top:300px;left:96px;right:150px;font-size:110px;line-height:1.05;font-weight:600;{an(0.1,2.9)}">En inatçı sayı <i class="gold" style="font-weight:500">hangisi?</i></div>'
h += f'<div class="a" style="position:absolute;top:720px;left:96px;right:150px;font-size:44px;line-height:1.35;color:#CFC6B8;{an(0.7,2.9)}">Önce kendi sayını bul:<br>doğduğun günün rakamlarını topla.<br><span class="gold">26 → 2 + 6 = 8</span></div>'
h += f'<div class="a serif" style="position:absolute;top:240px;left:96px;right:150px;font-size:66px;font-weight:600;{an(3.0)}">En inatçıdan <i class="gold" style="font-weight:500">en uysala</i></div>'
# reveal from 9th to 1st
for pos,(n,t) in enumerate(rank):
    s = 3.4 + (8-pos)*0.72
    top = 400 + pos*110
    first = pos == 0
    extra = ";animation-name:pop" if first else ""
    h += f'<div class="a" style="position:absolute;top:{top}px;left:96px;right:150px;display:flex;align-items:baseline;gap:28px;{an(s,None,"pop" if first else "in")}"><span style="font-size:34px;color:#8C8A86;width:52px">{pos+1}.</span><span class="serif gold" style="font-size:{92 if first else 70}px;font-weight:600;width:70px;font-variant-numeric:lining-nums;{"animation:glow 1.6s ease-in-out "+str(s+0.6)+"s 3" if first else ""}">{n}</span><span style="font-size:{44 if first else 40}px;line-height:1.2;{"font-weight:600" if first else ""}">{t}</span></div>'
h += f'<div class="a" style="position:absolute;top:1410px;left:96px;right:150px;font-size:44px;font-weight:600;color:#E2C687;{an(10.6)}">Sen kaçıncı sıradasın? İtirazlar yoruma.</div>'
h += TAIL
open(sys.argv[1],'w').write(h); print('ok')
