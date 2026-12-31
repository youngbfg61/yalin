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
    m.calistir("until curl -sSf -o /tmp/y.deb http://10.0.2.2:8000/$(curl -s http://10.0.2.2:8000/Packages | sed -n 's/^Filename: //p' | grep temel); do sleep 2; done; "
               "apt-get -qq -o DPkg::Lock::Timeout=300 update; DEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confold /tmp/y.deb 2>&1 | tail -4", sure=900)
    m.kapat()
    m = Makine(taban, 4096)
    giris(m, 120)
    m.bas("alt+f4")
    time.sleep(3)
    m.resim("o1-masaustu")
    m.calistir(OLC)
    # Site için bütün temaların resimleri
    for kod in ("orman", "deniz", "kiremit", "erik", "cinar", "komur"):
        for ek in ("", "-koyu"):
            duvar, uz = ("gol", "jpg") if kod == "orman" else (kod, "png")
            m.calistir(f"pkill -f '[b]in/gorunum'; xfconf-query -c xsettings -p /Net/ThemeName -s Yalin-{kod}{ek}; xfconf-query -c xfwm4 -p /general/theme -s Yalin-{kod}{ek}; "
                       f"printf '/usr/share/backgrounds/dagitim/{duvar}{ek}.{uz}\\n5\\n' > ~/.config/dagitim-duvar; gorunum --oturum; (gorunum >/dev/null 2>&1 &); sleep 5", "genc")
            m.resim(f"site-{kod}{ek}", True)
    m.calistir("pkill -f '[b]in/gorunum'; sleep 1; baslat; sleep 3", "genc")
    kontrol("Tema değişince de açılıyor", not m.calistir("xdotool search --onlyvisible --class yalin-baslat; xprop -root _NET_ACTIVE_WINDOW", "genc")[0])
    m.resim("o1-menu")
    m.bas("esc")
    m.calistir("sysctl vm.swappiness vm.page-cluster; ls /etc/xdg/autostart; systemctl --failed --no-legend")
    bel = int(oku(m, "free -m | awk '/^Mem/{print $3}'"))
    kontrol(f"Boşta 1100 MB altı ({bel})", bel < 1100)
    m.calistir("(firefox https://tr.wikipedia.org/wiki/T%C3%BCrkiye https://www.debian.org >/dev/null 2>&1 &) ; sleep 45", "genc", 90)
    m.calistir("(libreoffice --writer >/dev/null 2>&1 &) ; sleep 40", "genc", 90)
    m.resim("o2-writer")
    m.calistir("free -m; swapon --show; cat /proc/pressure/memory")
    kontrol("Firefox ve Writer açık", not m.calistir("pgrep soffice.bin && pgrep firefox | head -1")[0])
    m.calistir("(yazilim-merkezi >/dev/null 2>&1 &) ; sleep 60", "genc", 90)
    m.resim("o3-merkez")
    m.calistir("free -m; ps -eo pss,args --sort=-pss | cut -c1-100 | grep -iE 'software|packagekit|yazilim' | head -5")
    m.bas("alt+f4")
    time.sleep(20)
    m.calistir("echo KAPANINCA; ps -eo pss,etimes,args --sort=-pss | cut -c1-100 | grep -iE 'software|packagekit|yazilim' | head -5")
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


ERIS = r'''import sys,time
import gi
gi.require_version("Atspi","2.0")
from gi.repository import Atspi
def gez(n,d=0):
    yield n
    if d<40:
        for i in range(n.get_child_count()):
            c=n.get_child_at_index(i)
            if c: yield from gez(c,d+1)
for _ in range(int(sys.argv[2]) if len(sys.argv)>2 else 20):
    m=Atspi.get_desktop(0)
    for i in range(m.get_child_count()):
        a=m.get_child_at_index(i)
        if not a: continue
        try:
            pencere=[a.get_child_at_index(j) for j in range(a.get_child_count())]
            for n in (x for w in reversed(pencere) if w for x in gez(w)):
                if n.get_name()==sys.argv[1] and n.get_role_name() in ("push button","button","radio button","toggle button") and n.get_state_set().contains(Atspi.StateType.SHOWING):
                    n.do_action(0); print("basıldı", a.get_name()); sys.exit(0)
        except Exception as h: print(h)
    time.sleep(1)
sys.exit(1)
'''


