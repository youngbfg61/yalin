#!/usr/bin/python3
"""Yayındaki ISO'yu 2 GB bellekli sanal makineye kurar, güncelleme sınamaları için disk hazırlar.
Kullanım (root): taban.py DOSYA.iso ÇIKTI.qcow2"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from makine import AJAN, BIRIM, Makine  # noqa: E402

iso, cikti = sys.argv[1:3]
ham = "/mnt/taban.raw"
subprocess.run(["truncate", "-s", "20G", ham], check=True)
m = Makine(f"{ham},format=raw", int(os.environ.get("BELLEK", "2048")), iso)
time.sleep(14)
m.bas("ret")
time.sleep(100)
m.resim("t1-canli")
m.bas("ctrl+alt+t")
time.sleep(6)
m.yaz("free -m\n")
time.sleep(1)
m.yaz("calamares-install-debian\n")
time.sleep(45)
m.resim("t2-sihirbaz")
for _ in range(3):
    m.bas("alt+s")
    time.sleep(10)
m.bas("tab", "tab", "tab")
m.bas("up", "spc")
time.sleep(5)
m.resim("t3-disk")
m.bas("alt+s")
time.sleep(4)
m.yaz("genc")
m.bas("tab", "tab", "tab")
m.yaz("deneme1")
m.bas("tab")
m.yaz("deneme1")
time.sleep(2)
m.bas("alt+s")
time.sleep(5)
m.resim("t4-ozet")
m.bas("alt+k")
time.sleep(3)
m.bas("alt+k")
for i in range(int(os.environ.get("DAKIKA", "13"))):
    time.sleep(60)
    if i % 4 == 3:
        m.resim(f"t5-kurulum{i:02}")
m.resim("t6-bitti")
m.kes()
loop = subprocess.run(["losetup", "-fP", "--show", ham], check=True, capture_output=True, text=True).stdout.strip()
time.sleep(1)
subprocess.run(["fsck.ext4", "-p", loop + "p2"], check=False)
os.makedirs("/mnt/kok", exist_ok=True)
subprocess.run(["mount", loop + "p2", "/mnt/kok"], check=True)
try:
    for y in ("boot/grub/grub.cfg", "home/genc"):
        if not os.path.exists("/mnt/kok/" + y):
            sys.exit(f"Kurulum bitmemiş: {y} yok")
    if os.path.exists("/mnt/kok/usr/bin/calamares"):
        sys.exit("Kurulum bitmemiş: sihirbaz hâlâ duruyor")
    with open("/mnt/kok/usr/local/sbin/sina-ajan", "w", encoding="utf-8") as f:
        f.write(AJAN)
    os.chmod("/mnt/kok/usr/local/sbin/sina-ajan", 0o755)
    with open("/mnt/kok/etc/systemd/system/sina.service", "w", encoding="utf-8") as f:
        f.write(BIRIM)
    os.symlink("/etc/systemd/system/sina.service", "/mnt/kok/etc/systemd/system/multi-user.target.wants/sina.service")
finally:
    subprocess.run(["umount", "/mnt/kok"], check=False)
    subprocess.run(["losetup", "-d", loop], check=False)
subprocess.run(["qemu-img", "convert", "-c", "-O", "qcow2", ham, cikti], check=True)
os.remove(ham)
