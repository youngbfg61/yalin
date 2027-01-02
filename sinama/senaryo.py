#!/usr/bin/python3
"""Bu daldan üretilen ISO'nun kurulu diskinde sınamalar. Kullanım (root): senaryo.py AD TABAN.qcow2"""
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
            duvar, uz = ("kapadokya", "jpg") if kod == "orman" else (kod, "png")
            m.calistir(f"pkill -f '[b]in/gorunum'; xfconf-query -c xsettings -p /Net/ThemeName -s Yalin-{kod}{ek}; xfconf-query -c xfwm4 -p /general/theme -s Yalin-{kod}{ek}; "
                       f"printf '/usr/share/backgrounds/dagitim/{duvar}{ek}.{uz}\\n5\\n' > ~/.config/dagitim-duvar; gorunum --oturum; (gorunum >/dev/null 2>&1 &); sleep 5", "genc")
            m.resim(f"site-{kod}{ek}", True)
    m.calistir("pkill -f '[b]in/gorunum'; sleep 1; baslat; sleep 3", "genc")
    kontrol("Tema değişince de açılıyor", not m.calistir("xdotool search --onlyvisible --class yalin-baslat; xprop -root _NET_ACTIVE_WINDOW", "genc")[0])
    m.resim("o1-menu")
    m.bas("esc")
    m.calistir("sysctl vm.swappiness vm.page-cluster; ls /etc/xdg/autostart; systemctl --failed --no-legend")
    bel = int(oku(m, "LC_ALL=C free -m | awk '/^Mem/{print $3}'"))
    kontrol(f"Boşta 1100 MB altı ({bel})", bel < 1100)
    m.calistir("(yalin-tarayici --sorma https://tr.wikipedia.org/wiki/T%C3%BCrkiye https://ubuntu.com >/dev/null 2>&1 &) ; sleep 45", "genc", 90)
    m.calistir("(libreoffice --writer >/dev/null 2>&1 &) ; sleep 40", "genc", 90)
    m.resim("o2-writer")
    m.calistir("free -m; swapon --show; cat /proc/pressure/memory")
    kontrol("Firefox ve Writer açık", not m.calistir("pgrep soffice.bin && pgrep -af '[f]irefox-esr' | cut -c1-120 | head -2 | grep .")[0])
    m.calistir("(yazilim-merkezi >/dev/null 2>&1 &) ; sleep 60", "genc", 90)
    m.resim("o3-merkez")
    m.calistir("free -m; ps -eo pss,args --sort=-pss | cut -c1-100 | grep -iE 'software|packagekit|yazilim' | head -5")
    m.bas("alt+f4")
    time.sleep(20)
    m.calistir("echo KAPANINCA; ps -eo pss,etimes,args --sort=-pss | cut -c1-100 | grep -iE 'software|packagekit|yazilim' | head -5")
    # Zorla: 12 ağır sekme daha
    m.calistir("for s in https://www.ntv.com.tr https://www.trthaber.com https://www.hurriyet.com.tr https://www.sahibinden.com https://www.trendyol.com "
               "https://www.youtube.com https://github.com https://www.hepsiburada.com https://www.bbc.com/turkce https://www.openstreetmap.org "
               "https://en.wikipedia.org/wiki/Istanbul https://www.reddit.com; do yalin-tarayici --new-tab $s >/dev/null 2>&1; sleep 7; done; sleep 20", "genc", 300)
    m.resim("o4-zor")
    m.calistir("free -m; swapon --show; cat /proc/pressure/memory; uptime; journalctl -b --no-pager | grep -iE 'earlyoom.*sending|out of memory|killed process' | tail")
    kontrol("Zorlanınca Firefox ayakta", not m.calistir("pgrep -af '[f]irefox-esr' | head -1 | grep .")[0])
    kontrol("Zorlanınca Writer ayakta", not m.calistir("pgrep soffice.bin")[0])
    kontrol("Zorlanınca masaüstü ayakta", not m.calistir("pgrep xfce4-panel && pgrep xfwm4 && pgrep xfdesktop")[0])
    b = time.time()
    m.calistir("timeout 30 thunar >/dev/null 2>&1 & sleep 5", "genc")
    m.resim("o5-dosyalar")
    print("yanıt süresi", round(time.time() - b, 1))
    m.kapat()