def merkez(taban):
    """1.3'ten yeni sürüme geç, yeni Yazılım Merkezi ile gerçek uygulama kur, aç, kaldır; hızı ve belleği eskisiyle karşılaştır."""
    surum = os.environ["SURUM"]
    acil = ("t0=$(date +%s%N); {0} >/dev/null 2>&1 & for i in $(seq 600); do xdotool search --onlyvisible --name '{1}' >/dev/null 2>&1 && break; sleep .05; done; "
            "echo $(( ($(date +%s%N)-t0)/1000000 )) ms; sleep {2}; ps -eo pss,args --sort=-pss | grep -iE '[g]nome-software|[y]azilim-merkezi|[p]ackagekitd' | cut -c1-90")
    m = Makine(taban, 2048)
    m.hazir_bekle()
    m.calistir("curl -sSf -o /tmp/eski.deb http://10.0.2.2:8000/onceki/eski.deb; apt-get -qq -o DPkg::Lock::Timeout=300 update; "
               "DEBIAN_FRONTEND=noninteractive apt-get install -y /tmp/eski.deb xdotool gir1.2-atspi-2.0 2>&1 | tail -2", sure=900)
    m.kapat()
    m = Makine(taban, 2048)
    giris(m, 60)
    m.bas("alt+f4")
    m.calistir("systemd-analyze | head -1; . /usr/share/dagitim/surum; echo $SURUM")
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -8", sure=1200)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == surum)
    m.kapat()

    m = Makine(taban, 2048)
    giris(m, 60)
    m.calistir("xset s off -dpms; xfconf-query -c xfce4-screensaver -p /saver/enabled -n -t bool -s false", "genc")
    m.calistir("systemd-analyze | head -1; free -m | head -2")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.calistir(acil.format("gorunum", "Görünüm", 1) + "; pkill -f '[b]in/gorunum'", "genc")
    m.calistir(acil.format("yazilim-merkezi", "Yazılım Merkezi", 45), "genc", 120)
    m.resim("m1-kesfet")
    m.calistir("pkill -f '[b]in/yazilim-merkezi'; sleep 2; pgrep -af '[y]azilim-merkezi'", "genc")
    m.calistir("cat > /usr/local/bin/bas <<'S'\n" + "python3 /usr/local/share/eris.py \"$@\"\nS\nchmod +x /usr/local/bin/bas; cat > /usr/local/share/eris.py <<'S'\n" + ERIS + "S\n"
               "printf '#!/bin/sh\\nyazilim-merkezi --uygulama=org.gnome.Mines\\n' > /usr/local/bin/ma; printf '#!/bin/sh\\nyazilim-merkezi --uygulama=io.github.flattool.Warehouse\\n' > /usr/local/bin/mb; chmod +x /usr/local/bin/m?")
    m.calistir("gsettings set org.gnome.desktop.interface toolkit-accessibility true", "genc")
    m.bas("ctrl+alt+t")
    time.sleep(5)
    # Debian paketi
    m.yaz("setsid ma\n")
    time.sleep(12)
    m.resim("m2-ayrinti")
    m.calistir("for i in $(seq 60); do [ -e /var/lib/flatpak/appstream/flathub/x86_64/active/appstream.xml.gz ] && break; sleep 2; done; sleep 15", sure=200)
    m.calistir("sqlite3 -version >/dev/null 2>&1; python3 -c \"import sqlite3;b=sqlite3.connect('/home/genc/.cache/dagitim/katalog.db');print(b.execute('select count(*),sum(deb!=\\'\\'),sum(flat!=\\'\\'),sum(simge!=\\'\\') from uyg').fetchone(),b.execute('select * from bilgi where ad=\\'hata\\'').fetchone())\"")
    n = oku(m, "python3 -c \"import sqlite3;b=sqlite3.connect('/home/genc/.cache/dagitim/katalog.db');print(b.execute('select count(*) from uyg where flat>1 or length(flat)>0').fetchone()[0])\"")
    kontrol(f"Flathub listesi geldi ({n})", n.isdigit() and int(n) > 1000)
    m.resim("m2b-ayrinti")
    kontrol("Kur düğmesine basıldı (Debian)", not m.calistir("bas Kur", "genc")[0])
    time.sleep(5)
    m.resim("m3-parola")
    m.yaz("deneme1\n")
    m.calistir("for i in $(seq 90); do dpkg-query -W gnome-mines >/dev/null 2>&1 && ! pgrep -x apt-get >/dev/null && break; sleep 2; done; sleep 4", sure=240)
    m.resim("m4-kuruldu")
    kontrol("Debian uygulaması kuruldu", "ii" in oku(m, "dpkg-query -W -f '${db:Status-Abbrev}' gnome-mines"))
    kontrol("Aç düğmesi çalıştı", not m.calistir("bas Aç && sleep 6 && pgrep -a gnome-mines", "genc")[0])
    m.calistir("pkill gnome-mines; sleep 1; bas Kaldır; sleep 4", "genc")
    m.resim("m5-kaldir")
    m.calistir("bas Kaldır; sleep 4", "genc")
    m.resim("m5b-kaldir")
    m.yaz("deneme1\n")
    time.sleep(25)
    # Flathub
    m.calistir("(DISPLAY=:0 mb >/dev/null 2>&1 &); sleep 8", "genc")
    m.resim("m6-flathub")
    kontrol("Kur düğmesine basıldı (Flathub)", not m.calistir("bas Kur", "genc")[0])
    time.sleep(15)
    m.resim("m7-iniyor")
    m.calistir("for i in $(seq 150); do flatpak info io.github.flattool.Warehouse >/dev/null 2>&1 && break; sleep 3; done; sleep 6", "genc", 500)
    m.resim("m8-kuruldu")
    kontrol("Flathub uygulaması kuruldu", "Warehouse" in oku(m, "flatpak list --app"))
    kontrol("Flathub uygulaması açıldı", not m.calistir("bas Aç && sleep 15 && flatpak ps | grep Warehouse", "genc")[0])
    m.resim("m9-acildi")
    m.calistir("flatpak kill io.github.flattool.Warehouse; bas Kurulu; sleep 4", "genc")
    m.resim("m10-kurulu")
    m.calistir("bas Güncellemeler; sleep 12", "genc")
    m.resim("m11-guncel")
    kontrol("Debian uygulaması kaldırıldı", "ii" not in oku(m, "dpkg-query -W -f '${db:Status-Abbrev}' gnome-mines 2>/dev/null"))
    kontrol("Sistemi bozacak kaldırma reddediliyor", m.calistir("/usr/lib/dagitim/guncelle-yardimci kaldir xfwm4")[0] == 3)
    kontrol("Geçersiz ad reddediliyor", m.calistir("/usr/lib/dagitim/guncelle-yardimci kur -- '-o=x'; /usr/lib/dagitim/guncelle-yardimci kur './a.deb'")[0] == 2)
    kontrol("Paket kaldıran ad hilesi reddediliyor", m.calistir("/usr/lib/dagitim/guncelle-yardimci kur sudo-")[0] == 2)
    # Eski sürüme indirilen uygulama günlük servisle kendiliğinden güncelleniyor mu?
    kontrol("Flathub zamanlayıcısı açık", oku(m, "systemctl is-enabled dagitim-flathub.timer; systemctl is-active dagitim-flathub.timer").split() == ["enabled", "active"])
    U = "io.github.flattool.Warehouse"
    eski = oku(m, f"LC_ALL=C.UTF-8 flatpak remote-info --system --log flathub {U} | grep -E '^ *Commit:' | sed -n 2p | awk '{{print $2}}'")
    m.calistir(f"flatpak update --system -y --noninteractive --commit={eski} {U}", sure=300)
    time.sleep(1)
    kontrol("Uygulama eski sürüme indirildi", eski and oku(m, f"flatpak info --system -c {U}") == eski)
    m.calistir("systemctl start dagitim-flathub.service; journalctl -u dagitim-flathub.service --no-pager | tail -8", sure=600)
    kontrol("Uygulama kendiliğinden güncellendi", oku(m, f"flatpak info --system -c {U}") not in ("", eski))
    m.calistir("donanim-kontrol --metin", "genc")
    kontrol("Donanım bilgisi parolasız okunuyor", m.calistir("grep -c 'org.dagitim.guncelleme.donanim' /usr/share/polkit-1/actions/org.dagitim.guncelleme.policy && /usr/lib/dagitim/guncelle-yardimci donanim")[0] == 0)
    m.calistir("xdotool search --onlyvisible --name 'Yazılım Merkezi' windowclose; sleep 3; echo KAPANINCA; pgrep -af '[y]azilim-merkezi'; (hakkinda >/dev/null 2>&1 &); sleep 4", "genc")
    m.resim("m12-hakkinda")
    m.calistir("pkill -f '[b]in/hakkinda'", "genc")
    m.bas("ctrl+alt+t")
    time.sleep(4)
    m.yaz("setsid donanim-kontrol\n")
    time.sleep(15)
    m.resim("m13-donanim")
    m.kapat()


