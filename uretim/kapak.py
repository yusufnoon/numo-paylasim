"""Kapak sayfası üretir: python uretim/kapak.py '<json>' <out.html>
json: {"ust": "...", "buyuk": "?", "size": 760, "baslik": "Uyumunuz <i>kaç?</i>"}"""
import json, sys
TPL = '''<!doctype html><html lang="tr"><head><meta charset="utf-8"></head><body><x-dc>
<helmet><style>body{{margin:0;background:#0D0F16}} i{{font-weight:500;color:#E2C687}}</style></helmet>
<div style="width:1080px;height:1920px;box-sizing:border-box;position:relative;overflow:hidden;background:#0D0F16;font-family:Inter,system-ui,sans-serif;color:#F4EADC">
  <div style="position:absolute;top:300px;left:0;width:1080px;display:flex;justify-content:center">
    <span style="font-size:42px;font-weight:600;color:#F4EADC;border:2px solid rgba(226,198,135,.55);border-radius:999px;padding:16px 34px">{ust}</span></div>
  <div style="position:absolute;top:400px;left:0;width:1080px;height:820px;display:flex;align-items:center;justify-content:center;font-family:'Playfair Display',Georgia,serif;font-variant-numeric:lining-nums;font-size:{size}px;line-height:1;font-weight:600;color:#E2C687">{buyuk}</div>
  <div style="position:absolute;top:1230px;left:90px;right:90px;text-align:center;font-family:'Playfair Display',Georgia,serif;font-size:96px;line-height:1.06;font-weight:600">{baslik}</div>
  <img src="/_blob/ec43c0b7421060ed99f0a54c3c7fc6d9" alt="Numo" style="position:absolute;top:1560px;left:430px;width:220px;height:64px;object-fit:contain;opacity:.9">
</div></x-dc></body></html>'''
d = json.loads(sys.argv[1]); d.setdefault("size", 600)
open(sys.argv[2], "w", encoding="utf-8").write(TPL.format(**d))
