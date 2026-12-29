#!/usr/bin/python3
"""Kurulu 1.2 diskinde sınamalar. Kullanım (root): senaryo.py AD TABAN.qcow2"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from makine import SONUC, Makine, ajan_koy, kontrol  # noqa: E402

OLC = r"""free -m; echo; swapon --show; echo; ps -eo pss:9,rss:9,user:10,args --sort=-pss | cut -c1-150 | head -45
echo; echo "kullanıcı süreçleri PSS toplamı: $(ps -u genc -o pss= | awk '{t+=$1}END{print int(t/1024)}') MB"
systemctl list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\n' ' '"""


def giris(m, bekle=60):
    time.sleep(45)
    m.resim("giris-ekrani")
    m.hazir_bekle()
    time.sleep(8)
    m.yaz("deneme1\n")
    time.sleep(bekle)


def olc(taban):
    """Yeni sürüm 2 GB'ta nasıl: boşta, her günkü işte ve zorlanınca."""
    m = Makine(taban, 2048)
    m.hazir_bekle()
    m.calistir("until curl -sSf -o /tmp/y.deb http://10.0.2.2:8000/$(curl -s http://10.0.2.2:8000/Packages | sed -n 's/^Filename: //p'); do sleep 2; done; "
               "apt-get -qq -o DPkg::Lock::Timeout=300 update; DEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confold /tmp/y.deb 2>&1 | tail -4", sure=900)
    m.kapat()
    m = Makine(taban, 2048)
    giris(m, 120)
    m.bas("alt+f4")
    time.sleep(3)
    m.resim("o1-masaustu")
    m.calistir(OLC)
    # Site için Çınar temasının resimleri
    for ek, koyu in (("", "default"), ("-koyu", "prefer-dark")):
        m.calistir(f"pkill -f '[b]in/gorunum'; xfconf-query -c xsettings -p /Net/ThemeName -s Yalin-cinar{ek}; xfconf-query -c xfwm4 -p /general/theme -s Yalin-cinar{ek}; "
                   f"printf '/usr/share/backgrounds/dagitim/cinar{ek}.png\\n5\\n' > ~/.config/dagitim-duvar; gorunum --oturum; (gorunum >/dev/null 2>&1 &); sleep 8", "genc")
        m.resim("site-cinar" + ek, True)
    m.calistir("pkill -f '[b]in/gorunum'; sleep 2", "genc")
    m.calistir("sysctl vm.swappiness vm.page-cluster; ls /etc/xdg/autostart; systemctl --failed --no-legend")
    kontrol("Boşta 600 MB altı", int(oku(m, "free -m | awk '/^Mem/{print $3}'")) < 600)
    m.calistir("(firefox https://tr.wikipedia.org/wiki/T%C3%BCrkiye https://www.debian.org >/dev/null 2>&1 &) ; sleep 45", "genc", 90)
    m.calistir("(libreoffice --writer >/dev/null 2>&1 &) ; sleep 40", "genc", 90)
    m.resim("o2-writer")
    m.calistir("free -m; swapon --show; cat /proc/pressure/memory")
    kontrol("Firefox ve Writer açık", not m.calistir("pgrep soffice.bin && pgrep firefox | head -1")[0])
    m.calistir("(gnome-software >/dev/null 2>&1 &) ; sleep 60", "genc", 90)
    m.resim("o3-merkez")
    m.calistir("free -m; ps -eo pss,args --sort=-pss | cut -c1-100 | grep -iE 'software|packagekit' | head -5")
    m.bas("alt+f4")
    time.sleep(20)
    m.calistir("echo KAPANINCA; ps -eo pss,etimes,args --sort=-pss | cut -c1-100 | grep -iE 'software|packagekit' | head -5")
    # Zorla: 12 ağır sekme daha
    m.calistir("for s in https://www.ntv.com.tr https://www.trthaber.com https://www.hurriyet.com.tr https://www.sahibinden.com https://www.trendyol.com "
               "https://www.youtube.com https://github.com https://www.hepsiburada.com https://www.bbc.com/turkce https://www.openstreetmap.org "
               "https://en.wikipedia.org/wiki/Istanbul https://www.reddit.com; do firefox --new-tab $s >/dev/null 2>&1; sleep 7; done; sleep 20", "genc", 300)
    m.resim("o4-zor")
    m.calistir("free -m; swapon --show; cat /proc/pressure/memory; uptime; journalctl -b --no-pager | grep -iE 'earlyoom.*sending|out of memory|killed process' | tail")
    kontrol("Zorlanınca Firefox ayakta", not m.calistir("pgrep -x firefox-esr | head -1 | grep .")[0])
    kontrol("Zorlanınca Writer ayakta", not m.calistir("pgrep soffice.bin")[0])
    kontrol("Zorlanınca masaüstü ayakta", not m.calistir("pgrep xfce4-panel && pgrep xfwm4 && pgrep xfdesktop")[0])
    b = time.time()
    m.calistir("timeout 30 thunar >/dev/null 2>&1 & sleep 5", "genc")
    m.resim("o5-dosyalar")
    print("yanıt süresi", round(time.time() - b, 1))
    m.kapat()


def oku(m, komut, kim=""):
    return m.calistir(komut, kim)[1].strip()


