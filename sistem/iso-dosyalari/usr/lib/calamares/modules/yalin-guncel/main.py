"""Kurulum sırasında internet varsa son güncellemeleri kurulan sisteme indirip yükler.
İnternet yoksa ya da bir şey ters giderse kurulum durmaz: sistem ISO'daki haliyle açılır, güncellemeyi sonra kendisi bulur."""
import os
import re
import shutil
import subprocess
import time

import libcalamares

durum, GUNLUK = "", []
SURE_LISTE, SURE_YALIN, SURE_INDIR = 120, 300, 1200


def yaz(m):
    """Sihirbazın günlüğüne ve kurulan sistemdeki /var/log/yalin-kurulum.log dosyasına."""
    libcalamares.utils.debug(m)
    GUNLUK.append(m)


def tr():
    d = libcalamares.globalstorage.value("localeConf") or {}
    return str(d.get("LANG") or os.environ.get("LANG", "tr")).startswith("tr")


def pretty_name():
    return "Son güncellemeler yükleniyor" if tr() else "Installing the latest updates"


def pretty_status_message():
    return durum or pretty_name()


def goster(t, e, oran):
    global durum
    durum = t if tr() else e
    libcalamares.job.setprogress(min(.99, max(.01, oran)))


def apt(kok, *a, sure=None, ilerle=None):
    """chroot içinde apt-get. Süre dolarsa durdurur. Sadece indirirken süre verilir: yarıda kesilen kurulum sistemi bozar."""
    k = ["chroot", kok, "env", "DEBIAN_FRONTEND=noninteractive", "LC_ALL=C.UTF-8", "apt-get", "-y", "-o", "APT::Status-Fd=1", "-o", "APT::Sandbox::User=root", "-o", "Acquire::Retries=2", "-o", "Acquire::http::Timeout=20",
         "-o", "Acquire::https::Timeout=20", "-o", "Dpkg::Use-Pty=0", "-o", "Dpkg::Options::=--force-confdef", "-o", "Dpkg::Options::=--force-confold", *a]
    if sure:
        k = ["timeout", "-k", "15", str(sure), *k]
    son = []
    with subprocess.Popen(k, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace") as s:
        for x in s.stdout:
            m = re.match(r"(dl|pm)status:[^:]*:([\d.]+):", x)
            if m and ilerle:
                ilerle(float(m[2]) / 100)
            elif not m:
                son = [*son[-11:], x.rstrip()]
    yaz(f"yalin-guncel: apt-get {' '.join(a)} -> {s.returncode}\n" + "\n".join(son))
    return s.returncode == 0


def kurulu(kok):
    c = subprocess.run(["chroot", kok, "dpkg-query", "-W", "-f", "${Package} ${Version} ${db:Status-Status}\n"], capture_output=True, text=True).stdout
    return dict(x.split()[:2] for x in c.splitlines() if x.endswith(" installed"))


def guncelle(kok):
    goster("İnternete bakılıyor", "Checking the internet", .01)
    # Kalıcı depolar ve ad çözümleme, /run burada geçici bir alan
    shutil.copyfile("/usr/share/dagitim/ubuntu.sources", kok + "/etc/apt/sources.list.d/ubuntu.sources")
    if os.path.exists(kok + "/etc/apt/sources.list"):
        os.unlink(kok + "/etc/apt/sources.list")
    hedef = os.path.realpath(kok + "/etc/resolv.conf") if not os.path.islink(kok + "/etc/resolv.conf") else os.path.join(kok, "run/systemd/resolve", os.path.basename(os.readlink(kok + "/etc/resolv.conf")))
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    shutil.copyfile("/etc/resolv.conf", hedef)
    if os.access("/usr/lib/yalin-kurulum/guncel-once", os.X_OK):  # Yalnız sınamada var
        subprocess.run(["/usr/lib/yalin-kurulum/guncel-once", kok])
    if not apt(kok, "update", sure=SURE_LISTE) and not apt(kok, "update", sure=SURE_LISTE):
        yaz("yalin-guncel: depolara ulaşılamadı, atlandı")
        return
    once = kurulu(kok)
    # GRUB'un paketi bu aşamada diski soruyor. Onu sonra Güncelleme Yöneticisi yeniler
    tut = [p for p in once if re.match(r"(grub|shim)", p)]
    subprocess.run(["chroot", kok, "apt-mark", "hold", *tut], stdout=subprocess.DEVNULL)
    politika = kok + "/usr/sbin/policy-rc.d"
    with open(politika, "w") as f:
        f.write("#!/bin/sh\nexit 101\n")
    os.chmod(politika, 0o755)
    try:
        yalin = [p for p in once if p.startswith("yalin-")]
        goster("Yalın'ın son sürümü alınıyor", "Getting the latest Yalın", .05)
        if apt(kok, "-d", "--only-upgrade", "install", *yalin, sure=SURE_YALIN):
            apt(kok, "--only-upgrade", "install", *yalin)
        ust = ("--with-new-pkgs", "upgrade")
        if apt(kok, "-d", *ust, sure=SURE_INDIR, ilerle=lambda o: goster(f"Güncellemeler indiriliyor: %{o * 100:.0f}", f"Downloading updates: {o * 100:.0f}%", .1 + o * .45)):
            apt(kok, "--no-download", *ust, ilerle=lambda o: goster(f"Güncellemeler yükleniyor: %{o * 100:.0f}", f"Installing updates: {o * 100:.0f}%", .55 + o * .43))
        else:
            yaz("yalin-guncel: indirme bitmedi, kalanı ilk açılışta")
        subprocess.run(["chroot", kok, "env", "DEBIAN_FRONTEND=noninteractive", "dpkg", "--force-confdef", "--force-confold", "--configure", "-a"])
        apt(kok, "clean")
    finally:
        os.unlink(politika)
        subprocess.run(["chroot", kok, "apt-mark", "unhold", *tut], stdout=subprocess.DEVNULL)
    sonra = kurulu(kok)
    n = sum(1 for p, v in sonra.items() if once.get(p) not in (None, v))
    yaz(f"yalin-guncel: {n} paket yenilendi")
    if n:  # İlk oturumdaki "Güncelleme yüklendi" bildirimi bunu okur
        os.makedirs(kok + "/var/lib/dagitim", exist_ok=True)
        with open(kok + "/var/lib/dagitim/kurulumda-guncellendi", "w") as f:
            f.write(f"{n}\n")


def run():
    kok = libcalamares.globalstorage.value("rootMountPoint")
    b = time.time()
    try:
        # Kabloyla ya da Wi-Fi'yle dışarı çıkılabiliyor mu? Değilse hiç bekletme
        c = subprocess.run(["nmcli", "-t", "networking", "connectivity", "check"], capture_output=True, text=True, timeout=25).stdout.strip()
        if c in ("none", "portal"):
            yaz(f"yalin-guncel: internet yok ({c}), atlandı")
        else:
            guncelle(kok)
    except Exception as h:  # Güncelleme yüzünden kurulum yarım kalmasın
        yaz(f"yalin-guncel: HATA {h!r}")
    yaz(f"yalin-guncel: {time.time() - b:.0f} saniye")
    try:
        with open(kok + "/var/log/yalin-kurulum.log", "w", encoding="utf-8") as f:
            f.write("\n".join(GUNLUK) + "\n")
    except OSError:
        pass
    return None
