#!/usr/bin/python3
"""Her uygulamayı gerçek pencereyle açar, her sekmedeki her düğmeye basar. Çöken satır varsa hata verir.
Kurulu <KOD>-temel paketi ve bir X ekranı ister. pkexec ve benzerleri zararsız taklitlerle değiştirilir.
Kullanım: arayuz.py                (hepsi)
          arayuz.py --tek YOL ...  (içeriden kullanılır)"""
import os
import subprocess
import sys
import tempfile

SURE = 90


def tek(yol, *arg):
    import runpy
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk
    basilan, tur = set(), [0]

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
                p.response(Gtk.ResponseType.OK if tur[0] % 2 else Gtk.ResponseType.CLOSE)
                return True
        hepsi = []
        for p in ust:
            gez(p, hepsi)
        for w in hepsi:
            ad = (type(w).__name__, w.get_label() if isinstance(w, Gtk.Button) else "", id(w))
            if ad in basilan or not w.is_sensitive():
                continue
            if isinstance(w, Gtk.Stack):
                for c in w.get_children():
                    if (id(w), id(c)) not in basilan:
                        basilan.add((id(w), id(c)))
                        w.set_visible_child(c)
                        return True
            if not w.get_mapped():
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
                print("  bas:", ad[1] or ad[0], flush=True)
                w.clicked()
                return True
        if tur[0] > 25:
            for p in ust:
                p.close()
            GLib.timeout_add(1500, lambda: os._exit(0))
            return False
        return True

    GLib.timeout_add(350, dolas)
    GLib.timeout_add_seconds(SURE - 15, lambda: os._exit(0))
    sys.argv = [yol, *arg]
    runpy.run_path(yol, run_name="__main__")


def hepsi():
    t = tempfile.mkdtemp()
    apt = "\\n".join(["Okunuyor", "dlstatus:1:20:x", "pmstatus:x:70:y", "bitti"])
    for ad, govde in {
        "pkexec": f'printf "{apt}\\n"; sleep 0.3; exit ${{SAHTE_KOD:-0}}',
        **{x: "exit 0" for x in ("xfce4-session-logout", "xfce4-keyboard-settings", "menulibre", "calamares-install-debian",
                                "timeshift-gtk", "gnome-software", "nm-connection-editor", "system-config-printer",
                                "thunar", "xfdesktop", "xfce4-panel", "timedatectl", "flatpak", "wine", "winetricks", "wineserver")},
    }.items():
        with open(f"{t}/{ad}", "w", encoding="utf-8") as f:
            f.write(f"#!/bin/sh\necho \"$(basename $0) $*\" >> {t}/cagrilar\n{govde}\n")
        os.chmod(f"{t}/{ad}", 0o755)
    resim = "/usr/share/dagitim/calamares/logo.png"
    deb = os.environ["SINAMA_DEB"]
    exe = f"{t}/Deneme Kurulumu.exe"
    with open(exe, "wb") as f:
        f.write(b"MZ" + b"\0" * 200)
    B, L = "/usr/bin/", "/usr/lib/dagitim/"
    isler = [(B + "gorunum",), (B + "guc-ekran",), (B + "guncelleme-yoneticisi",), (B + "guncelleme-yoneticisi", "--yenilikler"),
             (B + "deb-kurucu", deb), (B + "dil-saat",), (L + "karsilama",), (B + "exe-ac", exe), (B + "exe-ac",), (B + "baslarken",)]
    bozuk = 0
    for dil in ("tr_TR.UTF-8", "en_US.UTF-8"):
        for kod in ("0", "1", "126"):
            for i in isler:
                if not os.path.exists(i[0]):
                    continue
                ev = tempfile.mkdtemp()
                ort = {**os.environ, "PATH": t + ":" + os.environ["PATH"], "HOME": ev, "XDG_CONFIG_HOME": ev + "/.config", "LANG": dil,
                       "LC_ALL": dil, "SAHTE_KOD": kod, "SINAMA_RESIM": resim, "DAGITIM_KONUM": "http://127.0.0.1:9/", "GIO_USE_VFS": "local"}
                try:
                    s = subprocess.run(["dbus-run-session", "--", sys.executable, os.path.abspath(__file__), "--tek", *i],
                                       env=ort, capture_output=True, text=True, timeout=SURE)
                    c, k = s.stdout + s.stderr, s.returncode
                except subprocess.TimeoutExpired as h:
                    c, k = f"{h.stdout} {h.stderr} ZAMAN AŞIMI", 1
                kotu = k != 0 or "Traceback" in c
                bozuk += kotu
                print("BOZUK" if kotu else "tamam", dil[:2], kod, *map(os.path.basename, i), c.count("  bas:"), "düğme", flush=True)
                if kotu:
                    print(c[-3000:])
                elif dil[:2] == "en":  # İngilizce ekranda Türkçe düğme kalmasın
                    for x in {y for y in c.splitlines() if y.startswith("  bas:") and set(y) & set("ğışİŞĞ")}:
                        print("   çevrilmemiş:", x)
    with open(f"{t}/cagrilar", encoding="utf-8") as f:
        print("Çağrılanlar:", *sorted(set(f.read().splitlines())), sep="\n  ")
    sys.exit(1 if bozuk else 0)


if __name__ == "__main__":
    tek(*sys.argv[2:]) if sys.argv[1:2] == ["--tek"] else hepsi()
