#!/usr/bin/python3
"""Windows'tan Taşın sahte bir Windows diskinde doğru çalışıyor mu? Kullanım: tasin.py MODÜL_KLASÖRÜ"""
import json
import os
import sys
import tempfile

t = tempfile.mkdtemp()
os.environ["HOME"] = t + "/ev"
os.makedirs(t + "/ev")
sys.path.insert(0, sys.argv[1])
sys.dont_write_bytecode = True
import tasin  # noqa: E402

W = t + "/win"


def yaz(y, m="x"):
    os.makedirs(os.path.dirname(W + y), exist_ok=True)
    with open(W + y, "w", encoding="utf-8") as f:
        f.write(m)


for y in ("/Users/Public/Desktop/a.txt", "/Users/Ayşe/NTUSER.DAT", "/Users/Ayşe/Desktop/İş listesi.txt", "/Users/Ayşe/Desktop/Chrome.lnk", "/Users/Ayşe/Desktop/desktop.ini",
          "/Users/Ayşe/Documents/Kira/Sözleşme.docx", "/Users/Ayşe/OneDrive/Belgeler/cv.pdf", "/Users/Ayşe/Pictures/tatil.jpg", "/Program Files/VideoLAN/vlc.exe", "/Program Files/Google/Chrome/x",
          "/Program Files (x86)/Steam/steam.exe", "/Program Files/Adobe/Adobe Photoshop 2024/x"):
    yaz(y, "içerik " + y)
yaz("/Users/Ayşe/AppData/Local/Google/Chrome/User Data/Default/Bookmarks", json.dumps({"roots": {"bookmark_bar": {"type": "folder", "name": "Çubuk", "children": [
    {"type": "url", "name": "Haberler & Spor", "url": "https://ornek.com/?a=1&b=2"}, {"type": "folder", "name": "İş", "children": [{"type": "url", "name": "Posta", "url": "https://posta.example/"}]}]}, "sync_transaction_version": "1"}}))
os.symlink(W + "/Users/Ayşe/Pictures", W + "/Users/Ayşe/Documents/My Pictures")
hata = []


def k(ad, tamam):
    print("tamam " if tamam else "KALDI ", ad)
    if not tamam:
        hata.append(ad)


ev = tasin.kullanicilar(W)
k("kullanıcı", [os.path.basename(x) for x in ev] == ["Ayşe"])
ev = ev[0]
k("ölçme", tasin.olc(ev, "belgeler")[0] == 2 and tasin.olc(ev, "masaustu")[0] == 1)
top = []
s = tasin.kopyala(ev, [x[0] for x in tasin.KLASORLER], lambda b, a: top.append(b), lambda: False)
k("kopya", s[0] == 4 and not s[2])
k("yerinde", os.path.exists(t + "/ev/Belgeler/Windows'tan/Kira/Sözleşme.docx") or any("Sözleşme.docx" in f for _d, _a, f in os.walk(t + "/ev")))
s2 = tasin.kopyala(ev, ["belgeler", "resimler"], lambda b, a: None, lambda: False)
k("ikinci kez kopyalamaz", s2[:2] == (0, 3))
y = os.path.join(tasin.hedef("belgeler"), "cv.pdf")
with open(y, "w", encoding="utf-8") as f:
    f.write("kullanıcının değiştirdiği")
s3 = tasin.kopyala(ev, ["belgeler"], lambda b, a: None, lambda: False)
with open(y, encoding="utf-8") as f:
    k("üzerine yazmaz", f.read() == "kullanıcının değiştirdiği" and os.path.exists(y.replace("cv.pdf", "cv (Windows).pdf")))
yi = tasin.yer_imleri(ev)
k("yer imleri", tasin.say(yi.get("Chrome", [])) == 2)
tasin.html_yaz(yi, t + "/y.html")
k("html", "a=1&amp;b=2" in open(t + "/y.html", encoding="utf-8").read())
k("programlar", {x[0] for x in tasin.programlar(W, ev)} == {"VLC", "Google Chrome", "Steam", "Photoshop"})
print("BAŞARISIZ" if hata else "hepsi tamam", hata or "")
sys.exit(bool(hata))
