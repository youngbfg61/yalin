"""Sanal makine sürücüsü: UEFI + Secure Boot, klavye, ekran görüntüsü ve kurulu sistemde komut çalıştırma."""
import base64
import json
import os
import shutil
import socket
import subprocess
import time

KOD = "/usr/share/OVMF/OVMF_CODE_4M.ms.fd"
DEG = "/usr/share/OVMF/OVMF_VARS_4M.ms.fd"
GORUNTU = os.environ.get("CIKTI", "goruntu")
TUS = {" ": "spc", "-": "equal", ".": "slash", "i": "apostrophe", "\n": "ret"}  # TR Q klavye

# Kurulu diske konan küçük aracı: gelen satırdaki komutu çalıştırır, sonucu geri yollar
AJAN = '''#!/usr/bin/python3
import json, os, subprocess, time
while not os.path.exists("/dev/virtio-ports/sina"):
    time.sleep(1)
f = os.open("/dev/virtio-ports/sina", os.O_RDWR)
if True:
    t = b""
    while True:
        p = os.read(f, 65536)
        if not p:
            time.sleep(.2); continue
        t += p
        while b"\\n" in t:
            s, t = t.split(b"\\n", 1)
            try:
                k = json.loads(s)
            except ValueError:
                continue
            a = ["bash", "-c", k["k"]] if not k.get("u") else ["runuser", "-u", k["u"], "--", "env", "DISPLAY=:0",
                 "XDG_RUNTIME_DIR=/run/user/1000", "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus", "LANG=tr_TR.UTF-8",
                 "HOME=/home/" + k["u"], "XDG_CURRENT_DESKTOP=XFCE", "bash", "-c", k["k"]]
            try:
                r = subprocess.run(a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=k.get("s", 60))
                c, o = r.returncode, r.stdout
            except subprocess.TimeoutExpired as h:
                c, o = 124, h.stdout or b""
            y = json.dumps({"c": c, "o": o.decode(errors="replace")[-60000:]}).encode() + b"\\n"
            while y:
                y = y[os.write(f, y):]
'''
BIRIM = "[Unit]\nDescription=Sinama\nStartLimitIntervalSec=0\n[Service]\nExecStart=/usr/local/sbin/sina-ajan\nRestart=always\nRestartSec=2\n[Install]\nWantedBy=multi-user.target\n"


