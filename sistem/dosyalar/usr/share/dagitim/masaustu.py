"""Masaüstü simgeleri: Bilgisayarım, Dosyalarım, İnternet hep durur; yeni kurulan uygulama eklenir, kaldırılınca silinir."""
import hashlib
import json
import os
import re
import subprocess

from ceviri import _

AYAR = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
KAYIT = os.path.join(AYAR, "dagitim-masaustu.json")
VERI = "/usr/share/dagitim"
SABIT = (("Bilgisayarım.desktop", f"{VERI}/masaustu-bilgisayarim.desktop"), ("Dosyalarım.desktop", f"{VERI}/masaustu-dosyalarim.desktop"),
         ("İnternet.desktop", "/usr/share/applications/yalin-tarayici.desktop"))


def klasor():
    y = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True).stdout.strip()
    return y if y and y.rstrip("/") != os.path.expanduser("~") else os.path.join(os.path.expanduser("~"), "Masaüstü")


def oku():
    try:
        with open(KAYIT, encoding="utf-8") as f:
            v = json.load(f)
        return {"bilinen": list(v["bilinen"]), "ekledik": dict(v["ekledik"]), "yeni": bool(v["yeni"])}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def yaz(v):
    os.makedirs(AYAR, exist_ok=True)
    with open(KAYIT + ".yeni", "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False)
    os.replace(KAYIT + ".yeni", KAYIT)


def koy(kaynak, ad, yazi=""):
    """Kısayolu koyar ve Xfce'ye güvenilir diye işaretler (yoksa her açılışta sorar)."""
    h = os.path.join(klasor(), ad)
    if os.path.lexists(h) or not os.path.exists(kaynak):
        return False
    os.makedirs(os.path.dirname(h), exist_ok=True)
    with open(kaynak, "rb") as f:
        m = f.read()
    if yazi:  # "Firefox ESR" yerine "İnternet"
        m = re.sub(rb"(?m)^Name(\[tr\])?=.*$", lambda x: b"Name" + (x[1] or b"") + b"=" + yazi.encode(), m, count=0)
    with open(h, "wb") as f:
        f.write(m)
    os.chmod(h, 0o755)
    subprocess.run(["gio", "set", "-t", "string", h, "metadata::xfce-exe-checksum", hashlib.sha256(m).hexdigest()], capture_output=True)
    return True


def ilk():
    """İlk giriş ya da 1.7'ye geçiş: sabit simgeler bir kez konur, silen kullanıcıya yeniden dayatılmaz."""
    v = oku() or {"bilinen": [], "ekledik": {}, "yeni": True}
    for ad, k in SABIT:
        koy(k, ad, _("İnternet") if ad == "İnternet.desktop" else "")
    yaz(v)


def esitle(uygulamalar):
    """uygulamalar: {kimlik: dosya yolu}. Yeni kurulanı ekler, gideni siler."""
    v = oku()
    if v is None:
        return
    if not v["bilinen"]:
        v["bilinen"] = sorted(uygulamalar)
        yaz(v)
        return
    bilinen, degisti = set(v["bilinen"]), False
    for k, y in uygulamalar.items():
        if k not in bilinen:
            degisti = True
            if v["yeni"] and koy(y, k):
                v["ekledik"][k] = k
    for k in [k for k in v["ekledik"] if k not in uygulamalar]:
        try:
            os.remove(os.path.join(klasor(), v["ekledik"].pop(k)))
        except OSError:
            pass
        degisti = True
    if degisti or bilinen - set(uygulamalar):
        v["bilinen"] = sorted(uygulamalar)
        yaz(v)
