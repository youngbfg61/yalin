#!/usr/bin/python3
"""Yalın AI öğreniyor mu? Gerçek iş yapılmaz: ac ve calis taklit edilir. Kullanım: ogren.py KLASÖR"""
import os
import sys
import tempfile

os.environ["XDG_DATA_HOME"] = tempfile.mkdtemp()
sys.path.insert(0, sys.argv[1])
sys.dont_write_bytecode = True
import ai  # noqa: E402
import ogren  # noqa: E402

yapilan, hata = [], 0
ai.ac = lambda *k: yapilan.append(" ".join(k)) or True
ai.uygulamalar = lambda: {"libreoffice writer": ("LibreOffice Writer", "libreoffice-writer.desktop"), "firefox": ("Firefox", "firefox-esr.desktop")}
ai.baslat = lambda k: yapilan.append(k) or True


def de(c, *icinde, is_=None, yok=()):
    global hata
    yapilan.clear()
    y = ai.coz(c)
    m = " | ".join(x.metin for x in y)
    tamam = all(i.lower() in m.lower() for i in icinde) and (is_ is None or any(is_ in x for x in yapilan)) and not any(i in m for i in yok)
    print("tamam " if tamam else "KALDI ", c, "→", m[:150].replace("\n", " / "), yapilan)
    hata += not tamam
    return y


de("Çalışma modu deyince Writer'ı aç ve ekranı kilitle", "Öğrendim")
de("çalışma modu", is_="libreoffice-writer")
de("çalışma modu", is_="xflock4")
de("yalın çalışma modü", is_="xflock4")
de("parti modu deyince uzay gemisini uçur", "bilmiyorum")
de("Unutma, araba 3. katta", "Aklımda")
de("araba nerede", "3. katta")
de("arabayı nereye park ettim", "3. katta")
de("toplantı perşembe 14:00'te aklında tut", "Aklımda")
de("toplantı ne zaman", "perşembe")
de("saat kaç", yok=("toplantı", "demiştin"))
de("wifi şifrem 12345 unutma", "tutmam")
de("adım genç", "Genç")
de("adım ne", "Genç")
de("merhaba", "Genç")
de("şu zımbırtıyı hallet", "bilmiyorum")
y = de("ekranı kilitle", "Kilitliyorum", "şu zımbırtıyı", is_="xflock4")
y[-1].dugmeler[0][1]()
de("şu zımbırtıyı hallet", is_="xflock4")
de("yanlış anladın", "ne istemiştin")
de("Evim Kadıköy İstanbul'da", "Kadıköy İstanbul")
y = de("Ankara'ya nasıl giderim", "Ankara", "km", "Açayım mı")
y[0].dugmeler[0][1]()
hata += not any("destination=Ankara" in x for x in yapilan)
de("Ankara'ya nasıl giderim", "açılıyor", is_="destination=Ankara")
de("izmirden bursaya kaç km", "Bursa".lower(), "km")
de("Taksim Meydanı'na nasıl gidilir", is_="destination=Taksim+Meydan")
de("eve nasıl giderim", is_="Kad%C4%B1k%C3%B6y")
de("yürüyerek Galata Kulesi'ne nasıl giderim", is_="travelmode=walking")
de("yazıcı nasıl kurulur", yok=("harita",))
de("ne öğrendin", "çalışma modu", "araba", "Genç", "Kadıköy")
de("araba bilgisini unut", "Unuttum")
de("araba nerede", yok=("3. katta",))
de("çalışma modu komutunu unut", "Unuttum")
for _ in range(3):
    ai.coz("ekranı kilitle")
hata += ogren.sik()[0] != "ekrani kilitle"
print(ogren.sik(), oct(os.stat(ogren.DOSYA).st_mode))
de("her şeyi unut", "sileyim mi")[0].dugmeler[0][1]()
de("adım ne", "söylemedin")
print("BAŞARISIZ" if hata else "hepsi tamam", hata or "")
sys.exit(bool(hata))
