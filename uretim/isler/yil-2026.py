import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../ornek')
from kagit import HEAD, TAIL, yazi, kutu, daire
SURE = 15
h = HEAD.replace("{SURE}", str(SURE))
# 0-3: kanca
h += kutu("2026 sana ne yaptı?", 250, 0.15, 3.0, boy=64)
h += kutu("Kâğıt kalem al, 10 saniye sürüyor.", 380, 0.9, 3.0)
h += yazi("2026", 760, 330, 0.5, 1.2, boy=300, cikis=3.0)
# 3-7.8: hesap
h += kutu("Doğum gününü, ayını ve 2026'yı rakam rakam topla.", 250, 3.1, 7.8)
h += yazi("Örnek: 6 Nisan", 600, 250, 3.3, 0.8, cikis=7.8)
h += yazi("6 + 4 + 2 + 0 + 2 + 6 = 20", 705, 250, 4.2, 1.4, cikis=7.8)
h += yazi("2 + 0 =", 810, 250, 5.8, 0.6, cikis=7.8)
h += yazi("2", 790, 520, 6.4, 0.25, boy=120, cikis=7.8)
h += f'<div style="animation:sil .4s linear 7.8s forwards">{daire(550, 865, 95, 85, 6.7)}</div>'
# 7.9-13: sonuçlar
h += yazi("2026 senin için…", 290, 250, 8.0, 0.8, boy=80)
satirlar = ["Yeni bir sayfa açtığın yıl.", "Sabrının sınandığı yıl.", "Sesini en çok duyurduğun yıl.",
            "Kimse görmese de temel attığın yıl.", "Hiçbir planın tutmadığı yıl.", "Herkesin yükünü taşıdığın yıl.",
            "En çok kendinle konuştuğun yıl.", "Emeğinin hesabını sorduğun yıl.", "Bir şeyleri bıraktığın yıl."]
for k, s in enumerate(satirlar):
    h += yazi(f"{k+1} · {s}", 404 + k * 102, 250, 8.9 + k * 0.42, 0.38, boy=54)
h += kutu("Seninki kaç çıktı? Yoruma yaz.", 1365, 13.0)
h += TAIL
open(sys.argv[1], "w", encoding="utf-8").write(h)
