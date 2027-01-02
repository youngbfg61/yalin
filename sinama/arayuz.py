#!/usr/bin/python3
"""Her uygulamayı gerçek pencereyle açar, her sekmedeki her düğmeye basar. Çöken satır varsa hata verir.
Kurulu <KOD>-temel paketi ve bir X ekranı ister. pkexec ve benzerleri zararsız taklitlerle değiştirilir.
Kullanım: arayuz.py                (hepsi)
          arayuz.py --tek YOL ...  (içeriden kullanılır)"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

SURE = 260


def tek(yol, *arg):
    import resource
    resource.setrlimit(resource.RLIMIT_DATA, (2 << 30, 2 << 30))  # Belleği şişiren pencere makineyi düşürmesin, nerede olduğu görünsün
    import runpy
    import faulthandler
    import gi
    faulthandler.dump_traceback_later(SURE - 25, exit=True)
    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk
    basilan, tur, bos = set(), [0], [0]

    def gez(w, liste):
        liste.append(w)
        if isinstance(w, Gtk.Container):
            w.forall(gez, liste)

    def dolas():
        tur[0] += 1
        ust = [p for p in Gtk.Window.list_toplevels() if p.get_visible()]
        for p in ust:  # önce açılan soruları yanıtla
            if isinstance(p, Gtk.FileChooserDialog):
                p.set_filename(os.environ["SINAMA_RESIM"])
                GLib.timeout_add(700, lambda p=p: p.response(Gtk.ResponseType.ACCEPT) or False)
                return True
            if isinstance(p, Gtk.Dialog):
                m = p.get_property("text") if isinstance(p, Gtk.MessageDialog) else str(tur[0] % 2)  # Aynı soruya önce evet, sonra hayır
                p.response(Gtk.ResponseType.OK if m not in basilan and m != "0" else Gtk.ResponseType.CLOSE)
                if len(m) > 1:
                    basilan.discard(m) if m in basilan else basilan.add(m)
                return True
        hepsi = []
        for p in ust:
            gez(p, hepsi)
        # Sıra: sayfadaki her şey, sonra sayfa değiştirenler, en son pencereyi kapatanlar

        def sira(w):
            y = w.get_label() or "" if isinstance(w, Gtk.Button) else ""
            if y in ("Kur", "Install") and w.get_toplevel().get_title() in ("Yazılım Merkezi", "Software Center"):
                return -1  # Başka düğme sayfadan çıkarmadan
            return (4 if y in ("Vazgeç", "Cancel", "Kapat", "Close", "Bitti", "Done", "Dene", "Try") else 3 if y in ("Kur", "Install")
                    else 2 if isinstance(w, Gtk.Stack) else 1 if isinstance(w, Gtk.RadioButton) or y.endswith("…") else 0)
        hepsi.sort(key=sira)
        for w in hepsi:
            ad = (type(w).__name__, w.get_label() if isinstance(w, Gtk.Button) else "", hash(w))
            if ad in basilan or not w.is_sensitive() or isinstance(w, Gtk.Scrollbar):
                continue
            if isinstance(w, Gtk.Stack):
                for c in w.get_children():
                    if (hash(w), hash(c)) not in basilan:
                        basilan.add((hash(w), hash(c)))
                        w.set_visible_child(c)
                        return True
            if not w.get_mapped() or isinstance(w.get_parent(), Gtk.StackSwitcher):
                continue
            if isinstance(w, Gtk.Switch):
                basilan.add(ad)
                w.set_active(not w.get_active())
                return True
            if isinstance(w, Gtk.ComboBoxText):
                basilan.add(ad)
                n = len(w.get_model())
                w.set_active((w.get_active() + 1) % n if n else -1)
                return True
            if isinstance(w, Gtk.Scale):
                basilan.add(ad)
                w.set_value(w.get_value() + w.get_adjustment().get_step_increment())
                return True
            if isinstance(w, Gtk.Button) and not isinstance(w, Gtk.FontButton):
                basilan.add(ad)
                print("  bas:", ad[1] or ad[0], "|", w.get_toplevel().get_title(), flush=True)
                w.clicked()
                return True
        bos[0] += 1
        if bos[0] > 12:
            for p in ust:
                p.close()
            GLib.timeout_add(1500, lambda: os._exit(0))
            return False
        return True

    GLib.timeout_add(350, dolas)
    GLib.timeout_add_seconds(50 if yol.endswith("/ayarlar") else SURE - 45, lambda: os._exit(0))  # Ayarlar sayfaları her değişiklikte yeniden çizilir, düğmeleri hiç bitmez
    sys.argv = [yol, *arg]
    runpy.run_path(yol, run_name="__main__")


def hepsi():
    t = tempfile.mkdtemp()
    apt = "\\n".join(["Okunuyor", "dlstatus:1:20:x", "pmstatus:x:70:y", "bitti"])
    for ad, govde in {
        "pkexec": f'printf "{apt}\\n"; sleep 0.3; exit ${{SAHTE_KOD:-0}}',
        **{x: "exit 0" for x in ("xfce4-session-logout", "xfce4-keyboard-settings", "menulibre", "yalin-kur",
                                "timeshift-launcher", "timeshift-gtk", "wineboot", "nmcli", "yazilim-merkezi", "nm-connection-editor", "system-config-printer",
                                "thunar", "xfdesktop", "xfce4-panel", "timedatectl", "flatpak", "wine", "winetricks", "wineserver", "systemctl", "xdotool", "xflock4", "blueman-manager", "gufw", "timeshift", "baobab", "gnome-disks", "gorunum", "xfce4-settings-manager", "udisksctl", "systemd-run", "firefox", "firefox-esr", "xdg-open", "akici", "pactl", "parec")},
    }.items():
        with open(f"{t}/{ad}", "w", encoding="utf-8") as f:
            f.write(f"#!/bin/sh\necho \"$(basename \"$0\") $*\" >> {t}/cagrilar\n{govde}\n")
        os.chmod(f"{t}/{ad}", 0o755)
    # Sahte Windows diski
    w = f"{t}/win/Users/Ayse"
    os.makedirs(w + "/Documents")
    os.makedirs(f"{t}/win/Program Files/VideoLAN")
    for y in (w + "/NTUSER.DAT", w + "/Documents/a.txt"):
        with open(y, "w", encoding="utf-8") as f:
            f.write("x")
    subprocess.run(["chmod", "-R", "a+rX", f"{t}/win"], check=True)
    with open(f"{t}/lsblk", "w", encoding="utf-8") as f:
        f.write('#!/bin/sh\necho \'{"blockdevices":[{"path":"/dev/x1","fstype":"ntfs","label":"Windows","size":900000000,"mountpoint":"%s/win","type":"part"}]}\'\n' % t)
    os.chmod(f"{t}/lsblk", 0o755)
    resim = "/usr/share/dagitim/calamares/logo.png"
    # Sınama sisteminde güncelleme yok, bir tane varmış gibi yap
    with open(f"{t}/apt-get", "w", encoding="utf-8") as f:
        f.write('#!/bin/sh\ncase "$*" in *with-new-pkgs*upgrade*) echo "Inst deneme [1.0] (2.0 Ubuntu:26.04/resolute-security [all])" ;;'
                ' *) exec /usr/bin/apt-get "$@" ;; esac\n')
    os.chmod(f"{t}/apt-get", 0o755)
    os.makedirs(f"{t}/p/DEBIAN")
    with open(f"{t}/p/DEBIAN/control", "w", encoding="utf-8") as f:
        f.write("Package: deneme-paket\nVersion: 1.0\nArchitecture: all\nMaintainer: Deneme <a@b.c>\nDescription: Deneme\n Uzun aciklama.\n")
    deb = f"{t}/deneme paket.deb"
    subprocess.run(["dpkg-deb", "-b", f"{t}/p", deb], check=True, stdout=subprocess.DEVNULL)
    # Wine taklidi ayrı klasörde: exe-ac hem kuruluyken hem değilken denensin
    os.makedirs(f"{t}/wdiz")
    for x in ("wine", "wineboot"):
        os.rename(f"{t}/{x}", f"{t}/wdiz/{x}")
    exe = f"{t}/Deneme Kurulumu.exe"
    with open(exe, "wb") as f:
        f.write(b"MZ" + b"\0" * 200)
    B, L = "/usr/bin/", "/usr/lib/dagitim/"
    isler = [*((B + "ayarlar", x) for x in ("ag", "ses", "bildirim", "kullanici", "kilit", "uygulama", "hakkinda", "gorunum", "ekran", "guc", "fare", "klavye", "erisim", "pencere", "acilis", "tur", "arac")), (B + "gorunum",), (B + "guc-ekran",), (B + "guncelleme-yoneticisi",), (B + "guncelleme-yoneticisi", "--yenilikler"),
             (B + "deb-kurucu", deb), (B + "dil-saat",), (L + "karsilama",), (B + "exe-ac", exe), (B + "exe-ac",), (B + "exe-ac", exe, "+wine"), (B + "exe-ac", "+wine"), (B + "baslarken",),
             (B + "hakkinda",), (B + "donanim-kontrol",), (B + "yalin-ai",), (B + "yalin-ai", "--sor", "karanlık moda geç"), (B + "windowstan-tasin",), (B + "telefon-bagla",), (B + "yalin-gelistirici",), (B + "yalin-ai", "--sor", "sohbeti kur"), (B + "yazilim-merkezi", "--kurulu"), (B + "yazilim-merkezi",), (B + "yazilim-merkezi", "--uygulama=org.gimp.GIMP"), (B + "yazilim-merkezi", "--ara=timeshift")]
    def bir(dil, kod, i):
        ev = tempfile.mkdtemp()
        w = i[-1] == "+wine"
        ort = {**os.environ, "PATH": (f"{t}/wdiz:" if w else "") + t + ":" + os.environ["PATH"], "HOME": ev, "XDG_CONFIG_HOME": ev + "/.config", "LANG": dil,
               "LC_ALL": dil, "SAHTE_KOD": kod, "SINAMA_RESIM": resim, "DAGITIM_KONUM": "http://127.0.0.1:9/", "YALIN_MODEL_URL": "http://127.0.0.1:9/m", "YALIN_MODEL_BOY": "1000", "GIO_USE_VFS": "local"}
        try:
            s = subprocess.run(["dbus-run-session", "--", sys.executable, os.path.abspath(__file__), "--tek", *(i[:-1] if w else i)],
                               env=ort, capture_output=True, text=True, timeout=SURE)
            c, k = s.stdout + s.stderr, s.returncode
        except subprocess.TimeoutExpired as h:
            c, k = f"{h.stdout} {h.stderr} ZAMAN AŞIMI", 1
        kotu = k != 0 or "Traceback" in c
        if os.environ.get("SINAMA_AYRINTI"):
            print("\n".join([f"-- {dil[:2]} {kod} {i}", *(x for x in c.splitlines() if x.startswith("  bas:"))]), flush=True)
        satir = [" ".join(["BOZUK" if kotu else "tamam", dil[:2], kod, *map(os.path.basename, i), str(c.count("  bas:")), "düğme"])]
        if kotu:
            satir.append(c[-3000:])
        elif dil[:2] == "en":  # İngilizce ekranda Türkçe düğme kalmasın
            satir += sorted({"   çevrilmemiş:" + y for y in c.splitlines() if y.startswith("  bas:") and set(y) & set("ğışİŞĞ")})
        print("\n".join(satir), flush=True)
        return kotu

    isler = [i for i in isler if os.path.exists(i[0])]
    with ThreadPoolExecutor(6) as h:
        bozuk = sum(h.map(lambda x: bir(*x), [(d, k, i) for d in ("tr_TR.UTF-8", "en_US.UTF-8") for k in ("0", "1", "126") for i in isler if k == "0" or i[0] != B + "ayarlar" or i[1] in ("ag", "ses", "kullanici")]))
    with open(f"{t}/cagrilar", encoding="utf-8") as f:
        print("Çağrılanlar:", *sorted({x[:110] for x in f.read().splitlines()}), sep="\n  ")
        f.seek(0)
        hepsi_ = f.read()
    for gerekli in ("yardimci deb ", "yardimci yukle", "yardimci denetle", "yardimci dil ", "yardimci saat-dilimi", "yardimci canli-dil",
                    *(("yardimci wine", "wine /", "wine uninstaller", "wine winecfg", "yazilim-merkezi --uygulama", "yardimci kur ", "yardimci kaldir ", "yardimci donanim", "yardimci flathub-oto", "timeshift-launcher", "yardimci telefon", "yardimci kur yalin-ses")
                      if os.path.exists("/usr/bin/exe-ac") else ())):
        if gerekli not in hepsi_:
            print("HİÇ ÇALIŞMADI:", gerekli)
            bozuk += 1
    sys.exit(1 if bozuk else 0)


if __name__ == "__main__":
    tek(*sys.argv[2:]) if sys.argv[1:2] == ["--tek"] else hepsi()