def ai(taban):
    """Yalın AI (yazarak ve gerçek sesle), Windows'tan Taşın, Telefonunu Bağla: kurulu sistemde uçtan uca."""
    import re
    import urllib.error
    import urllib.request
    m = Makine(taban, 2048)
    m.hazir_bekle()
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -8; "
               "DEBIAN_FRONTEND=noninteractive apt-get install -y gir1.2-atspi-2.0 gdb 2>&1 | tail -1", sure=1500)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    # Sahte Windows diski
    m.calistir("""set -e; truncate -s 600M /var/win.img; mkfs.ntfs -Q -F -L Windows /var/win.img >/dev/null; mkdir -p /mnt/w; ntfs-3g /var/win.img /mnt/w
cd /mnt/w; mkdir -p "Users/Ayşe/Desktop" "Users/Ayşe/Documents/Kira" "Users/Ayşe/Pictures" "Users/Ayşe/AppData/Local/Google/Chrome/User Data/Default" Users/Public "Program Files/VideoLAN" "Program Files/Google/Chrome"
touch "Users/Ayşe/NTUSER.DAT"; echo sozlesme > "Users/Ayşe/Documents/Kira/Sözleşme.docx"; head -c 90000000 /dev/urandom > "Users/Ayşe/Pictures/tatil.jpg"; echo not > "Users/Ayşe/Desktop/iş.txt"
echo '{"roots":{"bookmark_bar":{"type":"folder","name":"x","children":[{"type":"url","name":"Haberler","url":"https://ornek.com/"}]}}}' > "Users/Ayşe/AppData/Local/Google/Chrome/User Data/Default/Bookmarks"
cd /; umount /mnt/w; md5sum /var/win.img > /var/win.md5""", sure=200)
    m.kapat()
    m = Makine(taban, 2048, ag="user,hostfwd=tcp:127.0.0.1:18765-:8765")
    giris(m, 60)
    m.bas("alt+f4")
    m.calistir("cat > /usr/local/share/eris.py <<'S'\n" + ERIS + "S\nprintf '#!/bin/sh\\npython3 /usr/local/share/eris.py \"$@\"\\n' > /usr/local/bin/bas; chmod +x /usr/local/bin/bas; losetup -f /var/win.img; sleep 2; udevadm settle; lsblk -o PATH,FSTYPE,LABEL")
    m.calistir("xset s off -dpms; gsettings set org.gnome.desktop.interface toolkit-accessibility true", "genc")

    # --- Yalın AI
    m.bas("meta_l+y")
    time.sleep(7)
    m.resim("a1-win-y")
    kontrol("Win+Y Yalın AI'yı açıyor", not m.calistir("xdotool search --onlyvisible --name 'Yalın AI'", "genc")[0])
    kontrol("Boştayken bellek", int(oku(m, "ps -C yalin-ai -o pss= | awk '{t+=$1}END{print int(t/1024)}'") or 999) < 90)
    m.calistir("""cat > /usr/local/bin/sor <<'S'
#!/bin/bash
yalin-ai --sor "$1" & P=$!
for i in $(seq 32); do kill -0 $P 2>/dev/null || exit 0; sleep .25; done
echo "TAKILDI $1"; touch /tmp/takildi; wait $P; echo "$SECONDS sn sonra bitti"
S
chmod +x /usr/local/bin/sor; rm -f /tmp/takildi
(for i in $(seq 900); do [ -e /tmp/takildi ] && break; sleep .3; done; [ -e /tmp/takildi ] && for p in $(pgrep -x yalin-ai) $(pgrep -f '^/usr/bin/python3'); do echo PID $p $(cat /proc/$p/comm) $(tr '\\0' ' ' </proc/$p/cmdline | cut -c1-90); timeout 20 gdb -p $p -batch -ex 'thread apply all bt 34' 2>/dev/null | grep -E '^#|^Thread' | cut -c1-150; done) > /tmp/iz.txt 2>&1 &""")
    m.calistir("sor 'sesi yüzde 40 yap'; sleep 3; sor '3 kere 15 kaç eder'; sleep 3; sor 'karanlık moda geç'; sleep 5", "genc", 150)
    m.calistir("grep -a . /tmp/iz.txt | head -300")
    kontrol("Yazınca ses değişti", "40%" in oku(m, "LC_ALL=C pactl get-sink-volume @DEFAULT_SINK@", "genc"))
    kontrol("Yazınca koyu moda geçti", oku(m, "xfconf-query -c xsettings -p /Net/ThemeName", "genc").endswith("-koyu"))
    m.calistir("yalin-ai --sor 'internet yok'; sleep 8; yalin-ai --sor 'karanlık modu kapat'; sleep 5", "genc")
    m.resim("a2-konusma")
    k = m.calistir("timeout 15 yalin-ai --sor 'hesap makinesini aç'; k=$?; sleep 6; exit $k", "genc")[0]
    if k or m.calistir("pgrep galculator", "genc")[0]:  # Takıldıysa nerede beklediğini yaz
        m.calistir("for p in $(pgrep -x yalin-ai) $(pgrep -f '^/usr/bin/python3 /usr/bin/yalin-ai'); do echo PID $p; gdb -p $p -batch -ex 'thread apply all bt 30' 2>/dev/null | grep -E '^#|^Thread' | cut -c1-170; done; ps -eo pid,ppid,stat,etimes,args | tail -40", sure=120)
    kontrol("Uygulama açtı", not m.calistir("pgrep -a galculator", "genc")[0])
    m.calistir("pkill galculator; yalin-ai --sor 'bilgisayarı kapat'; sleep 4", "genc")
    m.resim("a3-kapat-sorusu")
    kontrol("Sormadan kapatmıyor", oku(m, "systemctl is-system-running") in ("running", "degraded"))
    m.calistir("yalin-ai --sor hayır; sleep 2; /usr/lib/dagitim/guncelle-yardimci kur yalin-ses | tail -2; ls -la /usr/lib/yalin-ses", "", 300)
    kontrol("Ses paketi depodan kuruldu", "ii" in oku(m, "dpkg-query -W -f '${db:Status-Abbrev}' yalin-ses"))
    # Gerçek zincir: hoparlöre çalınan ses, mikrofon yerine dinlenir
    m.calistir("curl -s -o /tmp/s1.wav http://10.0.2.2:8000/soz1.wav; curl -s -o /tmp/s2.wav http://10.0.2.2:8000/soz2.wav; chmod 644 /tmp/s?.wav")
    m.calistir("asil=$(pactl get-default-sink); pactl load-module module-null-sink sink_name=agiz >/dev/null; pactl set-default-source agiz.monitor; echo $asil; pactl list short sources", "genc")
    for i, bekle in ((1, "20%"), (2, "-koyu")):
        m.bas("meta_l+y")
        time.sleep(4)
        m.resim(f"a4-dinliyor{i}")
        m.calistir(f"paplay --device=agiz /tmp/s{i}.wav; sleep 6", "genc")
        m.resim(f"a5-duydu{i}")
        kontrol(f"Sesli komut {i} çalıştı", bekle in oku(m, "LC_ALL=C pactl get-sink-volume @DEFAULT_SINK@; xfconf-query -c xsettings -p /Net/ThemeName", "genc"))
    m.calistir("yalin-ai --sor 'karanlık modu kapat'; sleep 4; pkill -f '[b]in/yalin-ai'", "genc")

    # --- Windows'tan Taşın (parola penceresi için oturumun içinden açılır)
    m.bas("ctrl+alt+t")
    time.sleep(6)
    m.yaz("setsid windowstan-tasin\n")
    time.sleep(6)
    m.resim("w1-basla")
    m.calistir("bas \"Windows'u bul\"; sleep 6", "genc")
    m.resim("w2-parola")
    if oku(m, "findmnt -n -o OPTIONS -S LABEL=Windows") == "":
        m.yaz("deneme1\n")
    time.sleep(10)
    m.resim("w3-sec")
    secenek = oku(m, "findmnt -n -o OPTIONS -S LABEL=Windows; mount | grep -i windows")
    kontrol("Windows salt okunur bağlandı", re.search(r"\bro\b", secenek))
    m.calistir("bas Taşı; sleep 30", "genc", 90)
    m.resim("w4-bitti")
    m.calistir("find /home/genc -path '*Windows*' -type f | head; ls -d /home/genc/.mozilla/firefox /home/genc/.config/mozilla/firefox/*")
    kontrol("Belge geldi", oku(m, "cat \"/home/genc/Belgeler/Windows'tan/Kira/Sözleşme.docx\"") == "sozlesme")
    kontrol("Fotoğraf tam geldi", oku(m, "stat -c %s /home/genc/Resimler/Windows*/tatil.jpg") == "90000000")
    m.calistir("bas Bitti; sleep 3", "genc")
    kontrol("Windows diski bırakıldı ve değişmedi", oku(m, "findmnt -n -S LABEL=Windows") == "" and not m.calistir("md5sum -c /var/win.md5")[0])
    m.calistir("(yalin-tarayici --sorma >/dev/null 2>&1 &); sleep 30", "genc", 60)
    m.resim("w5-firefox")
    m.calistir("pkill -x firefox-esr; sleep 5", "genc")
    kontrol("Yer imi tarayıcıda", oku(m, "python3 -c \"import sys;sys.path.insert(0,'/usr/share/dagitim');import tasin;print(list(tasin.duz(tasin.firefox_oku('/home/genc/.local/share/yalin-tarayici/places.sqlite'))))\"", "genc").count("ornek.com") == 1)

    # --- Telefonunu Bağla
    def iste(yol, veri=None, cerez="", sure=8):
        try:
            with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:18765" + yol, veri, {"Cookie": cerez, "User-Agent": "iPhone", **({"X-Yalin": "1"} if veri is not None else {})}), timeout=sure) as y:
                return y.status, y.read(), y.headers
        except urllib.error.HTTPError as h:
            return h.code, b"", {}
        except OSError:
            return 0, b"", {}
    m.bas("ctrl+alt+t")
    time.sleep(4)
    m.yaz("setsid telefon-bagla\n")
    time.sleep(9)
    m.resim("t1-karekod")
    m.calistir("ufw status")
    m.calistir("cat > /usr/local/share/adres.py <<'S'\n" + ERIS.split("for _ in")[0] + "m=Atspi.get_desktop(0)\nfor i in range(m.get_child_count()):\n    for n in gez(m.get_child_at_index(i)):\n        if (n.get_name() or '').startswith('http://'): print('ADRES', n.get_name())\nS")
    y = re.search(r"ADRES http://10\.0\.2\.15:8765(/\S+)", m.calistir("python3 /usr/local/share/adres.py", "genc")[1])
    if kontrol("Karekod adresi doğru", y):
        y = y[1]
        k, _g, h = iste(y)
        kontrol("Telefon güvenlik duvarından geçebiliyor", k == 200)
        c = (h.get("Set-Cookie") or "").split(";")[0]
        kontrol("Onaysız telefon gönderemiyor", iste(y + "/yukle?ad=x", b"x", c)[0] == 403)
        time.sleep(2)
        m.resim("t2-izin")
        m.calistir("bas 'İzin ver'; sleep 2", "genc")
        kontrol("Dosya geldi", iste(y + "/yukle?ad=foto.jpg", b"f" * 5_000_000, c)[0] == 200 and oku(m, "stat -c %s /home/genc/*/Telefondan/foto.jpg") == "5000000")
        once = oku(m, "xdotool getmouselocation", "genc")
        iste(y + "/kumanda", b'{"t":"git","x":-60,"y":-40}', c)
        time.sleep(1)
        kontrol("Telefon fareyi oynatıyor", oku(m, "xdotool getmouselocation", "genc") != once)
        iste(y + "/pano", "Merhaba ş".encode(), c)
        time.sleep(1)
        m.resim("t3-bagli")
    m.calistir("xdotool search --onlyvisible --name 'Telefonunu Bağla' windowclose; sleep 3", "genc")
    kontrol("Kapanınca güvenlik duvarı da kapandı", "8765" not in oku(m, "ufw status") and iste(y or "/", sure=4)[0] == 0)
    m.calistir("journalctl -b --no-pager -p err | tail -15")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()


