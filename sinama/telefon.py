#!/usr/bin/python3
"""Telefon sunucusunun güvenliği ve aktarımı. Kullanım: telefon.py MODÜL_KLASÖRÜ"""
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request

sys.path.insert(0, sys.argv[1])
sys.dont_write_bytecode = True
import telefon  # noqa: E402

t = tempfile.mkdtemp()
olaylar, hata, tuslar = [], [], []
s = telefon.Sunucu(t + "/gelen", lambda *o: olaylar.append(o), 18765)
s.xdo = tuslar.append
B = f"http://127.0.0.1:18765/{s.kod}"


def iste(yol, veri=None, cerez="", kok=B, **b):
    r = urllib.request.Request(kok + yol, veri, {"Cookie": cerez, **({"X-Yalin": "1"} if veri is not None else {}), **{k.replace("_", "-"): v for k, v in b.items()}})
    try:
        with urllib.request.urlopen(r, timeout=5) as y:
            return y.status, y.read(), y.headers
    except urllib.error.HTTPError as h:
        return h.code, h.read(), h.headers


def k(ad, tamam):
    print("tamam " if tamam else "KALDI ", ad)
    if not tamam:
        hata.append(ad)


k("yanlış adres 404", iste("/", kok="http://127.0.0.1:18765/yanlis")[0] == 404 and iste("", kok="http://127.0.0.1:18765/")[0] == 404)
_d, g, h = iste("/", User_Agent="Mozilla/5.0 (Linux; Android 15; Pixel 9) Chrome")
c = h["Set-Cookie"].split(";")[0]
k("sayfa ve onay sorusu", b"Yal\xc4\xb1n" in g and olaylar[-1][0] == "sor" and olaylar[-1][2] == "Pixel 9")
k("onaysız gönderemez", iste("/yukle?ad=a.txt", b"x", c)[0] == 403 and iste("/kumanda", b'{"t":"sol"}', c)[0] == 403)
no = s.ekle(__file__)
k("onaysız göremez", json.loads(iste("/durum", cerez=c)[1])["dosyalar"] == [] and iste(f"/indir/{no}", cerez=c)[0] == 403)
k("çerezsiz giremez", iste("/durum")[0] == 403 and iste("/pano", b"x")[0] == 403)
s.onayla(olaylar[-1][1], True)
k("onaylı görür", len(json.loads(iste("/durum", cerez=c)[1])["dosyalar"]) == 1)
k("indirme", iste(f"/indir/{no}", cerez=c)[1] == open(__file__, "rb").read())
buyuk = os.urandom(3_000_000)
k("yükleme", iste("/yukle?ad=tatil%20foto.jpg", buyuk, c)[0] == 200 and open(t + "/gelen/tatil foto.jpg", "rb").read() == buyuk)
iste("/yukle?ad=tatil%20foto.jpg", b"iki", c)
k("aynı ad ezilmez", open(t + "/gelen/tatil foto (2).jpg", "rb").read() == b"iki")
for ad in ("../../kotu.txt", "..%5C..%5Ckotu.txt", "/etc/passwd", ".bashrc", "%00"):
    iste("/yukle?ad=" + ad, b"k", c)
k("klasör dışına yazamaz", not os.path.exists(t + "/kotu.txt") and set(os.listdir(t)) == {"gelen"} and not [x for x in os.listdir(t + "/gelen") if x.startswith(".")])
k("başka siteden gelen istek reddedilir", iste("/pano", b"x", c, X_Yalin="0")[0] == 403)
k("pano", iste("/pano", "şifre değil".encode(), c)[0] == 200 and olaylar[-1][:2] == ("pano", "şifre değil"))
iste("/kumanda", b'{"t":"git","x":5,"y":-3,"k":0}', c)
iste("/kumanda", b'{"t":"sol"}', c)
k("kumanda", tuslar == ["mousemove_relative -- 5 -3", "click 1"])
k("bozuk kumanda", iste("/kumanda", b'{"t":"exec rm"}', c)[0] == 400 and iste("/kumanda", b'[]', c)[0] == 400 and iste("/kumanda", b'{"t":"git","x":"1; rm"}', c)[0] == 400)
s.kumanda = False
k("kumanda kapatılabilir", iste("/kumanda", b'{"t":"sol"}', c)[0] == 404)
s.kapat()
time.sleep(.2)
print("BAŞARISIZ" if hata else "hepsi tamam", hata or "")
sys.exit(bool(hata))