ERIS = r'''import os,sys,time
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
        if not a or os.environ.get("UYG","") not in (a.get_name() or ""): continue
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
    m.calistir("apt-get -qq -o DPkg::Lock::Timeout=300 update; DEBIAN_FRONTEND=noninteractive apt-get install -y xdotool gir1.2-atspi-2.0 2>&1 | tail -2", sure=900)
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
    # Ubuntu paketi
    m.yaz("setsid ma\n")
    time.sleep(12)
    m.resim("m2-ayrinti")
    m.calistir("for i in $(seq 60); do [ -e /var/lib/flatpak/appstream/flathub/x86_64/active/appstream.xml.gz ] && break; sleep 2; done; sleep 15", sure=200)
    m.calistir("sqlite3 -version >/dev/null 2>&1; python3 -c \"import sqlite3;b=sqlite3.connect('/home/genc/.cache/dagitim/katalog.db');print(b.execute('select count(*),sum(deb!=\\'\\'),sum(flat!=\\'\\'),sum(simge!=\\'\\') from uyg').fetchone(),b.execute('select * from bilgi where ad=\\'hata\\'').fetchone())\"")
    n = oku(m, "python3 -c \"import sqlite3;b=sqlite3.connect('/home/genc/.cache/dagitim/katalog.db');print(b.execute('select count(*) from uyg where flat>1 or length(flat)>0').fetchone()[0])\"")
    kontrol(f"Flathub listesi geldi ({n})", n.isdigit() and int(n) > 1000)
    m.resim("m2b-ayrinti")
    kontrol("Kur düğmesine basıldı (Ubuntu)", not m.calistir("bas Kur", "genc")[0])
    time.sleep(5)
    m.resim("m3-parola")
    m.yaz("deneme1\n")
    m.calistir("for i in $(seq 90); do dpkg-query -W gnome-mines >/dev/null 2>&1 && ! pgrep -x apt-get >/dev/null && break; sleep 2; done; sleep 4", sure=240)
    m.resim("m4-kuruldu")
    kontrol("Ubuntu uygulaması kuruldu", "ii" in oku(m, "dpkg-query -W -f '${db:Status-Abbrev}' gnome-mines"))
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
    kontrol("Ubuntu uygulaması kaldırıldı", "ii" not in oku(m, "dpkg-query -W -f '${db:Status-Abbrev}' gnome-mines 2>/dev/null"))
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
    m.calistir("pkill -f '[f]irefox-esr'; sleep 5", "genc")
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
    m.calistir("pkill -f '[f]irefox-esr'; sleep 3; (yalin-ai --sor 'gökyüzü neden mavi' >/dev/null 2>&1 &); sleep 5", "genc")
    m.resim("t4-sohbet-kur")
    m.calistir("pkill -f '[b]in/yalin-ai'; systemctl --user status yalin-sohbet.socket --no-pager | head -4; gorunum --duzen rihtim; sleep 6; cat ~/.config/dagitim-duzen", "genc")
    m.resim("h1b-rihtim", True)
    kontrol("Rıhtım açık", not m.calistir("xdotool search --onlyvisible --class yalin-rihtim", "genc")[0])
    kontrol("Masaüstü simgeleri", all(x in oku(m, "ls /home/genc/Masaüstü") for x in ("Bilgisayarım", "Dosyalarım", "İnternet")))
    kontrol("picom kendiliğinden başlamıyor", m.calistir("pgrep -x picom")[0] == 1)
    m.bas("meta_l")
    time.sleep(3)
    m.resim("h2-baslat", True)
    en = [int(x) for x in oku(m, "xdotool search --onlyvisible --class yalin-baslat getwindowgeometry --shell | grep -E 'WIDTH|HEIGHT' | cut -d= -f2", "genc").split()]
    kontrol(f"Menü ekranı kapatmıyor ({en})", len(en) == 2 and en[0] * en[1] < 1280 * 800 * .62)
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
    """Güncelleme Yöneticisi ile yeni sürüme geç, sonra geri dönüş noktasıyla öncekine dön."""
    surum, adi = os.environ["SURUM"], os.environ["SURUM_ADI"]
    m = Makine(taban, 2048)
    giris(m, 110)
    m.bas("alt+f4")
    onceki = oku(m, "dpkg-query -W -f '${Version}' yalin-temel")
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
    kontrol("Duvar kağıdı yeni", "kapadokya.jpg" in oku(m, "cat ~/.config/dagitim-duvar", "genc"))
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
        for i in range(10):
            time.sleep(20)
            m.resim(f"r0-{i}")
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
        m.calistir("journalctl --list-boots --no-pager | tail -4; journalctl -b -1 --no-pager -n 90 | cut -c1-190; tail -25 $(ls -t /var/log/timeshift/* | head -1)")
        kontrol("Önceki sürüme dönüldü", oku(m, ". /usr/share/dagitim/surum; echo $SURUM") == onceki and oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == onceki)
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
    m.calistir("pkill -f '[f]irefox-esr'", "genc")
    m.calistir("cat > /tmp/s.py <<'S'\nimport sys\nsys.path.insert(0, '/usr/share/dagitim')\nimport gelistirici as g\ntry:\n    g.sql_kur(lambda s: None)\n    print('SQLTAMAM' if g.sql_bekle(200) else 'SQLYOK', g.sql_durum())\n"
               "except Exception as h:\n    print('SQLHATA', h)\nS\npython3 /tmp/s.py > /tmp/s.log 2>&1; cat /tmp/s.log; podman logs --tail 5 yalin-sql; free -m", "genc", 900)
    kontrol("SQL Server çalışıyor", "SQLTAMAM" in oku(m, "cat /tmp/s.log"))
    time.sleep(6)
    m.resim("d4-sql", True)
    kontrol("Kapanıp yeniden açılıyor", oku(m, py.format('g.web_kapat(); print(g.web_calisiyor(), repr(g.web_ac()), g.web_calisiyor())'), "genc") == "False '' True")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "" and oku(m, "systemctl --user --failed --no-legend --plain", "genc") == "")
    m.kapat()


GECICI = "sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "


def wifi(taban):
    """Wi-Fi menüsü: çekirdeğin sanal telsiziyle gerçek bir ağ yayınla, panelden gör, parolayla bağlan. Sonra Wi-Fi'yi düzelt ve Broadcom yolu."""
    m = Makine(taban, 3072)
    m.hazir_bekle()
    m.calistir(GECICI + "apt-get -qq -o DPkg::Lock::Timeout=300 update; DEBIAN_FRONTEND=noninteractive apt-get install -y hostapd dnsmasq-base xdotool 2>&1 | tail -1; systemctl disable --now hostapd", sure=900)
    m.kapat()
    m = Makine(taban, 3072)
    giris(m, 60)
    m.bas("alt+f4")
    # İki sanal telsiz: biri modem (ayrı ağ alanında), öteki laptopun kartı
    m.calistir("""modprobe mac80211_hwsim radios=2; sleep 3; iw dev; ip netns add modem; P=$(basename $(ls -d /sys/class/net/wlan1/phy80211/device/ieee80211/phy* 2>/dev/null || readlink -f /sys/class/net/wlan1/phy80211)); iw phy $P set netns name modem
printf 'interface=wlan1\\ndriver=nl80211\\nssid=YalinDeneme\\nhw_mode=g\\nchannel=6\\nwpa=2\\nwpa_key_mgmt=WPA-PSK\\nrsn_pairwise=CCMP\\nwpa_passphrase=deneme123\\n' > /tmp/h.conf
ip netns exec modem ip addr add 192.168.77.1/24 dev wlan1; systemd-run --unit=modem ip netns exec modem hostapd /tmp/h.conf
sleep 3; systemd-run --unit=dhcp ip netns exec modem dnsmasq -k -p0 --interface=wlan1 --dhcp-range=192.168.77.10,192.168.77.50,1h; sleep 15; nmcli device; nmcli dev wifi rescan; sleep 8; nmcli dev wifi list""", sure=120)
    kontrol("Wi-Fi kartını NetworkManager yönetiyor", "wifi" in oku(m, "nmcli -t -f TYPE,STATE device | grep '^wifi:' | grep -v unmanaged"))
    kontrol("Kablolu ağı da NetworkManager yönetiyor", "ethernet:connected" in oku(m, "nmcli -t -f TYPE,STATE device"))
    kontrol("Ağ simgesi panelde", not m.calistir("pgrep -x nm-applet", "genc")[0])
    kontrol("Yayınlanan ağ görünüyor", "YalinDeneme" in oku(m, "nmcli -t -f SSID dev wifi list"))
    # Menüyü simgeye tıklayarak aç: nm-applet'in panel simgesini bul
    m.resim("w1-panel", True)
    m.calistir("sleep 1; xprop -root _NET_CLIENT_LIST >/dev/null; for x in $(xdotool search --class nm-applet); do xdotool getwindowgeometry $x; done", "genc")
    m.tikla(1059, 778)
    time.sleep(2)
    m.resim("w2-menu", True)
    m.bas("esc")
    r = m.calistir("nmcli --wait 40 dev wifi connect YalinDeneme password deneme123; sleep 3; nmcli -t -f DEVICE,TYPE,STATE,CONNECTION device; ip -4 addr show wlan0", sure=90)
    kontrol("Parolalı ağa bağlandı ve adres aldı", "192.168.77." in r[1])
    m.calistir("(donanim-kontrol >/dev/null 2>&1 &); sleep 15", "genc")
    m.resim("w3-donanim", True)
    kontrol("Donanım Kontrolü Wi-Fi'yi çalışıyor görüyor", not m.calistir("donanim-kontrol --metin | grep -i -A1 'wi-fi' | grep -i 'çalışıyor'", "genc")[0])
    m.calistir("pkill -f '[b]in/donanim-kontrol'; systemctl stop modem dhcp; modprobe -r mac80211_hwsim; ip netns del modem")
    # Kart yokken düğme
    r = m.calistir("/usr/lib/dagitim/guncelle-yardimci wifi > /tmp/w.log 2>&1; k=$?; grep -v status: /tmp/w.log | tail -8; exit $k", sure=1500)
    kontrol("Wi-Fi'yi düzelt çalışıyor", r[0] in (0, 5))
    kontrol("İkinci basışta yapacak iş yok", m.calistir("/usr/lib/dagitim/guncelle-yardimci wifi >/dev/null 2>&1", sure=300)[0] == 5)
    kontrol("Secure Boot açıksa önce söylüyor", m.calistir("DENEME_BROADCOM=1 /usr/lib/dagitim/guncelle-yardimci wifi", sure=120)[0] == 6)
    r = m.calistir("DENEME_BROADCOM=kur /usr/lib/dagitim/guncelle-yardimci wifi > /tmp/w.log 2>&1; k=$?; grep -v status: /tmp/w.log | tail -8; dkms status; exit $k", sure=1500)
    kontrol("Broadcom sürücüsü derlendi", r[0] == 0 and "installed" in oku(m, "dkms status"))
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()


def hizli(taban):
    """3.1: güncellemeyle gelen Hızlı Ayarlar gerçek ağ, ses ve bildirimlerle; listesi hiç inmemiş sistemde Yazılım Merkezi."""
    m = Makine(taban, 4096)
    giris(m, 60)
    m.bas("alt+f4")
    eski = oku(m, "xfconf-query -c xfce4-panel -p /panels/panel-1/plugin-ids | grep -E '^[0-9]+$' | tr '\\n' ' '", "genc")
    m.calistir("cat > /usr/local/share/eris.py <<'S'\n" + ERIS + "S\nprintf '#!/bin/sh\\npython3 /usr/local/share/eris.py \"$@\"\\n' > /usr/local/bin/bas; chmod +x /usr/local/bin/bas")
    m.calistir("gsettings set org.gnome.desktop.interface toolkit-accessibility true", "genc")
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; curl -s -o /usr/share/keyrings/dagitim.gpg http://10.0.2.2:8000/anahtar.gpg; "
               "/usr/lib/dagitim/guncelle-yardimci denetle | tail -3; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -8; "
               "DEBIAN_FRONTEND=noninteractive apt-get install -y gir1.2-atspi-2.0 hostapd dnsmasq-base 2>&1 | tail -1; systemctl disable --now hostapd", sure=1500)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    kontrol("Panel eklentisi güncellemeyle geldi", "ii" in oku(m, "dpkg-query -W -f '${db:Status-Abbrev}' xfce4-genmon-plugin"))
    # Yeni kurulmuş, hiç liste indirmemiş sistem
    m.calistir("find /var/lib/swcatalog /var/lib/flatpak/appstream /home/genc/.cache/dagitim /var/cache/swcatalog -type f -delete; find /var/lib/flatpak/appstream -type l -delete; ls -R /var/lib/swcatalog | head")
    m.calistir("systemctl stop NetworkManager; ip link set $(ls /sys/class/net | grep '^e' | head -1) down; systemctl disable NetworkManager")
    m.kapat()

    m = Makine(taban, 4096)
    giris(m, 70)
    m.resim("h0-masaustu", True)
    kontrol("Yeni manzara geldi", "kapadokya.jpg" in oku(m, "cat ~/.config/dagitim-duvar", "genc"))
    m.calistir("(yazilim-merkezi >/dev/null 2>&1 &); sleep 8", "genc")
    m.resim("h1-merkez-internetsiz", True)
    kontrol("İnternetsiz ilk açılışta ana sayfa dolu", not m.calistir("timeout 20 python3 /usr/local/share/eris.py VLC 3", "genc")[0])
    m.calistir("pkill -f '[b]in/yazilim-merkezi'; systemctl enable --now NetworkManager; sleep 12; nmcli device")
    m.calistir("(yazilim-merkezi >/dev/null 2>&1 &); sleep 4", "genc")
    m.resim("h2-merkez-iniyor")
    m.calistir("for i in $(seq 100); do python3 -c \"import sqlite3,sys;b=sqlite3.connect('/home/genc/.cache/dagitim/katalog.db');n=b.execute('select sum(deb!=\\'\\'),sum(flat!=\\'\\') from uyg').fetchone();print(n);sys.exit(not(n[0] and n[1] and n[1]>1000))\" 2>/dev/null && break; sleep 3; done; sleep 12", sure=400)
    n = oku(m, "python3 -c \"import sqlite3;print(*sqlite3.connect('/home/genc/.cache/dagitim/katalog.db').execute('select sum(deb!=\\'\\'),sum(flat!=\\'\\') from uyg').fetchone())\"").split()
    kontrol(f"Listelerin ikisi de kendiliğinden indi ({' '.join(n)})", len(n) == 2 and all(x.isdigit() and int(x) > 1000 for x in n))
    m.resim("h3-merkez-dolu", True)
    m.calistir("bas Oyunlar; sleep 3", "genc")
    m.resim("h4-kategori")
    m.calistir("pkill -f '[b]in/yazilim-merkezi'")

    # --- Hızlı Ayarlar
    kim = oku(m, "xfconf-query -c xfce4-panel -p /panels/panel-1/plugin-ids | grep -E '^[0-9]+$' | tr '\\n' ' '", "genc")
    kontrol(f"Çubukta Hızlı Ayarlar var ({eski} > {kim})", "40" in kim.split() and "10" not in kim.split())
    kontrol("Hızlı Ayarlar çalışıyor", not m.calistir("kill -0 $(cat /run/user/1000/yalin-cubuk/pid) && ps -o pss=,comm= -p $(cat /run/user/1000/yalin-cubuk/pid)")[0])
    m.calistir("""modprobe mac80211_hwsim radios=2; sleep 3; ip netns add modem; iw phy $(basename $(readlink -f /sys/class/net/wlan1/phy80211)) set netns name modem
printf 'interface=wlan1\\ndriver=nl80211\\nssid=YalinDeneme\\nhw_mode=g\\nchannel=6\\nwpa=2\\nwpa_key_mgmt=WPA-PSK\\nrsn_pairwise=CCMP\\nwpa_passphrase=deneme123\\n' > /tmp/h.conf
ip netns exec modem ip addr add 192.168.77.1/24 dev wlan1; systemd-run --unit=modem ip netns exec modem hostapd /tmp/h.conf
sleep 3; systemd-run --unit=dhcp ip netns exec modem dnsmasq -k -p0 --interface=wlan1 --dhcp-range=192.168.77.10,192.168.77.50,1h; sleep 12; nmcli dev wifi rescan; sleep 6; nmcli dev wifi list""", sure=120)
    m.calistir("notify-send -a 'Yazılım Merkezi' -i system-software-install 'GIMP kuruldu' 'Açmaya hazır'; sleep 7", "genc")
    m.calistir("cat ~/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml | grep -A14 plugin-7", "genc")
    m.resim("h5-cubuk", True)
    gor = "xdotool search --onlyvisible --class yalin-hizli"
    m.tikla(1200, 778)
    time.sleep(3)
    m.resim("h6-panel", True)
    kontrol("Çubuğa basınca açılıyor", not m.calistir(gor, "genc")[0])
    m.tikla(1200, 778)
    time.sleep(2)
    kontrol("Aynı yere basınca kapanıyor", m.calistir(gor, "genc")[0] != 0)
    m.bas("meta_l+a")
    time.sleep(3)
    kontrol("Win+A açıyor", not m.calistir(gor, "genc")[0])
    m.calistir("bas 'Wi-Fi listesi'; sleep 4; bas 'YalinDeneme, Parolalı'; sleep 3", "genc")
    m.yaz("yanlis123\n")
    time.sleep(3)
    m.resim("h7-baglaniyor")
    m.calistir("for i in $(seq 30); do nmcli -t -f NAME connection | grep -q YalinDeneme || break; sleep 2; done; sleep 3", sure=90)
    m.resim("h8-yanlis-parola", True)
    kontrol("Yanlış parolalı kayıt bırakılmıyor", "YalinDeneme" not in oku(m, "nmcli -t -f NAME connection"))
    # nm-applet kendi parola penceresini açtıysa kapat, paneli yeniden aç
    m.calistir("xdotool search --onlyvisible --class nm-applet windowclose; sleep 1; xdotool search --onlyvisible --class yalin-hizli >/dev/null || /usr/lib/dagitim/hizli-ayarlar-cubuk ac; sleep 2; bas 'Wi-Fi listesi' 2; sleep 3; bas 'YalinDeneme, Parolalı' 4; sleep 2", "genc")
    m.yaz("deneme123\n")
    time.sleep(20)
    m.resim("h9-baglandi", True)
    kontrol("Panelden yazılan parolayla Wi-Fi'ye bağlandı", "192.168.77." in oku(m, "ip -4 addr show wlan0"))
    m.calistir("xdotool search --onlyvisible --class yalin-hizli >/dev/null || /usr/lib/dagitim/hizli-ayarlar-cubuk ac; sleep 2; bas Geri 2; sleep 1; bas Sessiz; sleep 1; bas 'Koyu mod'; sleep 5", "genc")
    m.resim("h10-koyu", True)
    kontrol("Koyu mod düğmesi", oku(m, "xfconf-query -c xsettings -p /Net/ThemeName", "genc").endswith("-koyu"))
    kontrol("Sessiz düğmesi", oku(m, "xfconf-query -c xfce4-notifyd -p /do-not-disturb", "genc") == "true")
    m.calistir("bas Sessiz; bas 'Koyu mod'; sleep 4; bas Wi-Fi; sleep 4", "genc")
    kontrol("Wi-Fi düğmesi kapatıyor", oku(m, "nmcli radio wifi") == "disabled")
    m.bas("esc")
    # Ses tuşu
    m.calistir("pactl set-sink-volume @DEFAULT_SINK@ 40%", "genc")
    m.bas("volumeup")
    time.sleep(2)
    m.resim("h11-ses-tusu")
    kontrol("Ses tuşu çalışıyor", "45%" in oku(m, "LC_ALL=C pactl get-sink-volume @DEFAULT_SINK@", "genc"))
    # Bildirimler
    sahip = "busctl --user status org.freedesktop.Notifications | sed -n 's/^PID=//p'"
    kontrol("Bildirimleri Yalın gösteriyor", oku(m, f'[ "$({sahip})" = "$(cat /run/user/1000/yalin-cubuk/pid)" ] && ! pgrep -x xfce4-notifyd && echo evet', "genc") == "evet")
    m.calistir("systemctl --user start xfce4-notifyd.service; sleep 2; systemctl --user --failed --no-legend --plain", "genc")
    kontrol("Xfce'nin bildirim hizmeti araya girmiyor", m.calistir("pgrep -x xfce4-notifyd")[0] != 0)
    m.calistir("(notify-send -a 'Güncelleme Yöneticisi' -i system-software-update -t 60000 -A ac=Göster -A x=Sonra 'Yalın çıktı' '4 paket güncellenebilir.' > /tmp/ns.txt 2>/tmp/ns.err </dev/null &); sleep 1; notify-send -a 'Telefonunu Bağla' -i phone -t 60000 'Telefondan geldi' 'IMG_2044.jpg <b>Resimler</b> klasöründe'; notify-send -u critical 'Pil azaldı' '%7 kaldı'; sleep 3", "genc")
    m.resim("h11b-bildirim", True)
    m.calistir("bas Göster; sleep 2", "genc")
    kontrol("Bildirimdeki düğme çalışıyor", oku(m, "cat /tmp/ns.txt") == "ac")
    m.calistir("/usr/lib/dagitim/hizli-ayarlar-cubuk bildirim; sleep 3", "genc")
    m.resim("h11c-ayar", True)
    m.calistir("bas Geri; sleep 2", "genc")
    m.resim("h11d-merkez", True)
    m.calistir("bas Temizle; sleep 2; xdotool key Escape", "genc")
    kontrol("Bildirimler temizlendi", m.calistir("xdotool search --onlyvisible --class yalin-bildirim", "genc")[0] != 0)
    # Çökerse eski simgeler dönüyor mu
    m.calistir("for i in 1 2 3 4 5 6 7; do [ -e ~/.config/dagitim-hizli ] || break; kill -SEGV $(cat /run/user/1000/yalin-cubuk/pid); sleep 6; done; sleep 5", "genc", 120)
    kim = oku(m, "xfconf-query -c xfce4-panel -p /panels/panel-1/plugin-ids | grep -E '^[0-9]+$' | tr '\\n' ' '", "genc").split()
    m.resim("h12-geri-donus")
    kontrol("Panel açılamazsa eski simgeler geri geliyor", "40" not in kim and "10" in kim)
    m.calistir("timeout 20 notify-send -a Deneme 'Yedek' 'hizmet'; sleep 2", "genc")
    kontrol("Panel yokken bildirim yedek hizmetten geliyor", not m.calistir("pgrep -x xfce4-notifyd")[0])
    m.calistir("gorunum --hizli ac; sleep 12", "genc")
    kontrol("Panel dönünce bildirimleri geri alıyor", oku(m, f'[ "$({sahip})" = "$(cat /run/user/1000/yalin-cubuk/pid)" ] && echo evet', "genc") == "evet")
    m.resim("h13-yeniden", True)
    kontrol("Yeniden açılınca çalışıyor", not m.calistir("kill -0 $(cat /run/user/1000/yalin-cubuk/pid) && grep -q cubuk.png /run/user/1000/yalin-cubuk/durum")[0])
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.calistir("free -m; for p in $(pgrep -u genc -f dagitim/hazir); do echo $(cat /proc/$p/comm) $(awk '/^Pss:/{print $2}' /proc/$p/smaps_rollup); done")
    m.kapat()


def arac(taban):
    """3.1.1: yayındaki 3.1'den güncelle. Snap desteği, Docker ve Whaler, Notepad++, Postman, .NET, dışarıdan proje alma, harici ekran kartı."""
    m = Makine(taban, 6144)
    m.hazir_bekle()
    m.calistir("curl -sSL -o /var/tmp/eski.deb https://github.com/youngbfg61/yalin/releases/download/v3.1.1/yalin-temel_3.1.1_all.deb; apt-get -qq -o DPkg::Lock::Timeout=300 update; "
               "DEBIAN_FRONTEND=noninteractive apt-get install -y --allow-downgrades /var/tmp/eski.deb gir1.2-atspi-2.0 xdotool 2>&1 | tail -2; df -h /", sure=900)
    kontrol("Yayındaki 3.1.1 kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == "3.1.1")
    if m.calistir("python3 -c 'import gi; gi.require_version(\"Atspi\",\"2.0\")'")[0]:
        raise SystemExit("Sınama aracı kurulamadı, boşuna bekleme")
    m.calistir(GECICI + "/usr/lib/dagitim/guncelle-yardimci denetle | tail -2; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -6", sure=1500)
    kontrol("3.1.1'den yeni sürüme geçti", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    kontrol("Snap kendiliğinden gelmedi", m.calistir("command -v snap")[0] != 0)
    m.calistir("cat > /usr/local/share/eris.py <<'S'\n" + ERIS + "S\nprintf '#!/bin/sh\\npython3 /usr/local/share/eris.py \"$@\"\\n' > /usr/local/bin/bas; chmod +x /usr/local/bin/bas")
    # Parola pencereleri başka senaryoda sınanıyor, burada sorulmasın
    m.calistir("mkdir -p /etc/polkit-1/rules.d; printf 'polkit.addRule(function(a, s) { if (s.user == \"genc\") return polkit.Result.YES; });\\n' > /etc/polkit-1/rules.d/00-deneme.rules")
    m.kapat()

    m = Makine(taban, 6144)
    giris(m, 80)
    m.calistir("gsettings set org.gnome.desktop.interface toolkit-accessibility true; xset s off -dpms; xfconf-query -c xfce4-screensaver -p /saver/enabled -n -t bool -s false", "genc")
    m.bas("alt+f4")
    bekle = lambda kosul, sure: m.calistir(f"for i in $(seq {sure // 5}); do {kosul} && break; sleep 5; done; {kosul}", sure=sure + 30)[0] == 0  # noqa: E731

    # --- Snap desteği Yazılım Merkezi'nden
    m.calistir("(yazilim-merkezi --ara=notepad >/tmp/ym.log 2>&1 &); sleep 20", "genc")
    m.resim("a1-snap-kapali", True)
    m.calistir("bas 'Snap desteğini aç'; sleep 2; bas Aç", "genc", 60)
    kontrol("Snap desteği düğmeyle açıldı", bekle("snap list >/dev/null 2>&1 && [ -z \"$(pgrep -f '[g]uncelle-yardimci snap')\" ]", 600))
    time.sleep(15)
    m.resim("a2-snap-acik", True)
    m.calistir("cat /etc/apt/preferences.d/yalin-snapsiz; snap version")
    kontrol("Firefox ve Chromium yine Snap'e dönmüyor", "snap" not in oku(m, "LC_ALL=C apt-cache policy firefox | grep Candidate") and "(none)" in oku(m, "LC_ALL=C apt-cache policy chromium-browser | grep Candidate"))
    m.calistir("pkill -f '[b]in/yazilim-merkezi'; (yazilim-merkezi --snap=hello-world >/tmp/ym.log 2>&1 &); sleep 15", "genc")
    m.resim("a3-snap-ayrinti")
    m.calistir("bas Kur", "genc", 60)
    kontrol("Snap uygulaması Yazılım Merkezi'nden kuruldu", bekle("[ -e /snap/hello-world/current ]", 400))
    time.sleep(5)
    m.calistir("bas Kaldır; sleep 2; bas Kaldır", "genc", 60)
    kontrol("Snap uygulaması kaldırıldı", bekle("[ ! -e /snap/hello-world ]", 120))
    m.calistir("cat /tmp/ym.log; pkill -f '[b]in/yazilim-merkezi'")

    # --- Yalın Geliştirici
    m.calistir("(yalin-gelistirici >/tmp/yg.log 2>&1 &); sleep 6", "genc")
    m.resim("a4-gelistirici", True)
    m.calistir("bas 'Docker kur'; sleep 2", "genc", 60)
    m.resim("a5-docker-sor")
    m.calistir("bas Kur", "genc", 60)
    kontrol("Docker ve Whaler kuruldu", bekle("[ -e /var/lib/flatpak/app/com.github.sdv43.whaler/current ]", 1200))
    time.sleep(12)
    m.resim("a6-docker", True)
    m.calistir("cat /tmp/yg.log; docker version; docker compose version; getfacl -p /run/docker.sock; id genc; systemctl is-enabled docker.service docker.socket")
    kontrol("Docker oturumu kapatmadan çalışıyor", "Hello from Docker" in oku(m, "docker run --rm hello-world", "genc"))
    m.calistir("mkdir -p ~/Projeler/vitrin && cd ~/Projeler/vitrin && printf 'services:\\n  web:\\n    image: nginx:alpine\\n    ports: [\"8099:80\"]\\n' > compose.yaml && docker compose up -d 2>&1 | tail -3; docker run -d --name tek -p 8098:80 nginx:alpine; sleep 6", "genc", 300)
    kontrol("Compose sitesi açılıyor", "nginx" in oku(m, "curl -s http://localhost:8099/", "genc"))
    dinleyen = oku(m, "ss -ltnH | awk '{print $4}' | grep -E ':809[89]$' | sort | tr '\\n' ' '")
    kontrol(f"Kapılar ağa açılmıyor ({dinleyen})", bool(dinleyen) and all(x.startswith("127.0.0.1:") for x in dinleyen.split()))
    m.calistir("(flatpak run com.github.sdv43.whaler >/tmp/wh.log 2>&1 &); sleep 25; tail -5 /tmp/wh.log", "genc", 60)
    m.resim("a7-whaler", True)
    kontrol("Whaler açıldı", not m.calistir("xdotool search --onlyvisible --class whaler", "genc")[0])
    m.calistir("flatpak kill com.github.sdv43.whaler; sleep 2; bas Durdur; sleep 20; systemctl is-active docker.service docker.socket", "genc", 60)
    kontrol("Docker düğmeyle durdu", oku(m, "systemctl is-active docker.service") != "active")
    m.calistir("UYG=yalin-gelistirici bas Başlat; sleep 20", "genc", 60)
    kontrol("Docker düğmeyle açıldı", "nginx" in oku(m, "docker ps -a", "genc"))

    m.calistir("bas '.NET 10 SDK kur'", "genc", 60)
    kontrol(".NET 10 SDK kuruldu", bekle("dotnet --list-sdks 2>/dev/null | grep -q '^10' && ! pgrep -f '[g]uncelle-yardimci' >/dev/null", 900))
    kontrol(".NET programı derlenip çalışıyor", "Hello, World!" in oku(m, "export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1; mkdir -p /tmp/dn && cd /tmp/dn && dotnet new console --force >/dev/null && dotnet run", "genc"))
    time.sleep(6)
    m.calistir("bas 'Postman kur'", "genc", 60)
    kontrol("Postman kuruldu", bekle("[ -e /var/lib/flatpak/app/com.getpostman.Postman/current ]", 900))
    m.calistir("(flatpak run com.getpostman.Postman >/tmp/pm.log 2>&1 &); sleep 40", "genc", 90)
    m.resim("a8-postman", True)
    kontrol("Postman açıldı", not m.calistir("xdotool search --onlyvisible --class postman", "genc")[0])
    m.calistir("flatpak kill com.getpostman.Postman; sleep 5; bas 'Notepad++ kur'", "genc", 90)
    kontrol("Notepad++ kuruldu", bekle("snap list notepad-plus-plus >/dev/null 2>&1 && ! snap changes | grep -qE ' (Do|Doing) '", 1500))
    m.calistir("snap list; snap connections notepad-plus-plus; df -h /; ls /var/lib/snapd/desktop/applications")
    m.calistir("(snap run notepad-plus-plus >/tmp/np.log 2>&1 &); for i in $(seq 60); do xdotool search --onlyvisible --name 'Notepad++' >/dev/null && break; sleep 5; done; sleep 8; tail -15 /tmp/np.log", "genc", 400)
    m.resim("a9-notepad", True)
    kontrol("Notepad++ açıldı", not m.calistir("xdotool search --onlyvisible --name 'Notepad\\+\\+'", "genc")[0])
    m.calistir("pkill -f '[n]otepad'; sleep 3; cat /tmp/yg.log", "genc")
    m.resim("a10-gelistirici-son", True)
    kontrol("Snap uygulaması menü klasöründe", "notepad" in oku(m, "ls /var/lib/snapd/desktop/applications") and "/var/lib/snapd/desktop" in oku(m, "tr '\\0' '\\n' < /proc/$(pgrep -u genc -x xfce4-panel | head -1)/environ | grep XDG_DATA_DIRS"))

    # --- XAMPP'tan alma
    m.calistir("/usr/lib/dagitim/guncelle-yardimci gelistirici web 2>&1 | grep -v status | tail -2", sure=900)
    m.calistir("mkdir -p /tmp/xampp/htdocs/dashboard '/tmp/xampp/htdocs/Eski Dükkan'; echo '<?php $b=new mysqli(\"127.0.0.1\",getenv(\"K\"),getenv(\"P\")); echo \"eski site\";' > '/tmp/xampp/htdocs/Eski Dükkan/index.php'; "
               "printf 'CREATE TABLE urun (ad varchar(50));\\nINSERT INTO urun VALUES (\"çay\");\\n' > /tmp/dukkan.sql; sed -i 's/.*/<?php echo \"eski site\";/' '/tmp/xampp/htdocs/Eski Dükkan/index.php'", "genc")
    al = oku(m, "python3 -c 'import sys; sys.path.insert(0,\"/usr/share/dagitim\"); import gelistirici as g; print(g.proje_al(\"/tmp/xampp/htdocs\"), repr(g.web_ac()), g.vt_al(\"/tmp/dukkan.sql\"), g.sorgu(\"select ad from dukkan.urun\").strip())'", "genc")
    kontrol(f"XAMPP projesi ve veritabanı alındı ({al})", "['eski-dukkan'] '' dukkan çay" in al)
    kontrol("Alınan site açılıyor", "eski site" in oku(m, "sleep 2; curl -s http://eski-dukkan.localhost:8080/", "genc"))

    # --- Harici ekran kartı: sahte donanımla
    m.calistir(r"""S=/tmp/sys; P=$S/devices/pci0000:00; mkdir -p $S/bus/pci/devices $S/bus/thunderbolt/devices/domain0 $S/bus/thunderbolt/devices/0-1 $P/0000:00:02.0 $P/0000:00:07.0/0000:03:00.0/0000:04:00.0 $S/bus/pci/drivers/i915 $S/bus/pci/drivers/amdgpu
K=$P/0000:00:07.0/0000:03:00.0/0000:04:00.0; echo 0x030000 > $P/0000:00:02.0/class; echo 0x8086 > $P/0000:00:02.0/vendor; echo 1 > $P/0000:00:02.0/boot_vga; echo 0x030000 > $K/class; echo 0x1002 > $K/vendor; echo 0 > $K/boot_vga
echo removable > $P/0000:00:07.0/0000:03:00.0/removable; ln -s $S/bus/pci/drivers/i915 $P/0000:00:02.0/driver; ln -s $S/bus/pci/drivers/amdgpu $K/driver; ln -s $P/0000:00:02.0 $S/bus/pci/devices/0000:00:02.0
echo Razer > $S/bus/thunderbolt/devices/0-1/vendor_name; echo 'Core X' > $S/bus/thunderbolt/devices/0-1/device_name; echo 0 > $S/bus/thunderbolt/devices/0-1/authorized; chown -R genc $S""")
    m.calistir("pkill -f '[y]alin-gelistirici'; (DAGITIM_SYS=/tmp/sys guc-ekran --izle >/tmp/iz.log 2>&1 &); (DAGITIM_SYS=/tmp/sys guc-ekran >/tmp/gk.log 2>&1 &); sleep 7", "genc")
    m.resim("a11-harici-izin", True)
    m.calistir("echo 1 > /tmp/sys/bus/thunderbolt/devices/0-1/authorized; ln -s /tmp/sys/devices/pci0000:00/0000:00:07.0/0000:03:00.0/0000:04:00.0 /tmp/sys/bus/pci/devices/0000:04:00.0; sleep 9; cat /tmp/iz.log /tmp/gk.log", "genc")
    m.resim("a12-harici-hazir", True)
    kontrol("Harici AMD kart seçiliyor", oku(m, "DAGITIM_SYS=/tmp/sys /usr/lib/dagitim/kartla --goster", "genc") == "DRI_PRIME=pci-0000_04_00_0")
    m.calistir("cd /tmp/sys/devices/pci0000:00/0000:00:07.0/0000:03:00.0/0000:04:00.0; echo 0x10de > vendor; rm driver; mkdir -p /tmp/sys/bus/pci/drivers/nvidia; ln -s /tmp/sys/bus/pci/drivers/nvidia driver", "genc")
    kontrol("Harici NVIDIA kart seçiliyor", "__NV_PRIME_RENDER_OFFLOAD=1" in oku(m, "DAGITIM_SYS=/tmp/sys /usr/lib/dagitim/kartla --goster", "genc"))
    kontrol("Harici kart yokken uygulama yine açılıyor", oku(m, "/usr/lib/dagitim/kartla echo tamam", "genc").endswith("tamam"))
    m.calistir("pkill -f '[g]uc-ekran'")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()
    m = Makine(taban, 4096)
    giris(m, 90)
    m.calistir("systemd-analyze | head -1; free -m | head -2; cat /var/log/Xorg.0.log | grep -E '\\(EE\\)|yalin' | head", "")
    m.resim("a13-yeniden", True)
    kontrol("Docker açılışta bekliyor, çalışmıyor", oku(m, "systemctl is-active docker.service") != "active" and oku(m, "systemctl is-active docker.socket") == "active")
    kontrol("Açılıştan sonra hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()


def masa(taban):
    """3.3: yeni giriş ekranı, tek Ayarlar, pencere yerleşimleri, çubuk önizlemesi, kilit ekranı ve giriş ekranının yedeği."""
    m = Makine(taban, 4096)
    m.hazir_bekle()
    m.calistir(GECICI + "/usr/lib/dagitim/guncelle-yardimci denetle | tail -2; /usr/lib/dagitim/guncelle-yardimci yukle 2>&1 | grep -v status | tail -6; DEBIAN_FRONTEND=noninteractive apt-get install -y gir1.2-atspi-2.0 xdotool 2>&1 | tail -1", sure=1500)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    m.calistir("cat > /usr/local/share/eris.py <<'S'\n" + ERIS + "S\nprintf '#!/bin/sh\\npython3 /usr/local/share/eris.py \"$@\"\\n' > /usr/local/bin/bas; chmod +x /usr/local/bin/bas")
    if m.calistir("python3 -c 'import gi; gi.require_version(\"Atspi\",\"2.0\")'")[0]:
        raise SystemExit("Sınama aracı kurulamadı, boşuna bekleme")
    m.calistir("mkdir -p /etc/polkit-1/rules.d; printf 'polkit.addRule(function(a, s) { if (s.user == \"genc\") return polkit.Result.YES; });\\n' > /etc/polkit-1/rules.d/00-deneme.rules")
    m.calistir("mkdir -p ~/.config; printf 3.2 > ~/.config/dagitim-surum", "genc")  # Önceki sürümü kullanmış biri gibi
    m.kapat()

    # --- Giriş ekranı
    m = Makine(taban, 4096)
    m.hazir_bekle()
    time.sleep(25)
    m.calistir("cat /etc/lightdm/lightdm.conf | grep -v ^#; pgrep -af 'dagitim/giris|greeter'; ls -la /var/lib/lightdm/.cache/yalin /var/lib/lightdm/.cache 2>/dev/null; tail -5 /var/log/lightdm/seat0-greeter.log")
    kontrol("Giriş ekranı bizim", not m.calistir("pgrep -u lightdm -f dagitim/giris")[0])
    m.resim("s1-giris", True)
    m.yaz("yok9\n")
    time.sleep(6)
    m.resim("s2-yanlis", True)
    kontrol("Yanlış parolayla girilmiyor", m.calistir("pgrep -u genc -x xfce4-panel")[0] != 0)
    m.yaz("deneme1\n")
    time.sleep(60)
    kontrol("Doğru parolayla girildi", not m.calistir("pgrep -u genc -x xfce4-panel")[0])
    kontrol("Giriş ekranı sağlam işaretlendi", m.calistir("test -e /var/lib/lightdm/.cache/yalin/giris-basladi")[0] != 0)
    m.calistir("gsettings set org.gnome.desktop.interface toolkit-accessibility true; xset s off -dpms; xfconf-query -c xfce4-keyboard-shortcuts -lv | grep -E 'Super>(z|Left|Right|Up|Down|i)'; xfconf-query -c xfce4-screensaver -lv; cat ~/.xsession-errors | grep -vE 'WARN|^$' | tail -8", "genc")
    m.bas("alt+f4")

    # --- Ayarlar
    m.bas("meta_l+i")
    time.sleep(6)
    kontrol("Win+I Ayarlar'ı açıyor", not m.calistir("xdotool search --onlyvisible --name ' - Ayarlar'", "genc")[0])
    m.resim("s3-ayarlar", True)
    for s in ("gorunum", "ekran", "guc", "kart", "fare", "klavye", "dil", "guncelleme", "donanim", "erisim", "pencere", "acilis", "tur", "ses", "kullanici", "uygulama", "arac"):
        m.calistir(f"ayarlar {s}; sleep 4", "genc")
        m.resim(f"s4-{s}")
    kontrol("Xfce ayar penceresi hiç açılmadı", m.calistir("pgrep -u genc -af 'xfce4-(display|mouse|keyboard|power-manager|accessibility|mime|session)-settings|xfwm4-.*settings|[-]-socket-id='", "genc")[0] != 0)
    kontrol("Ayarlar tek pencere", oku(m, "xdotool search --onlyvisible --name ' - Ayarlar' | wc -l", "genc") == "1")
    kontrol("Dışarıya pencere taşmadı", m.calistir("xdotool search --onlyvisible --name '^(Görünüm|Dil ve Saat|Güç ve Ekran Kartı|Klavye|Ekran)$'", "genc")[0] != 0)
    # Parola ve ad: pencerenin kullandığı sınıfla
    m.calistir("cat > /tmp/h.py <<'S'\nimport sys\nsys.yalin_cocuk=True\nimport runpy\nsys.argv=['/usr/bin/ayarlar']\nh=runpy.run_path('/usr/bin/ayarlar',run_name='ayarlar_sinama')['Hesaplar']()\nb=h.hepsi()[0]\nfrom gi.repository import GLib\nh.cagir(b['yol'],'SetRealName',GLib.Variant('(s)',('Genç Deneme',)))\nh.parola(b['yol'],'deneme7')\nh.ekle('misafir1','Misafir','deneme8',False)\nprint([ (x['ad'],x['tam']) for x in h.hepsi()])\nS\npython3 /tmp/h.py", "genc", 60)
    kontrol("Ad değişti", "Genç Deneme" in oku(m, "getent passwd genc"))
    kontrol("Kullanıcı eklendi", "misafir1" in oku(m, "getent passwd misafir1; ls /home"))
    m.calistir("ayarlar kullanici; sleep 4", "genc")
    m.resim("s5-kullanici", True)
    m.calistir("xdotool search --onlyvisible --name ' - Ayarlar' windowclose; sleep 2", "genc")
    # Görünüm sayfası: tekerlek kaydırıyor, menü stili ve simge rengi gerçekten değişiyor
    m.calistir("(ayarlar gorunum >/tmp/ay.log 2>&1 &); sleep 8; cat /tmp/ay.log", "genc")
    m.resim("s4b-gorunum", True)
    py3 = "python3 -c \"import gi; gi.require_version('Gdk','3.0'); from gi.repository import Gdk; import sys; r=Gdk.get_default_root_window(); open(sys.argv[1],'wb').write(Gdk.pixbuf_get_from_window(r,0,0,r.get_width(),r.get_height()-60).get_pixels())\" "
    m.calistir("eval $(xdotool search --onlyvisible --name ' - Ayarlar' getwindowgeometry --shell); xdotool mousemove $((X+600)) $((Y+450)); sleep 1; " + py3 + "/tmp/k1; for i in 1 2 3 4; do xdotool click 5; sleep .3; done; sleep 1; " + py3 + "/tmp/k2; ls -l /tmp/k1 /tmp/k2", "genc")
    kontrol("Görünüm sayfası tekerlekle kayıyor", m.calistir("test -s /tmp/k2 && ! cmp -s /tmp/k1 /tmp/k2", "genc")[0] == 0)
    m.calistir("xdotool search --onlyvisible --name ' - Ayarlar' windowclose", "genc")
    g = "python3 -c 'import sys, runpy; sys.yalin_cocuk=True; sys.argv=[\"gorunum\"]; g=runpy.run_path(\"/usr/bin/gorunum\", run_name=\"x\"); "
    eni = []
    for i, st in enumerate(("izgara", "klasik", "genis", "sade")):
        m.calistir(g + f"g[\"menu_yaz\"](**g[\"MENU_STILLERI\"][{i}][2])'; sleep 1; baslat; sleep 3", "genc")
        eni.append(oku(m, "xdotool search --onlyvisible --class yalin-baslat getwindowgeometry --shell %@ | grep WIDTH", "genc"))
        m.resim(f"s4c-menu-{st}", True)
        m.bas("esc")
        time.sleep(1)
    kontrol(f"Menü stilleri değişiyor ({eni})", len(set(eni)) == 4)
    m.calistir(g + "g[\"menu_yaz\"](**g[\"MENU_STILLERI\"][0][2]); g[\"tema_uygula\"](\"kiremit\", True)'; sleep 4", "genc")
    m.resim("s4d-kiremit", True)
    kontrol("Simgeler temayla değişiyor", oku(m, "xfconf-query -c xsettings -p /Net/IconThemeName", "genc") == "Yalin-kiremit-koyu")
    m.calistir(g + "g[\"tema_uygula\"](\"orman\", False)'; sleep 2", "genc")
    kontrol("Açık temaya dönünce simgeler de dönüyor", oku(m, "xfconf-query -c xsettings -p /Net/IconThemeName", "genc") == "Yalin-orman")
    kontrol("Tek Wi-Fi simgesi", oku(m, "gsettings get org.gnome.nm-applet show-applet", "genc") == "false")

    # --- Xfce'nin komutları da Ayarlar'a gidiyor, ekran ve yenileme hızı
    m.calistir("xfce4-display-settings; sleep 4", "genc")
    kontrol("Xfce ekran ayarı yerine bizimki açılıyor", not m.calistir("xdotool search --onlyvisible --name '^Ekran - Ayarlar'", "genc")[0])
    m.calistir("xdotool search --onlyvisible --name ' - Ayarlar' windowclose; C=$(xrandr | awk '/ connected/{print $1; exit}'); xrandr --newmode 1024x768 78.80 1024 1040 1136 1312 768 769 772 800 +hsync +vsync; xrandr --addmode $C 1024x768; xrandr", "genc")
    py = "python3 -c 'import sys; sys.path.insert(0,\"/usr/share/dagitim\"); import ekran, pil; "
    ek = oku(m, py + "l=ekran.oku(); e=l[0]; print(e[\"ad\"], e[\"mod\"], e[\"modlar\"].get(\"1024x768\")); h=e[\"modlar\"][\"1024x768\"]; e[\"mod\"]=\"1024x768\"; print(len(h), *[(ekran.hz_sec(e[\"ad\"],x), ekran.oku()[0][\"hz\"]) for x in h] if ekran.uygula(l) else [\"olmadi\"])'; sleep 2; xrandr | grep '\\*'", "genc")
    kontrol(f"Çözünürlük ve yenileme hızı değişiyor ({ek!r})", "1024x768" in ek.split("\n")[-1] and "True" in ek and "olmadi" not in ek)
    m.calistir(py + "ekran.sakla(ekran.oku())'; xrandr -s 1280x800; " + py + "print(ekran.geri_yukle())'; sleep 1; xfconf-query -c displays -lv", "genc")
    kontrol("Oturum açılınca seçilen ekran ayarı geri geliyor", "1024x768" in oku(m, "xrandr | grep '\\*'", "genc"))
    m.calistir(py + "l=ekran.oku(); l[0].update(mod=\"1280x800\", hz=l[0][\"modlar\"][\"1280x800\"][0]); print(ekran.uygula(l)); ekran.sakla(ekran.oku())'; sleep 2", "genc")

    kontrol("Yeni duvar kağıtları geldi", oku(m, "cd /usr/share/backgrounds/dagitim && ls dag-evi.jpg koy.jpg akcaagac.jpg col.jpg | wc -l") == "4")
    m.calistir("(gorunum --duvar >/dev/null 2>&1 &); sleep 6", "genc")
    m.resim("s5c-duvar", True)
    m.calistir("python3 -c 'import sys; sys.yalin_cocuk=True; import runpy; sys.argv=[\"gorunum\"]; runpy.run_path(\"/usr/bin/gorunum\", run_name=\"sinama\")[\"duvar_uygula\"](\"/usr/share/backgrounds/dagitim/dag-evi.jpg\")'; pkill -f '[b]in/gorunum'; sleep 3", "genc")
    m.resim("s5d-dag", True)

    # --- "Güncelleme yüklendi" bildirimi: oturum açılınca ve oturum sürerken
    son = lambda: oku(m, "cat ~/.cache/dagitim/bildirimler.json; echo; cat ~/.config/dagitim-guncelleme-son", "genc")  # noqa: E731
    for _i in range(12):
        if "Güncelleme yüklendi" in son():
            break
        time.sleep(10)
    print(son(), flush=True)
    kontrol("Güncellemeden sonra 'Güncelleme yüklendi' bildirimi geldi", "Güncelleme yüklendi" in son())
    # Test sunucusu Amerika'da: kurulum günlüğü UTC, sistem ise 8 saat geride. Yeni güncelleme "eski" görünür (3.4.5'te düzeltilecek gerçek hata, Türkiye'de görülmez)
    m.calistir("timedatectl set-timezone Europe/Istanbul; t=$(date '+%Y-%m-%d  %H:%M:%S'); printf '\\nStart-Date: %s\\nCommandline: /usr/bin/unattended-upgrade\\nUpgrade: tzdata:amd64 (1, 2), curl:amd64 (3, 4)\\nEnd-Date: %s\\n' \"$t\" \"$t\" >> /var/log/apt/history.log")
    time.sleep(14)
    m.resim("s5e-yuklendi", True)
    kontrol("Oturum açıkken yapılan güncelleme de haber veriliyor", "2 paket yenilendi" in son())

    # --- Tarayıcının yeni yüzü: eski profilin üstüne de düzgün gelsin
    m.calistir("mkdir -p ~/.local/share/yalin-tarayici; echo 'user_pref(\"browser.startup.homepage\", \"file:///usr/share/yalin-tarayici/yeni.html\");' > ~/.local/share/yalin-tarayici/prefs.js; (yalin-tarayici --sorma >/tmp/yt.log 2>&1 &); sleep 30; xdotool search --onlyvisible --class yalin-tarayici getwindowname %@", "genc", 60)
    m.resim("s5f-tarayici", True)
    kontrol("Pencerede Yalın Tarayıcı yazıyor", "Yeni sekme — Yalın Tarayıcı" in oku(m, "xdotool getactivewindow getwindowname", "genc"))
    m.calistir("yalin-tarayici https://tr.wikipedia.org/; sleep 12; xdotool key super+Left; sleep 3", "genc", 60)
    m.resim("s5g-vikipedi", True)
    m.calistir("pkill -f '[f]irefox-esr'; sleep 4", "genc")

    # --- Pil: sahte donanımla (sanal makinede pil yok)
    m.calistir("""S=/tmp/ps; B=$S/class/power_supply/BAT1; mkdir -p $B $S/class/power_supply/ADP1 $S/class/backlight/i $S/bus/pci/devices/0000:0{0:02,1:00}.0/power; cd $B
echo Battery > type; echo Discharging > status; echo 64 > capacity; echo 34000000 > energy_now; echo 53000000 > energy_full; echo 54000000 > energy_full_design; echo 17000000 > power_now; echo 11900000 > voltage_now; echo 100 > charge_control_end_threshold
cd ..; echo Mains > ADP1/type; echo 0 > ADP1/online; echo 1000 > ../backlight/i/max_brightness; echo 900 > ../backlight/i/brightness
cd ../../bus/pci/devices; for k in 0000:00:02.0:0x8086:1 0000:01:00.0:0x10de:0; do y=${k%:*:*}; echo 0x030000 > $y/class; x=${k#$y:}; echo ${x%:*} > $y/vendor; echo ${x#*:} > $y/boot_vga; echo active > $y/power/runtime_status; echo on > $y/power/control; done; chown -R genc /tmp/ps""")
    m.calistir("systemctl status yalin-guc --no-pager | head -5; DAGITIM_SYS=/tmp/ps sh /usr/lib/dagitim/guc-sistem; udevadm verify /usr/lib/udev/rules.d/61-yalin-guc.rules")
    kontrol("NVIDIA kartının gücüne dokunulmuyor", oku(m, "cat /tmp/ps/bus/pci/devices/0000:01:00.0/power/control") == "on")
    m.calistir("pkill -u genc -f '[g]uc-ekran --izle'")
    m.calistir("powerprofilesctl set balanced; (DAGITIM_SYS=/tmp/ps guc-ekran --izle >/tmp/iz.log 2>&1 &); sleep 8; cat /tmp/iz.log; cat $XDG_RUNTIME_DIR/yalin-pil-onceki.json; powerprofilesctl", "genc")
    kontrol("Pilde güç tasarrufuna geçiyor", oku(m, "powerprofilesctl get", "genc") == "power-saver")
    m.calistir(py + "pil.Tasarruf().fise()'", "genc")
    kontrol("Fişe takınca eski moda dönüyor", oku(m, "powerprofilesctl get", "genc") == "balanced")
    oz = oku(m, "DAGITIM_SYS=/tmp/ps " + py + "import time; a=pil.Asistan(); time.sleep(2); a.olc(False); print(a.ozet())'", "genc")
    kontrol(f"Asistan nereye gittiğini söylüyor ({oz})", "17.0 watt" in oz and "kazandırır" in oz)
    m.calistir("(DAGITIM_SYS=/tmp/ps ayarlar guc >/tmp/ay.log 2>&1 &); sleep 12; cat /tmp/ay.log", "genc")
    m.resim("s5b-pil", True)
    m.calistir("xdotool search --onlyvisible --name ' - Ayarlar' windowclose", "genc")
    kontrol("Şarj sınırı komutu yalnız geçerli sayı alıyor", oku(m, "pkexec /usr/lib/dagitim/guncelle-yardimci pil sinir '80;id' >/dev/null 2>&1; echo $?", "genc") != "0")
    # Boşta kendi süreçlerimiz işlemciyi uyandırmasın: 20 saniyedeki uyanma sayısı
    m.calistir("sleep 15", "genc")
    uy = oku(m, "o() { for p in $(pgrep -u genc -f 'dagitim/|guc-ekran'); do echo $p $(cat /proc/$p/task/*/status 2>/dev/null | awk '/^voluntary/{t+=$2} END{print t+0}'); done | sort; }; o > /tmp/u1; sleep 20; o > /tmp/u2; join /tmp/u1 /tmp/u2 | while read p a b; do echo $((b-a)) $(tr '\\0' ' ' < /proc/$p/cmdline | cut -c1-60); done | sort -rn | tee /tmp/uy | awk '{t+=$1} END{print t}'", "genc")
    m.calistir("cat /tmp/uy; free -m | head -2; top -b -n1 | head -14", "genc")
    kontrol(f"Boşta 20 saniyede az uyanma ({uy})", uy.isdigit() and int(uy) < 200)

    # --- Çubukta önizleme ve yerleşim
    m.calistir("(thunar >/dev/null 2>&1 &); sleep 4; (mousepad >/dev/null 2>&1 &); sleep 4; xdotool mousemove 260 778; sleep 2", "genc")
    m.resim("s6-onizleme", True)
    gor = "xdotool search --onlyvisible --class yalin-pencereler"
    kontrol("Çubukta önizleme açılıyor", not m.calistir(gor, "genc")[0])
    m.calistir("xdotool mousemove 640 300; sleep 2", "genc")
    kontrol("Fare gidince önizleme kapanıyor", m.calistir(gor, "genc")[0] != 0)
    m.bas("meta_l+z")
    time.sleep(2)
    m.resim("s7-yerlesim", True)
    kontrol("Win+Z yerleşimleri açıyor", not m.calistir(gor, "genc")[0])
    m.bas("ret")
    time.sleep(2.5)
    m.resim("s8-oneri", True)
    m.bas("ret")
    time.sleep(2.5)
    m.resim("s9-yanyana", True)
    yer = oku(m, "for c in mousepad thunar; do for w in $(xdotool search --onlyvisible --class $c); do eval $(xdotool getwindowgeometry --shell $w); [ $WIDTH -gt 300 ] && echo $c $X $WIDTH; done; done", "genc")
    l = {x.split()[0].lower(): (int(x.split()[1]), int(x.split()[2])) for x in yer.split("\n") if len(x.split()) == 3}
    kontrol(f"İki pencere yan yana ({yer!r})", len(l) == 2 and abs(l["mousepad"][0]) <= 4 and abs(l["thunar"][0] - 640) <= 4 and all(abs(v[1] - 640) <= 8 for v in l.values()))
    m.calistir("killall thunar mousepad", "genc")

    # --- Kilit
    m.calistir("xfconf-query -c xfce4-screensaver -p /saver/enabled -n -t bool -s true; (xflock4 >/dev/null 2>&1 &); sleep 6; pgrep -af yalin-kilit; xfce4-screensaver-command --query", "genc", 40)
    m.resim("s10-kilit", True)
    kontrol("Kilit ekranı saatli", not m.calistir("pgrep -u genc -f 'libexec/xfce4-screensaver/[y]alin-kilit'")[0])
    m.bas("shift")
    time.sleep(3)
    m.resim("s11-parola", True)
    m.yaz("deneme7\n")
    time.sleep(6)
    m.calistir("xfce4-screensaver-command --query", "genc")
    kontrol("Yeni parolayla kilit açıldı", m.calistir("pgrep -u genc -f 'libexec/xfce4-screensaver/[y]alin-kilit'")[0] != 0)
    m.resim("s12-acildi")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")

    # --- Yedek: giriş ekranımız bozulursa kimse dışarıda kalmamalı
    m.calistir("mv /usr/lib/x86_64-linux-gnu/girepository-1.0/LightDM-1.typelib /root/; systemctl restart lightdm; sleep 20; pgrep -af 'greeter|dagitim/giris'", sure=60)
    m.resim("s13-yedek", True)
    kontrol("Bozulunca Ubuntu'nun giriş ekranı açılıyor", not m.calistir("pgrep -u lightdm -x lightdm-gtk-gre")[0])
    m.calistir("mv /root/LightDM-1.typelib /usr/lib/x86_64-linux-gnu/girepository-1.0/; rm -f /var/lib/lightdm/.cache/yalin/giris-basladi; cp /usr/lib/dagitim/giris /root/giris; sed -i 's/^        dm.connect_to_daemon_sync()/        dm.connect_to_daemon_sync(); os._exit(3)/' /usr/lib/dagitim/giris; systemctl restart lightdm; sleep 35; pgrep -af 'greeter|dagitim/giris'; cat /var/log/lightdm/lightdm.log | tail -5", sure=80)
    kontrol("Sonradan çökünce de Ubuntu'nunki açılıyor", not m.calistir("pgrep -u lightdm -x lightdm-gtk-gre")[0])
    m.calistir("cp /root/giris /usr/lib/dagitim/giris; rm -f /var/lib/lightdm/.cache/yalin/giris-basladi; systemctl restart lightdm; sleep 15")
    m.resim("s14-iki-kisi", True)
    kontrol("Düzelince yine bizimki", not m.calistir("pgrep -u lightdm -f dagitim/giris")[0])
    m.kapat()


def temel(taban):
    """Altyapı: Ubuntu Minimal + genel çekirdek, Snap yok, depolar karışmamış, ağ, ses, Bluetooth, grafik, sürücüler."""
    m = Makine(taban, 4096)
    giris(m, 90)
    m.resim("t0-tur", True)
    kontrol("İlk girişte tanıtım turu açılıyor", not m.calistir("xdotool search --onlyvisible --name Başlarken", "genc")[0])
    m.bas("alt+f4")
    time.sleep(2)
    m.resim("t1-masaustu", True)
    o = lambda k, kim="": oku(m, k, kim)  # noqa: E731
    m.calistir(GECICI + "apt-get -qq -o DPkg::Lock::Timeout=300 update", sure=300)
    m.calistir("cat /etc/os-release; uname -a; df -h /; free -m; systemd-analyze; systemctl list-units --type=service --state=running --no-legend | awk '{print $1}' | tr '\\n' ' '; dpkg-query -f '.\\n' -W | wc -l")
    kontrol("Ubuntu 26.04 LTS tabanı", "26.04" in o(". /usr/lib/os-release.ubuntu; echo $PRETTY_NAME") and o(". /etc/os-release; echo $ID $VERSION_CODENAME") == "ubuntu resolute")
    kontrol("Ubuntu Minimal kurulu", o("dpkg-query -W -f '${db:Status-Status}' ubuntu-minimal") == "installed")
    kontrol("Ubuntu genel çekirdeği", o("uname -r").endswith("-generic") and o("dpkg-query -W -f '${db:Status-Status}' linux-image-generic") == "installed")
    kontrol("Çekirdeğe ek ayar verilmemiş", not any(x in o("cat /proc/cmdline") for x in ("preempt", "pcie_aspm", "iwlwifi")))
    kontrol("Secure Boot açık", "enabled" in o("mokutil --sb-state"))
    kontrol("Tam linux-firmware", o("dpkg-query -W -f '${db:Status-Status}' linux-firmware") == "installed")
    for ad in ("intel-wireless", "realtek", "mediatek", "qualcomm-wireless", "broadcom-wireless", "marvell-wireless", "amd-graphics", "intel-graphics", "nvidia-graphics"):
        kontrol(f"Donanım yazılımı: {ad}", o(f"dpkg-query -W -f '${{db:Status-Status}}' linux-firmware-{ad}") == "installed")
    kontrol("Snap yok", o("dpkg-query -W -f '${db:Status-Status}' snapd 2>/dev/null; ls -d /snap /var/lib/snapd 2>/dev/null") in ("", "not-installed"))
    kontrol("Snap yanlışlıkla gelmiyor", m.calistir("apt-get -s install firefox 2>&1 | grep -i '^Inst snapd' && exit 1; LC_ALL=C apt-cache policy snapd | tee /dev/stderr | grep -q 'Candidate: (none)'", sure=200)[0] == 0)
    m.calistir("grep -rhE '^(URIs|Suites|Components)' /etc/apt/sources.list.d; cat /etc/apt/sources.list 2>/dev/null; apt-cache policy | grep -E 'http|origin'")
    kontrol("Depolar karışmamış", o("grep -rhE '^URIs|^deb ' /etc/apt/sources.list /etc/apt/sources.list.d 2>/dev/null | grep -vE 'archive.ubuntu.com|security.ubuntu.com|packages.mozilla.org|youngbfg61.github.io/yalin/ubuntu|10.0.2.2:8000'") == "")
    kontrol("Kurulu paketlerin kaynağı belli", o("apt list --installed 2>/dev/null | grep -E ',local\\]|\\[installed,local|/now ' | grep -v yalin-temel") == "")
    # Her kart ailesi için sürücü gerçekten bu çekirdekte var mı
    for ad, a in (("Intel AX211 (8086:51f1, 8086:0094)", "pci:v00008086d000051F1sv00008086sd00000094bc02sc80i00"), ("Intel AX200", "pci:v00008086d00002723sv00008086sd00000084bc02sc80i00"),
                  ("Intel BE200", "pci:v00008086d0000272Bsv00008086sd000000F4bc02sc80i00"), ("Realtek RTL8852BE", "pci:v000010ECd0000B852sv000010ECsd0000B852bc02sc80i00"),
                  ("Realtek RTL8821CE", "pci:v000010ECd0000C821sv000010ECsd0000C821bc02sc80i00"), ("MediaTek MT7921", "pci:v000014C3d00007961sv000014C3sd00007961bc02sc80i00"),
                  ("Qualcomm QCA6174", "pci:v0000168Cd0000003Esv0000168Csd00003361bc02sc80i00"), ("Qualcomm WCN6855", "pci:v000017CBd00001103sv000017CBsd00000108bc02sc80i00"),
                  ("Broadcom BCM43602", "pci:v000014E4d000043BAsv0000106Bsd00000133bc02sc80i00"), ("Realtek kablolu", "pci:v000010ECd00008168sv00001462sd00001234bc02sc00i00"),
                  ("Intel kablolu", "pci:v00008086d000015F3sv00008086sd00000000bc02sc00i00"), ("AMD ekran", "pci:v00001002d000073DFsv00001002sd00000000bc03sc00i00"),
                  ("Intel ekran", "pci:v00008086d0000A7A0sv00001462sd00001234bc03sc00i00"), ("NVIDIA ekran (nouveau)", "pci:v000010DEd000028E1sv00001462sd00001234bc03sc00i00"),
                  ("Bluetooth USB", "usb:v8087d0033dp0000dcE0dsc01dp01icE0isc01ip01in00"), ("Intel VMD disk", "pci:v00008086d0000A77Fsv00008086sd00000000bc01sc04i00")):
        kontrol(f"Sürücü var: {ad}", o(f"modprobe -R '{a}'") != "")
    kontrol("AX211 yazılımı var", o("ls /lib/firmware/iwlwifi-so-a0-gf-a0-89.ucode* /lib/firmware/iwlwifi-so-a0-gf-a0.pnvm* | wc -l") == "2")
    # Ağ
    kontrol("Ağ ve ad çözümleme", not m.calistir("nmcli general; resolvectl status | head -12; getent hosts archive.ubuntu.com")[0])
    kontrol("Kilitli Wi-Fi kartını açılışta uyandıran servis etkin", o("systemctl is-enabled wifi-uyandir") == "enabled" and o("systemctl show -P Result wifi-uyandir") == "success")
    kontrol("Ağ arayüzü çalışıyor", not m.calistir("pgrep -a nm-applet && command -v nm-connection-editor", "genc")[0])
    # Ses
    kontrol("Ses çıkışı var", "auto_null" not in o("pactl list short sinks", "genc") and o("pactl list short sinks", "genc") != "")
    kontrol("Ses çalınıyor", not m.calistir("head -c 200000 /dev/zero | timeout 10 pacat --rate=48000 --channels=2", "genc")[0])
    # Bluetooth: çekirdeğin sanal aygıtıyla
    m.calistir("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq bluez-test-tools >/dev/null 2>&1; modprobe hci_vhci; systemctl is-active bluetooth; (systemd-run --unit=bt $(command -v btvirt || ls /usr/lib/bluez/*/btvirt /usr/libexec/bluetooth/btvirt 2>/dev/null | head -1) -l2); sleep 5; bluetoothctl list", sure=300)
    kontrol("Bluetooth servisi aygıt görüyor", "Controller" in o("bluetoothctl list"))
    kontrol("Bluetooth arayüzü kurulu", not m.calistir("command -v blueman-manager blueman-applet")[0])
    # Grafik
    kontrol("3B çizim çalışıyor", "renderer" in o("glxinfo -B | grep -i renderer", "genc").lower())
    m.calistir("vainfo 2>&1 | tail -3; ls /usr/share/vulkan/icd.d; ubuntu-drivers devices; ubuntu-drivers list | head", "genc")
    # Yalın katmanı
    kontrol("Sistem dili Türkçe", "tr_TR.UTF-8" in o("cat /etc/default/locale") and o("locale -a | grep -ic tr_TR") != "0")
    kontrol("GTK Türkçe", o("python3 -c \"import gettext;print(gettext.translation('gtk30',languages=['tr']).gettext('_Cancel'))\"") not in ("", "_Cancel"))
    kontrol("Güvenlik güncellemesi Ubuntu'dan", "resolute-security" in o("LC_ALL=C unattended-upgrade --dry-run --debug 2>&1 | grep -i 'allowed origins'"))
    kontrol("Hatalı servis yok", o("systemctl --failed --no-legend --plain") == "")
    m.calistir("cat ~/.xsession-errors | grep -vE 'WARN|^$' | tail -15; journalctl -b -p err --no-pager | tail -25", "genc")
    m.calistir("(yalin-tarayici --sorma https://tr.wikipedia.org/ >/tmp/yt.log 2>&1 &); sleep 40", "genc", 80)
    m.resim("t2-tarayici", True)
    kontrol("Yalın Tarayıcı açılıyor", not m.calistir("xdotool search --onlyvisible --class yalin-tarayici; tail -3 /tmp/yt.log", "genc")[0])
    kontrol("Tarayıcı korumalı alanda çalışıyor", "denied" not in o("journalctl -k -b --no-pager | grep -i 'apparmor.*denied.*firefox' | head -3").lower())
    for u in ("hakkinda", "gorunum", "guc-ekran", "dil-saat", "guncelleme-yoneticisi", "yazilim-merkezi", "yalin-gelistirici", "telefon-bagla", "windowstan-tasin", "exe-ac", "baslarken"):
        kontrol(f"Açılıyor: {u}", not m.calistir(f"n=$(xdotool search --onlyvisible --name . 2>/dev/null | wc -l); ({u} >/tmp/u.log 2>&1 &); for i in $(seq 60); do sleep .25; [ $(xdotool search --onlyvisible --name . 2>/dev/null | wc -l) -gt $n ] && k=0 && break; done; tail -3 /tmp/u.log; pkill -f '[b]in/{u}'; pkill -x {u[:15]}; sleep 1; exit ${{k:-1}}", "genc")[0])
    m.calistir("pkill -f '[f]irefox-esr'; (hakkinda >/dev/null 2>&1 &); sleep 5", "genc")
    m.resim("t3-hakkinda")
    m.kapat()


def windows(taban):
    """Windows uygulamaları: yayında olmayan depo varken de Wine kuruluyor, 64 ve 32 bit programın penceresi açılıyor."""
    m = Makine(taban, 4096)
    giris(m, 60)
    m.bas("alt+f4")
    r = m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/yok#' /etc/apt/sources.list.d/dagitim.sources; /usr/lib/dagitim/guncelle-yardimci denetle >/tmp/d.log 2>&1; k=$?; grep -v status: /tmp/d.log | tail -4; exit $k", sure=300)
    kontrol("Bizim depo yokken de denetleniyor", r[0] == 0)
    r = m.calistir("/usr/lib/dagitim/guncelle-yardimci wine >/tmp/w.log 2>&1; k=$?; grep -v status: /tmp/w.log | tail -4; exit $k", sure=1500)
    kontrol("Wine kuruldu", r[0] == 0 and not m.calistir("wine --version", "genc", 120)[0])
    # Kullanıcı gibi: dosyaya çift tıklama (xdg-open) ve uçbirimden elle yazma. Aracın arkadan doğrudan başlattığı Wine pencere açmıyor
    m.calistir("cd; curl -sSfO http://10.0.2.2:8000/deneme64.exe; curl -sSfO http://10.0.2.2:8000/deneme32.exe", "genc")
    acik = "for i in $(seq 120); do xdotool search --onlyvisible --name '^Deneme$' && exit 0; sleep 1; done; cat ~/.cache/exe-ac.log | tail -n 8; exit 1"
    for b in ("64", "32"):
        m.calistir(f"cd; (xdg-open deneme{b}.exe >/dev/null 2>&1 &); sleep 8", "genc")
        m.resim(f"x1-sor{b}")
        m.bas("tab", "tab", "ret")
        kontrol(f"{b} bit program çift tıklamayla açıldı", not m.calistir(acik, "genc", 150)[0])
        time.sleep(2)
        m.resim(f"x2-program{b}")
        m.bas("ret")
        time.sleep(8)
    m.bas("ctrl+alt+t")
    time.sleep(5)
    for b in ("64", "32"):
        m.yaz(f"wine deneme{b}.exe\n")
        kontrol(f"{b} bit program uçbirimden açıldı", not m.calistir(acik, "genc", 150)[0])
        time.sleep(2)
        m.resim(f"x3-ucbirim{b}")
        m.bas("ret")
        time.sleep(8)
    m.kapat()


def nvidia(taban):
    """NVIDIA: kart yok ama Ubuntu'nun imzalı hazır modülü kuruluyor mu, Secure Boot açıkken çekirdek imzayı kabul ediyor mu?"""
    m = Makine(taban, 4096)
    m.hazir_bekle()
    m.calistir(GECICI + "apt-get -qq -o DPkg::Lock::Timeout=300 update", sure=300)
    kontrol("Kart yoksa söylüyor", m.calistir("/usr/lib/dagitim/guncelle-yardimci nvidia > /tmp/n0.log 2>&1", sure=300)[0] == 3)
    # RTX 4050 Laptop'un kimliğiyle Ubuntu hangi sürücüyü seçiyor
    m.calistir("apt-cache search --names-only '^nvidia-driver-[0-9]+(-open)?$' | sort -V | tail -4")
    p = oku(m, "for p in $(apt-cache search --names-only '^nvidia-driver-[0-9]+-open$' | awk '{print $1}' | sort -Vr); do x=${p#nvidia-driver-}; apt-cache show linux-modules-nvidia-$x-generic >/dev/null 2>&1 && "
               "apt-cache show $p | grep -qi 'pci:v000010DEd000028E1' && { echo $p; break; }; done")
    kontrol(f"RTX 4050 için imzalı modüllü sürücü var ({p})", p.startswith("nvidia-driver-"))
    r = m.calistir(f"DENEME_NVIDIA={p} /usr/lib/dagitim/guncelle-yardimci nvidia > /tmp/n.log 2>&1; k=$?; grep -v status: /tmp/n.log | tail -6; exit $k", sure=1800)
    kontrol("NVIDIA sürücüsü kuruldu", r[0] == 0)
    m.calistir("modinfo nvidia | grep -E '^(version|signer|vermagic)'; dkms status; mokutil --sb-state")
    kontrol("Modül Canonical imzalı", "Canonical" in oku(m, "modinfo -F signer nvidia"))
    r = m.calistir("modprobe nvidia; dmesg | tail -5")
    kontrol("Secure Boot imzayı reddetmiyor", "Key was rejected" not in r[1] and "Required key" not in r[1])
    m.kapat()
    m = Makine(taban, 4096)
    giris(m, 50)
    m.resim("n1-masaustu")
    kontrol("Sürücüden sonra masaüstü açılıyor", not m.calistir("pgrep xfce4-panel", "genc")[0])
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


def yenile(taban):
    """Güncellemeden sonra arka plan programları yeniden başlatmadan yenilenmeli. Deneme kanalı açılıp kapanmalı."""
    m = Makine(taban, 3072)
    m.hazir_bekle()
    m.calistir(GECICI + "apt-get -qq -o DPkg::Lock::Timeout=300 update; apt-get install -y -qq -o DPkg::Lock::Timeout=300 yalin-temel 2>&1 | tail -3", sure=900)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    m.kapat()
    m = Makine(taban, 3072)
    giris(m, 90)
    m.bas("alt+f4")
    sor = "pgrep -u genc -x baslat; pgrep -u genc -x hizli-ayarlar; pgrep -u genc -f '[d]agitim/hazir$' | head -1"
    once = oku(m, sor).split()
    m.calistir("(uygulama=1; guc-ekran >/dev/null 2>&1 &); sleep 5; pgrep -x guc-ekran", "genc")
    acik = oku(m, "pgrep -u genc -x guc-ekran")
    time.sleep(40)
    kontrol("Güncelleme yokken kendi kendine yenilenmiyor", oku(m, sor).split() == once)
    # Gerçek paketi yeniden kur: dosyaların tarihi değişir
    m.calistir("touch /usr/lib/dagitim/baslat /usr/share/dagitim/surum; apt-get install -y --reinstall yalin-temel 2>&1 | tail -2; touch /usr/share/dagitim/surum", sure=400)
    time.sleep(45)
    sonra = oku(m, sor).split()
    kontrol(f"Menü ve panel yenilendi ({once} > {sonra})", len(sonra) == 3 and len(once) == 3 and sonra[0] != once[0] and sonra[1] != once[1])
    kontrol("Açık uygulamaya dokunulmadı", acik and oku(m, "pgrep -u genc -x guc-ekran") == acik)
    time.sleep(30)
    kontrol("Bir kez yenileniyor", oku(m, sor).split() == sonra)
    m.calistir("pkill -x guc-ekran; printf '{\"genislik\": 1000, \"yukseklik\": 640, \"simge\": 60}' > ~/.config/dagitim-menu.json; baslat; sleep 3", "genc")
    m.resim("y1-menu", True)
    kontrol("Menü yeni ayarla açılıyor", any(int(x) >= 1000 for x in oku(m, "for w in $(xdotool search --onlyvisible --class baslat); do xdotool getwindowgeometry --shell $w | sed -n 's/^WIDTH=//p'; done", "genc").split()))
    m.bas("esc")
    m.calistir("(ayarlar >/dev/null 2>&1 &); sleep 5; pkill -x ayarlar", "genc")
    Y = "/usr/lib/dagitim/guncelle-yardimci deneme "
    m.calistir("sed -i 's#^URIs:.*#URIs: https://youngbfg61.github.io/yalin/ubuntu/#' /etc/apt/sources.list.d/dagitim.sources; " + Y + "ac")
    kontrol("Deneme kanalı açılıyor", "URIs: https://youngbfg61.github.io/yalin/deneme" in oku(m, "cat /etc/apt/sources.list.d/dagitim-deneme.sources") and "yalin/ubuntu" in oku(m, "cat /etc/apt/sources.list.d/dagitim.sources"))
    m.calistir("(guncelleme-yoneticisi >/dev/null 2>&1 &); sleep 12", "genc")
    m.resim("y2-yonetici", True)
    kontrol("Deneme kanalı kapanıyor", m.calistir(Y + "kapat; ls /etc/apt/sources.list.d/dagitim-deneme.sources")[0] != 0)
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.kapat()


def koruma(taban):
    """NVIDIA sürücüsü kuruldu, bilgisayar açılamıyor: ikinci denemede sürücü sökülmeli. İki kartlı dizüstünde hiç kurulmamalı."""
    m = Makine(taban, 4096)
    m.hazir_bekle()
    m.calistir(GECICI + "apt-get -qq -o DPkg::Lock::Timeout=300 update; apt-get install -y -qq -o DPkg::Lock::Timeout=300 yalin-temel 2>&1 | tail -3", sure=900)
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    m.calistir("mkdir -p /opt/ps/bus/pci/devices /opt/ps/class/power_supply/BAT1; echo Battery > /opt/ps/class/power_supply/BAT1/type; cd /opt/ps/bus/pci/devices; for k in a:0x8086:1 b:0x10de:0; do y=${k%%:*}; mkdir $y; echo 0x030000 > $y/class; x=${k#*:}; echo ${x%:*} > $y/vendor; echo ${x#*:} > $y/boot_vga; done")
    kontrol("İki kartlı dizüstünde sürücü kurulmuyor", m.calistir("DAGITIM_SYS=/opt/ps /usr/lib/dagitim/guncelle-yardimci nvidia")[0] == 7)
    kontrol("Tek kartta engel yok", m.calistir("/usr/lib/dagitim/iki-kart")[0] == 1)
    kontrol("Masaüstünde iki kart olsa da engel yok", m.calistir("mv /opt/ps/class/power_supply/BAT1 /opt/b; DAGITIM_SYS=/opt/ps /usr/lib/dagitim/iki-kart; k=$?; mv /opt/b /opt/ps/class/power_supply/BAT1; exit $k")[0] == 1)
    r = m.calistir("DENEME_NVIDIA=nvidia-driver-595-open /usr/lib/dagitim/guncelle-yardimci nvidia > /tmp/n.log 2>&1; k=$?; grep -v status: /tmp/n.log | tail -4; exit $k", sure=1800)
    kontrol("Sürücü kuruldu", r[0] == 0)
    m.kapat()
    V = "/var/lib/dagitim-onarim/"
    m = Makine(taban, 4096)  # Sağlam açılış
    giris(m, 60)
    kontrol("Sağlam açılışta sürücü kalıyor", oku(m, f"cat {V}surucu-iyi").startswith("nvidia-driver-595-open ") and oku(m, f"ls {V}") == "surucu-iyi")
    # Sürücü yeni kurulmuş say ve o varken giriş ekranını bozuk yap
    m.calistir(f"rm {V}surucu-iyi; mkdir -p /etc/systemd/system/lightdm.service.d; printf '[Service]\\nExecStartPre=/bin/sh -c \"[ ! -e /usr/bin/nvidia-smi ] || sleep infinity\"\\nTimeoutStartSec=infinity\\n' > /etc/systemd/system/lightdm.service.d/boz.conf; "
               "cat /etc/systemd/system/lightdm.service.d/boz.conf; ls -l /usr/bin/nvidia-smi; sync")
    m.kes()
    m = Makine(taban, 4096)
    time.sleep(75)
    m.resim("k1-takildi", True)
    kontrol("Birinci takılma sayıldı", oku(m, f"cat {V}surucu-sayac") == "1")
    m.kes()  # Kullanıcı güç tuşuna basılı tutuyor
    m = Makine(taban, 4096)
    b = time.time()
    for i in range(20):
        time.sleep(12)
        m.resim(f"k2-ikinci{i:02}")
    giris(m, 70)
    m.resim("k3-acildi", True)
    kontrol("İkinci denemede kendiliğinden açıldı", not m.calistir("pgrep xfce4-panel", "genc")[0])
    kontrol("Sürücü söküldü", oku(m, "dpkg -l | grep -E '^[a-z]+ +(nvidia-|libnvidia-|linux-(modules|objects|signatures)-nvidia)'") == "" and oku(m, "dpkg --audit") == "")
    kontrol("Açık sürücü yeniden kullanılabilir", oku(m, "modprobe -c | grep -E '^(blacklist|alias) nouveau( |$)'") == "" and "nouveau" in oku(m, "modprobe -n -v nouveau; modinfo -F filename nouveau"))
    kontrol("apt sağlam", m.calistir("apt-get check")[0] == 0)
    kontrol("Bildirim için işaret var", oku(m, "ls /run/yalin-surucu-sokuldu") == "/run/yalin-surucu-sokuldu")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    m.calistir("journalctl -b -1 -u dagitim-onarim --no-pager | tail -25; ls -la " + V)
    m.calistir("(DAGITIM_SYS=/opt/ps guc-ekran >/tmp/ge.log 2>&1 &); sleep 8; cat /tmp/ge.log", "genc")
    m.resim("k4-ayar", True)
    m.kapat()


def kurtar(taban):
    """Açılmayan sistemi kurulum USB'sinden tek komutla onar (site/onar)."""
    m = Makine(taban, 3072)
    giris(m, 60)
    m.calistir("sed -i 's#^URIs:.*#URIs: http://10.0.2.2:8000/#' /etc/apt/sources.list.d/dagitim.sources; "
               "python3 -c \"import urllib.request as u;open('/usr/share/keyrings/dagitim.gpg','wb').write(u.urlopen('http://10.0.2.2:8000/anahtar.gpg').read())\"")
    m.calistir("echo benim > /home/genc/dosyam.txt; mkdir -p /var/lib/dagitim-onarim /var/lib/lightdm/.cache/yalin; echo 2099 > /var/lib/dagitim-onarim/bekliyor; "
               "echo takildi > /var/lib/lightdm/.cache/yalin/giris-basladi; chown -R lightdm: /var/lib/lightdm/.cache; "
               "rm -f /boot/initrd.img-*; echo > /boot/grub/grub.cfg; sync; ls /boot")
    m.kes()
    m = Makine(taban, 3072)
    time.sleep(60)
    m.resim("u0-acilmiyor", True)
    m.kes()
    m = Makine(taban, 4096, os.environ["ISO"])
    time.sleep(14)
    m.bas("ret")
    time.sleep(100)
    m.bas("ctrl+alt+t")
    time.sleep(8)
    for c in "curl -L 10.0.2.2:8000/onar | sudo sh":  # Kullanıcının yazacağı gibi, TR Q klavyeyle
        m.bas({"L": "shift+l", ":": "shift+slash", "/": "shift+7", "|": "alt_r+equal"}.get(c) or {" ": "spc", "-": "equal", ".": "slash"}.get(c, c))
    m.resim("u1-komut", True)
    m.bas("ret")
    for i in range(16):
        time.sleep(30)
        if i % 3 == 1:
            m.resim(f"u2-onariyor{i:02}", True)
    m.resim("u3-bitti", True)
    m.kes()
    m = Makine(taban, 3072)
    giris(m, 60)
    m.resim("u4-acildi", True)
    m.calistir("cat /proc/cmdline; cat /var/log/yalin-onarim.txt | cut -c1-180 | head -120")
    kontrol("Yeniden açılıyor, masaüstü geldi", not m.calistir("pgrep xfce4-panel", "genc")[0])
    kontrol("Yeni sürüm kuruldu", oku(m, "dpkg-query -W -f '${Version}' yalin-temel") == os.environ["SURUM"])
    kontrol("NVIDIA kartı kapatılmadı", "module_blacklist" not in oku(m, "cat /proc/cmdline"))
    kontrol("Yedek giriş ekranı seçildi", "yalin-giris" not in oku(m, "ls /var/lib/lightdm/.cache/yalin/giris-son 2>/dev/null") and "SURUM" in oku(m, "cat /var/lib/lightdm/.cache/yalin/giris-basladi"))
    kontrol("Kendiliğinden geri dönüş kapalı", oku(m, "ls /var/lib/dagitim-onarim") == "")
    kontrol("Kişisel dosya duruyor", oku(m, "cat /home/genc/dosyam.txt") == "benim")
    kontrol("Artık kalmadı", oku(m, "ls /usr/sbin/policy-rc.d 2>/dev/null") == "" and oku(m, "dpkg --audit") == "")
    kontrol("Hatalı servis yok", oku(m, "systemctl --failed --no-legend --plain") == "")
    kontrol("Secure Boot açık", "enabled" in oku(m, "mokutil --sb-state"))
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