def takil(taban):
    """Hazır süreçten açılan uygulama başka uygulama başlatınca takılıyor mu? Takılırsa yığını yazar."""
    m = Makine(taban, 4096)
    m.hazir_bekle()
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -3; apt-get install -y gdb python3-dbg libglib2.0-0t64-dbgsym 2>&1 | tail -1; apt-get install -y gdb 2>&1 | tail -1", sure=1500)
    m.kapat()
    m = Makine(taban, 4096)
    giris(m, 60)
    m.bas("alt+f4")
    iz = "for p in $(pgrep -f '^/usr/bin/python3 /usr/lib/dagitim/hazir'); do echo PID $p $(cat /proc/$p/comm) $(cat /proc/$p/task/*/comm | tr '\\n' ' '); done"
    m.calistir(iz)
    zor = r"""export YALIN_HIZLI=%s; sleep 1
for i in $(seq 1 12); do for c in 'karanlık moda geç' 'hesap makinesini aç' '3 kere 15 kaç eder' 'internet yok' 'karanlık modu kapat' 'sesi yüzde 40 yap'; do
t0=$(date +%%s%%N); timeout 8 yalin-ai --sor "$c"; k=$?; ms=$(( ($(date +%%s%%N)-t0)/1000000 ))
if [ $k != 0 ]; then echo "TAKILDI $i $c $k $ms"; touch /tmp/takildi; sleep 45; killall yalin-ai; exit 1; fi; done; pkill galculator; done; echo BITTI; killall yalin-ai"""
    for er in ("true", "false"):
        m.calistir(f"gsettings set org.gnome.desktop.interface toolkit-accessibility {er}; xset s off -dpms", "genc")
        for h in ("1", "2"):
            m.calistir("rm -f /tmp/takildi; (for i in $(seq 600); do [ -e /tmp/takildi ] && break; sleep .3; done; [ -e /tmp/takildi ] && for p in $(pgrep -f 'yalin-ai|dagitim/hazir|gorunum'); do echo PID $p $(cat /proc/$p/comm) $(tr '\\0' ' ' </proc/$p/cmdline | cut -c1-90); timeout 20 gdb -p $p -batch -ex 'thread apply all bt 34' 2>/dev/null | grep -E '^#|^Thread' | cut -c1-150; done) > /tmp/iz.txt 2>&1 &")
            print("@@DENEME erisilebilirlik", er, "hizli", h, flush=True)
            m.bas("meta_l+y")
            time.sleep(7)
            m.calistir("xdotool search --onlyvisible --name 'Yalın AI'; ps -eo pid,ppid,args | grep -a yalin-ai | grep -v grep", "genc")
            kontrol(f"Takılmıyor er={er} hizli={h}", not m.calistir(zor % h, "genc", 200)[0])
            m.calistir("cat /tmp/iz.txt | head -260; cat /tmp/ai.err | tail; touch /tmp/takildi; sleep 1")
    m.bas("meta_l")
    time.sleep(3)
    m.yaz("hesap")
    time.sleep(1.5)
    m.yaz("\n")
    time.sleep(4)
    kontrol("Başlat'tan uygulama açılıyor", not m.calistir("pgrep galculator", "genc")[0])
    m.kapat()


