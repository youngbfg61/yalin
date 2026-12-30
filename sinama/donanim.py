#!/usr/bin/python3
"""Donanım Kontrolü sahte bir bozuk dizüstünde doğru şeyi söylüyor mu? Kullanım: donanim.py DOSYA"""
import os
import subprocess
import sys
import tempfile

t = tempfile.mkdtemp()


def yaz(yol, metin, izin=0o644):
    y = t + yol
    os.makedirs(os.path.dirname(y), exist_ok=True)
    with open(y, "w", encoding="utf-8") as f:
        f.write(metin)
    os.chmod(y, izin)


for y, s in (("02:00.0", "0x028000"), ("00:1f.3", "0x040100"), ("01:00.0", "0x030000")):
    yaz(f"/kok/sys/bus/pci/devices/0000:{y}/class", s + "\n")
yaz("/kok/sys/class/power_supply/BAT0/energy_full", "20000000")
yaz("/kok/sys/class/power_supply/BAT0/energy_full_design", "50000000")
yaz("/kok/sys/class/power_supply/BAT0/capacity", "80")
yaz("/kok/sys/power/state", "freeze mem disk")
yaz("/kok/sys/power/suspend_stats/success", "3")
yaz("/kok/sys/power/suspend_stats/fail", "2")
yaz("/kok/proc/meminfo", "MemTotal:        1500000 kB\n")
yaz("/kok/proc/bus/input/devices", 'N: Name="AT Translated Set 2 keyboard"\n')
yaz("/bin/lspci", '#!/bin/sh\ncase "$2" in *02:00.0) echo "02:00.0 Network controller: Realtek RTL8821CE (rev 01)";; *1f.3) echo "00:1f.3 Audio device: Intel Smart Sound";; '
    '*) echo "01:00.0 VGA compatible controller: NVIDIA Corporation GA107";; esac\n', 0o755)
yaz("/bin/pactl", "#!/bin/sh\nprintf '1\\tauto_null\\tx\\n'\n", 0o755)
yaz("/bin/glxinfo", "#!/bin/sh\necho 'OpenGL renderer string: llvmpipe (LLVM 19)'\n", 0o755)
yaz("/bin/xrandr", "#!/bin/sh\necho '   1024x768      60.00*+'\n", 0o755)
yaz("/bin/nmcli", "#!/bin/sh\necho none\n", 0o755)
c = subprocess.run([sys.executable, sys.argv[1], "--metin"], capture_output=True, text=True,
                   env={**os.environ, "DONANIM_KOK": t + "/kok", "PATH": t + "/bin:" + os.environ["PATH"], "LANG": "tr_TR.UTF-8", "LC_ALL": "tr_TR.UTF-8"})
print(c.stdout, c.stderr)
eksik = [x for x in ("✗ Wi-Fi: Kart var ama çalışmıyor: Realtek RTL8821CE", "✗ Ses: Kart var ama ses çıkışı yok", "✗ Ekran kartı: Hızlandırma yok: NVIDIA", "! Ekran: 1024x768",
                     "! Dokunmatik yüzey", "! Pil: Sağlığı %40", "! Uyku: Son açılıştan beri 2 kez", "! Bellek: 1.4 GB") if x not in c.stdout]
print("BULUNAMADI:", eksik) if eksik else print("tamam")
sys.exit(bool(eksik))
