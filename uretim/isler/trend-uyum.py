import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../ornek'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import HEAD, TAIL, an
rows = [("1","Kumanda kavgası hiç bitmez."),("2","Birbirinizi bakıştan anlarsınız."),("3","Yanınızda susan olmaz, kahkaha çok."),
("4","Yılbaşı planı şimdiden hazırdır."),("5","Hafta sonu evde oturmak yasak."),("6","Çay, battaniye, bitmeyen ilgi."),
("7","Az konuşur, çok anlaşırsınız."),("8","Birlikte iş kursanız yürür."),("9","Herkes derdini size anlatır.")]
h = HEAD
# scene 1: hook 0-3.2
h += f'<span class="a" style="position:absolute;top:330px;left:96px;padding:14px 30px;border:2px solid #C5A15F;border-radius:60px;font-size:38px;color:#E2C687;{an(0.1,3.1)}">3 Aralık</span>'
h += f'<div class="a serif" style="position:absolute;top:470px;left:96px;right:150px;font-size:104px;line-height:1.08;font-weight:600;{an(0.25,3.1)}">Kazağını vereceğin kişiyle <i class="gold" style="font-weight:500">uyumun kaç?</i></div>'
# scene 2: calc 3.3-6.9
h += f'<div class="a" style="position:absolute;top:400px;left:96px;right:150px;font-size:50px;line-height:1.3;font-weight:500;{an(3.3,6.9)}">İkinizin doğum gününü topla.</div>'
calc = [("14 + 23 = 37",3.9),("3 + 7 = 10",4.8),("1 + 0 = 1",5.7)]
for k,(t,s) in enumerate(calc):
    big = k == 2
    h += f'<div class="a serif{" gold" if big else ""}" style="position:absolute;top:{620+k*230}px;left:96px;right:150px;font-size:{150 if big else 112}px;font-weight:600;font-variant-numeric:lining-nums;{an(s,6.9,"pop" if big else "in")}">{t}</div>'
h += f'<div class="a" style="position:absolute;top:1360px;left:96px;right:150px;font-size:38px;color:#B9B2A6;{an(6.0,6.9)}">Tek haneye inene kadar topla.</div>'
# scene 3: list 7.1-
h += f'<div class="a serif" style="position:absolute;top:250px;left:96px;right:150px;font-size:76px;font-weight:600;{an(7.0)}">Sonucunuz <i class="gold" style="font-weight:500">ne diyor?</i></div>'
for k,(n,t) in enumerate(rows):
    s = 7.35 + k*0.28
    h += f'<div class="a" style="position:absolute;top:{400+k*112}px;left:96px;right:150px;display:flex;align-items:baseline;gap:34px;{an(s)}"><span class="serif gold" style="font-size:72px;font-weight:600;width:56px;font-variant-numeric:lining-nums">{n}</span><span style="font-size:42px;line-height:1.2">{t}</span></div>'
h += f'<div class="a" style="position:absolute;top:1425px;left:96px;right:150px;font-size:42px;font-weight:600;color:#E2C687;{an(10.6)}">Sonucunu yaz, onu etiketle.</div>'
h += TAIL
open(sys.argv[1],'w').write(h); print('ok')
