"""Snap desteği: snapd ile yerel soketi üzerinden konuşur. Yazılım Merkezi ve Yalın Geliştirici kullanır.
Yalın'da Snap hazır gelmez; kullanıcı açınca kurulur (guncelle-yardimci snap)."""
import http.client
import json
import os
import socket
import subprocess
import time
import urllib.parse

SOKET = os.environ.get("YALIN_SNAP_SOKET", "/run/snapd.socket")
YARDIMCI = "/usr/lib/dagitim/guncelle-yardimci"


class SnapHata(Exception):
    def __init__(self, mesaj, tur=""):
        super().__init__(mesaj)
        self.tur = tur


class _Bag(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(self.timeout)
        self.sock.connect(SOKET)


def acik():
    return os.path.exists(SOKET)


def istek(yol, veri=None, sure=30):
    """snapd'ye sorar. Değişiklik isteklerinde parola penceresini snapd kendisi açtırır. Yanıtın tamamı döner."""
    b = _Bag("localhost", timeout=sure)
    try:
        b.request("POST" if veri is not None else "GET", yol, json.dumps(veri) if veri is not None else None,
                  {"Content-Type": "application/json", "X-Allow-Interaction": "true"})
        y = json.loads(b.getresponse().read())
    except (OSError, ValueError, http.client.HTTPException) as h:
        raise SnapHata(str(h) or type(h).__name__) from h
    finally:
        b.close()
    if y.get("type") == "error":
        raise SnapHata(y["result"].get("message", ""), y["result"].get("kind", ""))
    return y


def _liste(yol):
    try:
        return istek(yol).get("result") or []
    except SnapHata as h:
        if h.tur in ("snap-not-found", "no-snaps"):
            return []
        raise


def ara(metin):
    return [s for s in _liste("/v2/find?" + urllib.parse.urlencode({"q": metin})) if s.get("type", "app") == "app"]


def bul(ad):
    """Mağazadaki tek paket ya da None"""
    return next(iter(_liste("/v2/find?" + urllib.parse.urlencode({"name": ad}))), None)


def kurulular():
    """{ad: bilgi}, altyapı paketleri (core, ortak kitaplıklar) dışında"""
    if not acik():
        return {}
    try:
        return {s["name"]: s for s in _liste("/v2/snaps") if s.get("type") == "app" and s.get("apps")}
    except SnapHata:
        return {}


def isle(ne, ad, ilerle=lambda oran: None, iptal=None):
    """ne: install | remove | refresh. Bitince döner, olmazsa SnapHata (tur "iptal": vazgeçildi)."""
    v = {"action": ne}
    if ne == "install" and (bul(ad) or {}).get("confinement") == "classic":
        v["classic"] = True
    try:
        no = istek("/v2/snaps/" + urllib.parse.quote(ad), v, 600)["change"]
    except SnapHata as h:
        if h.tur in ("login-required", "auth-cancelled"):
            raise SnapHata(str(h), "iptal") from h
        if h.tur in ("snap-already-installed", "snap-no-update-available"):
            return
        raise
    durduruldu = False
    while True:
        d = istek("/v2/changes/" + no)["result"]
        top = bit = 0.0
        for t in d.get("tasks") or []:
            p = t.get("progress") or {}
            a = 12 if t.get("kind") == "download-snap" else 1  # İşin çoğu indirme
            top += a
            bit += a * (1 if t.get("status") == "Done" else min(1, p.get("done", 0) / max(1, p.get("total", 1))) if t.get("status") == "Doing" and p.get("total", 1) > 1 else 0)
        ilerle(bit / top if top else 0)
        if d.get("ready"):
            if durduruldu:
                raise SnapHata("", "iptal")
            if d.get("status") != "Done":
                raise SnapHata(d.get("err") or d.get("status", ""))
            return
        if iptal and iptal() and not durduruldu:
            durduruldu = True
            try:
                istek("/v2/changes/" + no, {"action": "abort"})
            except SnapHata:
                pass
        time.sleep(.5)


def calistir(ad):
    """Masaüstü kaydı olan uygulamasını açar."""
    b = kurulular().get(ad) or {}
    u = next((a for a in b.get("apps", []) if a.get("desktop-file")), None) or next(iter(b.get("apps", [])), None)
    if not u:
        return False
    subprocess.Popen(["snap", "run", ad if u["name"] == ad else f"{ad}.{u['name']}"], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return True


def ac_komutu():
    """Snap desteğini kuran komut (parola sorar)."""
    return ["pkexec", YARDIMCI, "snap", "ac"]