def guncelle(taban):
    """1.2'den yeni sürüme Güncelleme Yöneticisi ile geç, sonra geri dönüş noktasıyla 1.2'ye dön."""
    surum, adi = os.environ["SURUM"], os.environ["SURUM_ADI"]
    m = Makine(taban, 2048)
    giris(m, 110)
    m.bas("alt+f4")
    m.calistir("cat /usr/share/dagitim/surum; echo benim > /home/genc/dosyam.txt; chown genc /home/genc/dosyam.txt")
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; "
               "python3 -c \"import urllib.request as u;open('/usr/share/keyrings/dagitim.gpg','wb').write(u.urlopen('http://10.0.2.2:8000/anahtar.gpg').read())\"")
    m.calistir("apt-get -o DPkg::Lock::Timeout=300 update; apt-get -s --with-new-pkgs upgrade | grep ^Inst | cut -c1-110", sure=400)
    m.calistir("(BEKLE=0 guncelleme-yoneticisi --arka-plan >/dev/null 2>&1 &); sleep 4", "genc")
    m.resim("g1-bildirim")
    time.sleep(3)
    m.resim("g1b-bildirim")
    time.sleep(20)
    # Oturumun içinden aç: dışarıdan açılan programa parola penceresi gelmez
    m.bas("ctrl+alt+t")
    time.sleep(6)
    m.yaz("setsid guncelleme-yoneticisi\n")
    time.sleep(15)
    m.resim("g2-yonetici")
    m.bas("shift+tab", "spc")
    time.sleep(6)
    m.resim("g3-parola")
    m.yaz("deneme1\n")
    for i in range(40):
        time.sleep(30)
        if i in (1, 5, 12, 24):
            m.resim(f"g4-kuruluyor{i:02}")
        if m.calistir("pgrep -f '[g]uncelle-yardimci'", sessiz=True)[0] and i > 1:
            break
    time.sleep(8)
    m.resim("g5-bitti")
    m.calistir("timeshift --list; tail -5 /var/log/apt/history.log | cut -c1-600")
    kontrol("Paket yeni sürümde", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == surum)
    if not SONUC[-1]:
        sys.exit("Güncelleme kurulmadı, gerisi anlamsız")
    kontrol("Yarım kalan paket yok", oku(m, "dpkg --audit") == "")
    m.kapat()

    m = Makine(taban, 2048)
    giris(m, 150)
    m.resim("g6-yeni-surum")
    m.bas("alt+f4")
    time.sleep(2)
    m.resim("g7-masaustu")
    m.calistir("cat /etc/os-release")
    kontrol("Sürüm adı görünüyor", f"{surum} {adi}" in oku(m, ". /etc/os-release; echo $PRETTY_NAME"))
    kontrol("Yazı tipi yeni", oku(m, "xfconf-query -c xsettings -p /Gtk/FontName", "genc") == "Inter 10")
    kontrol("Uçbirim yazı tipi yeni", "JetBrains" in oku(m, "fc-match monospace"))
    kontrol("Duvar kağıdı yeni", "cinar.png" in oku(m, "cat ~/.config/dagitim-duvar", "genc"))
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    kontrol("Kişisel dosya duruyor", oku(m, "cat /home/genc/dosyam.txt") == "benim")
    kontrol("Mevcut ayar dosyaları sorunsuz", oku(m, "find /etc -name '*.dpkg-dist' -o -name '*.dpkg-new' | grep -v dagitim.sources") == "")
    kontrol("Secure Boot açık", "enabled" in oku(m, "mokutil --sb-state"))
    # Kendi seçimini yapmış kullanıcı
    m.calistir("rm ~/.config/dagitim-gorunum; xfconf-query -c xsettings -p /Gtk/FontName -s 'Liberation Sans 12'; "
               "printf '/usr/share/backgrounds/dagitim/deniz.png\\n5\\n' > ~/.config/dagitim-duvar; gorunum --oturum", "genc")
    kontrol("Kullanıcının yazı tipine dokunulmadı", oku(m, "xfconf-query -c xsettings -p /Gtk/FontName", "genc") == "Liberation Sans 12")
    kontrol("Kullanıcının duvar kağıdına dokunulmadı", "deniz.png" in oku(m, "cat ~/.config/dagitim-duvar", "genc"))
    m.calistir("(gorunum --duvar >/dev/null 2>&1 &); sleep 10", "genc")
    m.resim("g8-gorunum")
    m.calistir("pkill -f '[b]in/gorunum'; (xfce4-terminal >/dev/null 2>&1 &); sleep 6", "genc")
    m.resim("g9-ucbirim")
    m.calistir(OLC)

    # Geri dönüş: Timeshift kendi yeniden başlatır
    nokta = oku(m, "ls /timeshift/snapshots 2>/dev/null | tail -1")
    if kontrol("Geri dönüş noktası var", nokta.startswith("20")):
        m.calistir(f"systemd-run --unit=geri timeshift --restore --scripted --yes --snapshot '{nokta}' --target-device /dev/vda2 --grub-device /dev/vda")
        time.sleep(200)
        m.resim("r1-donuyor")
        for i in range(12):  # Bitince kendi yeniden başlatır, giriş ekranı gelir
            time.sleep(30)
            if i % 3 == 2:
                m.resim(f"r1-donuyor{i:02}")
        m.a = None
        m.kapat()
        m = Makine(taban, 2048)
        giris(m, 60)
        m.resim("r2-dondu")
        kontrol("1.2'ye dönüldü", oku(m, ". /usr/share/dagitim/surum; echo $SURUM") == "1.2" and oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == "1.2")
        kontrol("Geri dönüşte kişisel dosya duruyor", oku(m, "cat /home/genc/dosyam.txt") == "benim")
        kontrol("Geri dönüşten sonra hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()


def main():
    ad, taban = sys.argv[1:3]
    ham = "/mnt/disk.raw"
    subprocess.run(["qemu-img", "convert", "-O", "raw", taban, ham], check=True)
    ajan_koy(ham)
    globals()[ad](f"{ham},format=raw")
    sys.exit(0 if all(SONUC) else 1)


if __name__ == "__main__":
    main()
