import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../ornek')
from kagit import HEAD, TAIL, yazi, kutu, daire
SURE = 14
h = HEAD.replace("{SURE}", str(SURE))
# 0-2.8: kanca (POV)
h += kutu("POV: Yılbaşı sofrası kuruldu.", 250, 0.1, 2.8, boy=50)
h += kutu("Kimin görevi ne? Doğduğun gün söylüyor.", 360, 0.7, 2.8, boy=42)
h += yazi("31 Aralık", 700, 250, 0.4, 1.0, boy=150, cikis=2.8)
h += yazi("23:59", 900, 330, 1.3, 0.6, boy=130, cikis=2.8)
# 2.9-5.6: hesap
h += kutu("Doğduğun günün rakamlarını topla.", 250, 2.9, 5.6)
h += yazi("Örnek: ayın 28'i", 600, 250, 3.1, 0.7, cikis=5.6)
h += yazi("2 + 8 = 10 → 1 + 0 =", 705, 250, 3.8, 1.0, cikis=5.6)
h += yazi("1", 685, 840, 4.8, 0.2, boy=120, cikis=5.6)
h += f'<div style="animation:sil .4s linear 5.6s forwards">{daire(888, 752, 64, 72, 5.0, .5)}</div>'
# 5.7-12.4: görevler
h += yazi("Sofradaki görevin:", 290, 250, 5.7, 0.7, boy=80)
satirlar = ["Geri sayımı başlatan.", "Küsleri barıştıran.", "Masayı kahkahaya boğan.",
            "Sofrayı ilk kuran.", "Gece yarısı plan değiştiren.", "Herkesin tabağını dolduran.",
            "Balkonda derin sohbet açan.", "Hesabı çoktan ödemiş olan.", "Herkese hediye getiren."]
for k, s in enumerate(satirlar):
    h += yazi(f"{k+1} · {s}", 404 + k * 102, 250, 6.4 + k * 0.6, 0.5, boy=54)
h += kutu("Masada kim eksik? Etiketle.", 1365, 12.3)
h += TAIL
open(sys.argv[1], "w", encoding="utf-8").write(h)
