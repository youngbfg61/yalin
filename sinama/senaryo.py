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
    """1.2'nin 2 GB'taki hali: neyin yer yediğini gör."""
    m = Makine(taban, 2048)
    giris(m, 120)
    m.resim("o1-masaustu")
    m.bas("alt+f4")
    time.sleep(3)
    m.calistir(OLC)
    m.calistir("systemd-analyze; systemd-analyze blame | head -20")
    m.calistir("ls /etc/xdg/autostart; cat /etc/xdg/autostart/org.gnome.Software.desktop")
    m.calistir("(firefox https://tr.wikipedia.org/wiki/T%C3%BCrkiye https://www.debian.org >/dev/null 2>&1 &) ; sleep 45", "genc", 90)
    m.resim("o2-firefox")
    m.calistir(OLC)
    m.calistir("(libreoffice --writer >/dev/null 2>&1 &) ; sleep 40", "genc", 90)
    m.resim("o3-writer")
    m.calistir("free -m; cat /proc/pressure/memory; journalctl -b --no-pager | grep -iE 'earlyoom|oom|killed' | tail")
    # Yeni yazı tipi için depodaki adaylar
    m.calistir("apt-get update >/dev/null 2>&1; apt-cache search --names-only '^fonts-' | sort | grep -iE "
               "'inter|plex|figtree|manrope|rubik|lexend|atkinson|adwaita|cantarell|lato|nunito|jost|outfit|jetbrains|cascadia|fira|source-|sora|urban|work|public|dm-|hack|recursive|roboto|open-sans|ubuntu|red-hat|mona|geist'", sure=120)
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
    m.calistir("(BEKLE=0 guncelleme-yoneticisi --arka-plan >/dev/null 2>&1 &); sleep 12", "genc")
    m.resim("g1-bildirim")
    m.calistir("pkill -f arka-plan; (guncelleme-yoneticisi >/dev/null 2>&1 &); sleep 15", "genc")
    m.resim("g2-yonetici")
    m.bas("shift+tab", "spc")
    time.sleep(6)
    m.resim("g3-parola")
    m.yaz("deneme1\n")
    for i in range(40):
        time.sleep(30)
        if i in (1, 5, 12, 24):
            m.resim(f"g4-kuruluyor{i:02}")
        if m.calistir("pgrep -f guncelle-yardimci", sessiz=True)[0] and i > 1:
            break
    time.sleep(8)
    m.resim("g5-bitti")
    m.calistir("timeshift --list; tail -5 /var/log/apt/history.log | cut -c1-600")
    kontrol("Paket yeni sürümde", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == surum)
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
    m.calistir("pkill -f bin/gorunum; (xfce4-terminal >/dev/null 2>&1 &); sleep 6", "genc")
    m.resim("g9-ucbirim")
    m.calistir(OLC)

    # Geri dönüş: Timeshift kendi yeniden başlatır
    nokta = oku(m, "ls /timeshift/snapshots | tail -1")
    if kontrol("Geri dönüş noktası var", nokta):
        m.calistir(f"systemd-run --unit=geri timeshift --restore --scripted --yes --snapshot '{nokta}' --target-device /dev/vda2 --grub-device /dev/vda")
        time.sleep(200)
        m.resim("r1-donuyor")
        time.sleep(60)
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