class Makine:
    def __init__(self, disk, bellek=2048, iso=None, klasor="/tmp/makine", ag="user"):
        os.makedirs(klasor, exist_ok=True)
        os.makedirs(GORUNTU, exist_ok=True)
        self.k = klasor
        for x in ("qmp", "sina"):
            if os.path.exists(f"{klasor}/{x}"):
                os.remove(f"{klasor}/{x}")
        shutil.copy(DEG, f"{klasor}/vars")
        usb = ["-drive", f"if=none,id=u,format=raw,readonly=on,file={iso}", "-device", "usb-storage,drive=u,bootindex=1"] if iso else []
        self.s = subprocess.Popen([
            "qemu-system-x86_64", "-machine", "q35,smm=on", "-accel", "kvm", "-cpu", "host", "-smp", "2", "-m", str(bellek),
            "-global", "driver=cfi.pflash01,property=secure,value=on", "-global", "ICH9-LPC.disable_s3=1",
            "-drive", f"if=pflash,format=raw,unit=0,readonly=on,file={KOD}", "-drive", f"if=pflash,format=raw,unit=1,file={klasor}/vars",
            "-vga", "std", "-device", "qemu-xhci", "-device", "usb-tablet", *usb, "-audiodev", "none,id=ses", "-device", "intel-hda", "-device", "hda-duplex,audiodev=ses",
            "-drive", f"if=none,id=d,cache=unsafe,file={disk}", "-device", "virtio-blk-pci,drive=d,bootindex=2",
            "-device", "virtio-serial-pci", "-chardev", f"socket,id=s,path={klasor}/sina,server=on,wait=off",
            "-device", "virtserialport,chardev=s,name=sina", "-display", "none", "-qmp", f"unix:{klasor}/qmp,server=on,wait=off", "-nic", ag])
        for _ in range(50):
            time.sleep(0.2)
            if os.path.exists(f"{klasor}/qmp") and os.path.exists(f"{klasor}/sina"):
                break
        self.q = self._bagla("qmp")
        self.q.readline()
        self.qmp("qmp_capabilities")
        self.a = None

    def _bagla(self, ad, sure=None):
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(sure)
        s.connect(f"{self.k}/{ad}")
        if ad == "sina":
            self.as_ = s
        return s.makefile("rw", encoding="utf-8")

    def qmp(self, komut, **a):
        self.q.write(json.dumps({"execute": komut, "arguments": a}) + "\n")
        self.q.flush()
        while True:
            y = json.loads(self.q.readline())
            if "return" in y or "error" in y:
                return y

    def bas(self, *tuslar):
        for t in tuslar:
            self.qmp("send-key", keys=[{"type": "qcode", "data": x} for x in t.split("+")])
            time.sleep(0.15)

    def yaz(self, metin):
        self.bas(*(TUS.get(c, c) for c in metin))

    def tikla(self, x, y):
        def g(*o):
            self.qmp("input-send-event", events=list(o))
            time.sleep(0.2)
        g(*({"type": "abs", "data": {"axis": e, "value": v}} for e, v in (("x", x * 32767 // 1280), ("y", y * 32767 // 800))))
        for b in (True, False):
            g({"type": "btn", "data": {"down": b, "button": "left"}})

    def resim(self, ad, buyuk=False):
        self.qmp("screendump", filename=f"{self.k}/s.ppm")
        time.sleep(0.5)
        h = f"{GORUNTU}/{ad}.jpg"
        subprocess.run(["convert", f"{self.k}/s.ppm", *(["-quality", "88"] if buyuk else ["-resize", "1000x>", "-quality", "60"]), h], check=False)
        with open(h, "rb") as f:
            print(f"@@RESIM {ad}")
            print(base64.encodebytes(f.read()).decode().strip())
            print("@@SON", flush=True)

    def calistir(self, komut, kim="", sure=60, sessiz=False):
        """Kurulu sistemde komut. kim boşsa root. (çıkış kodu, çıktı)"""
        if self.a is None:
            self.a = self._bagla("sina", 600)
        self.a.write(json.dumps({"k": komut, "u": kim, "s": sure}) + "\n")
        self.a.flush()
        self.as_.settimeout(sure + 240)
        y = json.loads(self.a.readline())
        if not sessiz:
            print(f"$ {komut[:200]}\n{y['o'].rstrip()}\n[{y['c']}]", flush=True)
        return y["c"], y["o"]

    def hazir_bekle(self):
        """Araç yanıt verene kadar bekler (sistem açıldı)."""
        time.sleep(30)  # Araç kapıyı açmadan yollanan komut kaybolur
        return self.calistir("until systemctl is-active -q lightdm; do sleep 1; done; uptime -p", sure=240)

    def kapat(self):
        # Güç düğmesi oturumda soru sorar, o yüzden önce içeriden kapat
        if self.a:
            self.calistir("(sleep 1; systemctl poweroff) >/dev/null 2>&1 &", sessiz=True)
        else:
            self.qmp("system_powerdown")
        try:
            b = time.time()
            self.s.wait(120)
            b = time.time() - b
            kontrol(f"Kapanma 40 saniyeden kısa ({b:.0f})", b < 40)
        except subprocess.TimeoutExpired:
            kontrol("Kendi kendine kapandı", False)
            self.s.kill()
            self.s.wait()

    def kes(self):
        self.s.kill()
        self.s.wait()


SONUC = []


def ajan_koy(ham):
    """Kapalı diske sınama aracını yazar."""
    loop = subprocess.run(["losetup", "-fP", "--show", ham], check=True, capture_output=True, text=True).stdout.strip()
    time.sleep(1)
    subprocess.run(["fsck.ext4", "-p", loop + "p2"], check=False)
    os.makedirs("/mnt/kok", exist_ok=True)
    subprocess.run(["mount", loop + "p2", "/mnt/kok"], check=True)
    k = "/mnt/kok"
    try:
        with open(f"{k}/usr/local/sbin/sina-ajan", "w", encoding="utf-8") as f:
            f.write(AJAN)
        os.chmod(f"{k}/usr/local/sbin/sina-ajan", 0o755)
        with open(f"{k}/etc/systemd/system/sina.service", "w", encoding="utf-8") as f:
            f.write(BIRIM)
        b = f"{k}/etc/systemd/system/multi-user.target.wants/sina.service"
        if not os.path.lexists(b):
            os.symlink("/etc/systemd/system/sina.service", b)
        subprocess.run(["ls", "-la", f"{k}/etc/systemd/system/multi-user.target.wants", f"{k}/var/log/journal"], check=False)
    finally:
        subprocess.run(["umount", k], check=False)
        subprocess.run(["losetup", "-d", loop], check=False)


def kontrol(ad, tamam):
    SONUC.append(bool(tamam))
    print(f"@@{'GECTI' if tamam else 'KALDI'} {ad}", flush=True)
    return tamam