def hiz(taban):
    """1.7: rıhtım, Başlat, Win tuşu, anında açılan uygulamalar, masaüstü simgeleri, akıcı pencereler."""
    m = Makine(taban, 4096)
    m.hazir_bekle()
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -8; "
               "DEBIAN_FRONTEND=noninteractive apt-get install -y gir1.2-atspi-2.0 2>&1 | tail -1; ls -la /etc/xdg/autostart | grep picom", sure=1500)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    m.kapat()
    m = Makine(taban, 4096)
    m.hazir_bekle()
    m.calistir("mkdir -p /etc/skel; cat /proc/cmdline; cat /sys/kernel/mm/lru_gen/enabled /sys/kernel/mm/lru_gen/min_ttl_ms; touch /etc/baslat-olc")
    time.sleep(8)
    m.yaz("deneme1\n")
    time.sleep(6)
    m.calistir("touch /run/user/1000/baslat-olc", "genc")
    time.sleep(70)
    m.resim("h1-masaustu", True)
    m.bas("alt+f4")
    m.bas("esc")
    m.calistir("systemd-analyze | head -1; free -m | head -2; pgrep -af 'dagitim/|xcape|picom|xfce4-panel'; ls -la ~/Masaüstü; ls -la /run/user/1000 | grep yalin; cat ~/.xsession-errors | grep -vE 'WARN|^$' | tail -20", "genc")
    kontrol("Hazır süreç çalışıyor", not m.calistir("pgrep -f dagitim/hazir && test -S /run/user/1000/yalin-hazir", "genc")[0])
    kontrol("Windows düzeni: rıhtım yok", m.calistir("xdotool search --onlyvisible --class yalin-rihtim", "genc")[0] != 0)
    kontrol("Windows düzeni: çubuk altta", oku(m, "xfconf-query -c xfce4-panel -p /panels/panel-1/position", "genc").startswith("p=8"))
    kontrol("Çubukta Yalın Tarayıcı", "yalin-tarayici" in oku(m, "xfconf-query -c xfce4-panel -p /plugins/plugin-2/items; cat ~/.config/xfce4/panel/launcher-2/*.desktop", "genc"))
    # Yalın Tarayıcı ve sohbet kapısı
    m.calistir("t0=$(date +%s%N); (yalin-tarayici --sorma >/tmp/yt.log 2>&1 &); for i in $(seq 900); do xdotool search --onlyvisible --class yalin-tarayici >/dev/null 2>&1 && break; sleep .02; done; echo TARAYICI $(( ($(date +%s%N)-t0)/1000000 )) ms; sleep 20; cat /tmp/yt.log", "genc", 90)
    m.resim("t1-tarayici", True)
    m.calistir("yalin-tarayici https://tr.wikipedia.org/ ; sleep 15", "genc", 60)
    m.resim("t2-vikipedi", True)
    kontrol("Sohbet kapısı hazır", '"kurulu": false' in oku(m, "curl -s --max-time 20 http://localhost:8767/api/durum", "genc"))
    m.calistir("yalin-tarayici http://localhost:8767/ ; sleep 8", "genc", 60)
    m.resim("t3-sohbet")
    m.calistir("pkill -x firefox-esr; sleep 3; (yalin-ai --sor 'gökyüzü neden mavi' >/dev/null 2>&1 &); sleep 5", "genc")
    m.resim("t4-sohbet-kur")
    m.calistir("pkill -f '[b]in/yalin-ai'; systemctl --user status yalin-sohbet.socket --no-pager | head -4; gorunum --duzen rihtim; sleep 6; cat ~/.config/dagitim-duzen", "genc")
    m.resim("h1b-rihtim", True)
    kontrol("Rıhtım açık", not m.calistir("xdotool search --onlyvisible --class yalin-rihtim", "genc")[0])
    kontrol("Masaüstü simgeleri", all(x in oku(m, "ls /home/genc/Masaüstü") for x in ("Bilgisayarım", "Dosyalarım", "İnternet")))
    kontrol("picom kendiliğinden başlamıyor", m.calistir("pgrep -x picom")[0] == 1)
    m.bas("meta_l")
    time.sleep(3)
    m.resim("h2-baslat", True)
    kontrol("Win tuşu Başlat'ı açıyor", not m.calistir("xdotool search --onlyvisible --class yalin-baslat", "genc")[0])
    m.yaz("yaz")
    time.sleep(2)
    m.resim("h3-arama")
    m.bas("esc", "esc")
    time.sleep(2)
    kontrol("Tek Başlat süreci var", oku(m, "pgrep -f '^/usr/bin/python3 /usr/lib/dagitim/baslat' | wc -l") == "0")
    kontrol("Esc kapatıyor", m.calistir("xdotool search --onlyvisible --class yalin-baslat", "genc")[0] != 0)
    m.calistir("for i in 1 2 3 4 5 6; do baslat; sleep 1.6; xdotool search --onlyvisible --class yalin-baslat >/dev/null 2>&1 && echo A || echo K; done | tr -d '\\n' > /tmp/sira; cat /tmp/sira", "genc")
    kontrol("Üst üste açılıp kapanıyor", oku(m, "cat /tmp/sira") == "AKAKAK")
    olcum = ("t0=$(date +%s%N); {0} >/dev/null 2>&1 & for i in $(seq 900); do xdotool search --onlyvisible --name '{1}' >/dev/null 2>&1 && break; sleep .01; done; "
             "echo $(( ($(date +%s%N)-t0)/1000000 )); pkill -f '[b]in/{0}'; sleep 1.5")
    top = [0, 0]
    for ad, baslik in (("gorunum", "Görünüm"), ("hakkinda", "Yalın Hakkında"), ("yazilim-merkezi", "Yazılım Merkezi"), ("yalin-ai", "Yalın AI")):
        y = [int(oku(m, k + olcum.format(ad, baslik), "genc").split()[-1]) for k in ("export YALIN_HIZLI=0; ", "", "export YALIN_HIZLI=0; ", "")]
        print(f"@@HIZ {ad}: eski {min(y[0], y[2])} ms, yeni {min(y[1], y[3])} ms", flush=True)
        top = [a + b for a, b in zip(top, (min(y[0], y[2]), min(y[1], y[3])))]
    kontrol(f"Hazır süreç yavaşlatmıyor {top}", top[1] < top[0] * 1.05)
    kontrol("Kapatınca süreç kalmıyor", oku(m, "ps -eo comm | grep -cE '^(gorunum|hakkinda|yazilim-merkezi|yalin-ai)'") == "0")
    m.calistir("t0=$(date +%s%N); (firefox >/dev/null 2>&1 &); for i in $(seq 900); do xdotool search --onlyvisible --class firefox >/dev/null 2>&1 && break; sleep .02; done; echo FIREFOX $(( ($(date +%s%N)-t0)/1000000 )) ms; sleep 15", "genc", 90)
    m.resim("h4-firefox")
    m.calistir("(thunar >/dev/null 2>&1 &); sleep 5; xdotool mousemove 640 780; sleep 2", "genc")
    m.resim("h5-rihtim", True)
    m.calistir("apt-get install -y gnome-mines 2>&1 | tail -1", sure=300)
    m.calistir("for i in $(seq 40); do ls /home/genc/Masaüstü | grep -q Mines && break; sleep .5; done; echo $((i/2)) saniyede geldi")
    kontrol("Kurulan uygulama masaüstüne geldi", "Mines" in oku(m, "ls /home/genc/Masaüstü"))
    m.calistir("xdotool search --onlyvisible --class firefox windowminimize; pkill thunar; sleep 3", "genc")
    m.resim("h6-masaustu", True)
    m.calistir("apt-get purge -y gnome-mines 2>&1 | tail -1", sure=200)
    time.sleep(12)
    kontrol("Kaldırılınca simgesi gitti", "Mines" not in oku(m, "ls /home/genc/Masaüstü"))
    # Çubuk alta alınınca rıhtım onun üstüne çıkar
    m.calistir("xfconf-query -c xfce4-panel -p /panels/panel-1/position -s 'p=8;x=0;y=0'; sleep 4", "genc")
    m.resim("h9-cubuk-altta")
    yer = "eval $(xdotool getwindowgeometry --shell $(xdotool search --onlyvisible --class yalin-rihtim | tail -1)); echo $((Y+HEIGHT))"
    kontrol("Çubuk alttayken rıhtım üstünde", oku(m, yer, "genc") in ("768", "769", "770"))
    m.calistir("xfconf-query -c xfce4-panel -p /panels/panel-1/position -s 'p=6;x=0;y=0'; sleep 4", "genc")
    kontrol("Çubuk üste dönünce rıhtım yerine iniyor", oku(m, yer, "genc") in ("799", "800"))
    m.calistir("gorunum --duzen klasik; sleep 5", "genc")
    m.resim("h10-klasik")
    kontrol("Klasikte rıhtım yok", m.calistir("xdotool search --onlyvisible --class yalin-rihtim", "genc")[0] != 0)
    m.calistir("gorunum --duzen tek; sleep 5", "genc")
    m.resim("h11-tek")
    kontrol("Geri dönünce çubuk altta", oku(m, "xfconf-query -c xfce4-panel -p /panels/panel-1/position", "genc").startswith("p=8"))
    # Akıcı pencereler: sanal makinede ekran kartı yok, zorlayıp çalıştığını ve çökünce geri dönüldüğünü gör
    m.calistir("(YALIN_AKICI=1 setsid /usr/lib/dagitim/akici >/dev/null 2>&1 &); sleep 6; pgrep -a picom; cat /run/user/1000/yalin-picom.log | head; (gorunum >/dev/null 2>&1 &); sleep 5", "genc")
    m.resim("h7-akici", True)
    kontrol("Akıcı pencereler çalışıyor", not m.calistir("pgrep -x picom && test $(xfconf-query -c xfwm4 -p /general/use_compositing) = false", "genc")[0])
    m.calistir("pkill -9 -x picom; sleep 3; pkill -9 -x picom; sleep 4", "genc")
    kontrol("Çökünce Xfce çizimine dönüyor", m.calistir("pgrep -x picom", "genc")[0] == 1 and oku(m, "xfconf-query -c xfwm4 -p /general/use_compositing", "genc") == "true")
    m.calistir("killall gorunum; python3 - <<'S'\nimport runpy,sys\nsys.argv=['gorunum','--metin']\ng=runpy.run_path('/usr/' + 'bin/gorunum')\ng['duzen_uygula']('klasik')\nS\nsleep 8", "genc")
    m.resim("h8-klasik")
    kontrol("Klasik düzene dönülüyor", m.calistir("xdotool search --onlyvisible --class yalin-rihtim", "genc")[0] != 0)
    m.calistir("python3 - <<'S'\nimport runpy,sys\nsys.argv=['gorunum','--metin']\ng=runpy.run_path('/usr/' + 'bin/gorunum')\ng['duzen_uygula']('tek')\nS\nsleep 6; (thunar >/dev/null 2>&1 &); (mousepad >/dev/null 2>&1 &); sleep 5", "genc")
    m.resim("h10-tek", True)
    m.calistir("killall thunar mousepad; sleep 1", "genc")
    m.resim("h11-tek", True)
    m.bas("meta_l")
    time.sleep(3)
    m.resim("h12-tek-baslat", True)
    kontrol("Tek çubukta yeni Başlat açılıyor, rıhtım yok", not m.calistir("xdotool search --onlyvisible --class yalin-baslat", "genc")[0] and m.calistir("xdotool search --onlyvisible --class yalin-rihtim", "genc")[0] != 0)
    m.bas("esc")
    m.calistir("free -m | head -2; ps -eo pss,args --sort=-pss | head -14 | cut -c1-110; journalctl -b -p err --no-pager | tail -8")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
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
    kontrol("Duvar kağıdı yeni", "gol.jpg" in oku(m, "cat ~/.config/dagitim-duvar", "genc"))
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
                try:
                    m.calistir("uptime; systemctl list-jobs --no-pager | head -20; ps -eo pid,ppid,stat,etimes,args | grep -vE '\\[|sina-ajan' | tail -45; ls -t /var/log/timeshift | head -2; tail -15 /var/log/timeshift/$(ls -t /var/log/timeshift | head -1)", sure=20)
                except (OSError, ValueError) as h:
                    print("araç yok:", h, flush=True)
                    break
        m.a = None
        m.kapat()
        m = Makine(taban, 2048)
        giris(m, 60)
        m.resim("r2-dondu")
        kontrol("1.2'ye dönüldü", oku(m, ". /usr/share/dagitim/surum; echo $SURUM") == "1.2" and oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == "1.2")
        kontrol("Geri dönüşte kişisel dosya duruyor", oku(m, "cat /home/genc/dosyam.txt") == "benim")
        kontrol("Geri dönüşten sonra hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()


def gelistir(taban):
    """Yalın Geliştirici kurulu sistemde: kullanıcı servisleri, SQL Server, pencere."""
    m = Makine(taban, 6144)
    m.hazir_bekle()
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -8", sure=1500)
    m.kapat()
    m = Makine(taban, 6144)
    giris(m, 80)
    m.bas("alt+f4")
    m.calistir("(yalin-gelistirici >/tmp/yg.log 2>&1 &); sleep 5; cat /tmp/yg.log", "genc")
    m.resim("d1-ilk")
    m.calistir("/usr/lib/dagitim/guncelle-yardimci gelistirici web 2>&1 | grep -v status | tail -3; /usr/lib/dagitim/guncelle-yardimci gelistirici sql 2>&1 | grep -v status | tail -3", sure=900)
    py = "python3 -c 'import sys; sys.path.insert(0, \"/usr/share/dagitim\"); import gelistirici as g; {0}'"
    kontrol("Sunucular açıldı", oku(m, py.format('print(repr(g.web_ac()), g.web_calisiyor())'), "genc") == "'' True")
    m.calistir(py.format('g.proje_bos("dukkan"); g.proje_bos("blog"); g.web_yenile()'), "genc")
    kontrol("Proje adresi açılıyor", "Merhaba" in oku(m, "sleep 3; curl -s http://dukkan.localhost:8080/", "genc"))
    m.calistir("systemctl --user --no-pager status yalin-web yalin-veritabani | head -30; ss -ltnp | head -20", "genc")
    time.sleep(6)
    m.resim("d2-calisiyor", True)
    m.calistir("(yalin-tarayici --sorma http://localhost:8080/phpmyadmin/ >/dev/null 2>&1 &); sleep 30", "genc", 60)
    m.resim("d3-phpmyadmin", True)
    m.calistir("pkill -x firefox-esr", "genc")
    m.calistir("cat > /tmp/s.py <<'S'\nimport sys\nsys.path.insert(0, '/usr/share/dagitim')\nimport gelistirici as g\ntry:\n    g.sql_kur(lambda s: None)\n    print('SQLTAMAM' if g.sql_bekle(200) else 'SQLYOK', g.sql_durum())\n"
               "except Exception as h:\n    print('SQLHATA', h)\nS\npython3 /tmp/s.py > /tmp/s.log 2>&1; cat /tmp/s.log; podman logs --tail 5 yalin-sql; free -m", "genc", 900)
    kontrol("SQL Server çalışıyor", "SQLTAMAM" in oku(m, "cat /tmp/s.log"))
    time.sleep(6)
    m.resim("d4-sql", True)
    kontrol("Kapanıp yeniden açılıyor", oku(m, py.format('g.web_kapat(); print(g.web_calisiyor(), repr(g.web_ac()), g.web_calisiyor())'), "genc") == "False '' True")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "" and oku(m, "systemctl --user --failed --no-legend --plain", "genc") == "")
    m.kapat()


