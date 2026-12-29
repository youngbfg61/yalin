#!/usr/bin/python3
"""Kurulu 1.2 diskinde sınamalar. Kullanım (root): senaryo.py AD TABAN.qcow2"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from makine import SONUC, Makine, kontrol  # noqa: E402

OLC = r"""free -m; echo; swapon --show; echo; ps -eo pss:9,rss:9,user:10,args --sort=-pss | cut -c1-150 | head -45
echo; echo "kullanıcı süreçleri PSS toplamı: $(ps -u genc -o pss= | awk '{t+=$1}END{print int(t/1024)}') MB"
systemctl list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\n' ' '"""


def giris(m, bekle=60):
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


def main():
    ad, taban = sys.argv[1:3]
    katman = "/mnt/katman.qcow2"
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-b", os.path.abspath(taban), "-F", "qcow2", katman], check=True)
    globals()[ad](katman)
    sys.exit(0 if all(SONUC) else 1)


if __name__ == "__main__":
    main()