def wifi(taban):
    """Kartı olmayan makinede Wi-Fi'yi düzelt: yeni çekirdek gelir ve açılır. Sonra Broadcom yolu: kararlı çekirdeğe döner, sürücü derlenir."""
    m = Makine(taban, 3072)
    m.hazir_bekle()
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -4", sure=1500)
    r = m.calistir("/usr/lib/dagitim/guncelle-yardimci wifi > /tmp/w.log 2>&1; k=$?; grep -v status: /tmp/w.log | tail -8; exit $k", sure=1500)
    kontrol("Yeni çekirdek kuruldu", r[0] == 0)
    kontrol("İkinci basışta yapacak iş yok", m.calistir("/usr/lib/dagitim/guncelle-yardimci wifi >/dev/null 2>&1", sure=300)[0] == 5)
    m.kapat()
    m = Makine(taban, 3072)
    giris(m, 60)
    kontrol("Yeni çekirdekle açıldı", oku(m, "uname -r").startswith("7."))
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.bas("alt+f4")
    m.calistir("(donanim-kontrol >/dev/null 2>&1 &); sleep 15", "genc")
    m.resim("k1-donanim", True)
    kontrol("Secure Boot açıksa önce söylüyor", m.calistir("DENEME_BROADCOM=1 /usr/lib/dagitim/guncelle-yardimci wifi", sure=60)[0] == 6)
    r = m.calistir("DENEME_BROADCOM=kur /usr/lib/dagitim/guncelle-yardimci wifi > /tmp/w.log 2>&1; k=$?; grep -v status: /tmp/w.log | tail -8; dkms status; grep -n TOP_LEVEL /etc/grub.d/10_linux | head -2; exit $k", sure=1500)
    kontrol("Broadcom sürücüsü derlendi", r[0] == 0 and "installed" in oku(m, "dkms status"))
    m.calistir("apt-get -s --with-new-pkgs upgrade | grep -E '^(Inst|Remv) linux'; apt-cache policy linux-image-amd64 | head -4")
    m.kapat()
    m = Makine(taban, 3072)
    giris(m, 50)
    kontrol("Kapalı sürücü kararlı çekirdekle açılıyor", oku(m, "uname -r").startswith("6.12"))
    kontrol("Sürücü bu çekirdeğe hazır", m.calistir("modinfo wl | head -3; modinfo -n wl | grep -q $(uname -r)")[0] == 0)
    m.kapat()


def onarim(taban):
    """Güncelle, sonra giriş ekranını boz: üçüncü açılışta kendi kendine önceki hale dönmeli."""
    m = Makine(taban, 2048)
    giris(m, 90)
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; "
               "python3 -c \"import urllib.request as u;open('/usr/share/keyrings/dagitim.gpg','wb').write(u.urlopen('http://10.0.2.2:8000/anahtar.gpg').read())\"")
    # Önce yeni sürüm, sonra yeni yardımcıyla bir güncelleme daha (nokta 2.0'ı tutar)
    m.calistir("systemd-run --unit=yk --wait sh -c '/usr/lib/dagitim/guncelle-yardimci denetle; /usr/lib/dagitim/guncelle-yardimci yukle' >/tmp/yk.log 2>&1 &", sure=20)
    for _i in range(60):
        time.sleep(20)
        if oku(m, "systemctl is-active yk") != "active":
            break
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    m.calistir("systemd-run --unit=an /usr/lib/dagitim/geri-donus", sure=20)
    for _i in range(60):
        time.sleep(15)
        if oku(m, "systemctl is-active an") != "active":
            break
    kontrol("Nokta işaretlendi", oku(m, "cat /var/lib/dagitim-onarim/bekliyor").startswith("20"))
    m.calistir("echo iyi > /etc/onarim-deneme; echo benim > /home/genc/yeni.txt; sync")
    m.kapat()
    m = Makine(taban, 2048)  # Sağlam açılış işareti kaldırır
    giris(m, 90)
    kontrol("Sağlam açılış onaylandı", oku(m, "ls /var/lib/dagitim-onarim") == "")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.calistir("rm -f /etc/onarim-deneme; systemd-run --unit=an2 /usr/lib/dagitim/geri-donus", sure=20)
    for _i in range(60):
        time.sleep(10)
        if oku(m, "systemctl is-active an2") != "active":
            break
    m.calistir("cat /var/lib/dagitim-onarim/bekliyor; echo bozuk > /etc/onarim-deneme; mv /usr/bin/Xorg /usr/bin/Xorg.yok; mv /usr/lib/xorg/Xorg /usr/lib/xorg/Xorg.yok; sync")
    m.kapat()
    for i in (1, 2):
        m = Makine(taban, 2048)
        time.sleep(100)
        m.resim(f"o{i}-bozuk")
        kontrol(f"Bozuk açılış {i} sayıldı", oku(m, "cat /var/lib/dagitim-onarim/sayac") == str(i))
        m.kapat()
    m = Makine(taban, 2048)
    for i in range(14):
        time.sleep(30)
        if i < 6 or i % 3 == 0:
            m.resim(f"o3-donuyor{i:02}")
    m.a = None
    m.kapat()
    m = Makine(taban, 2048)
    giris(m, 60)
    m.resim("o4-onarildi")
    kontrol("Kendini onardı", oku(m, "ls /etc/onarim-deneme /usr/bin/Xorg.yok 2>/dev/null") == "" and oku(m, "test -x /usr/bin/Xorg && echo var") == "var")
    kontrol("Onarımda kişisel dosya duruyor", oku(m, "cat /home/genc/yeni.txt") == "benim")
    m.calistir("ls -la /timeshift /run/yalin-onarildi /var/lib/dagitim-onarim; journalctl -b -u dagitim-onarim --no-pager | tail; tail -5 /var/log/timeshift/*restore* | tail -30")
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
