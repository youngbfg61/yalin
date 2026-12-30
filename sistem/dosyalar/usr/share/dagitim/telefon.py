"""Telefonunu Bağla'nın sunucusu. Sadece pencere açıkken ve yerel ağda çalışır.
Koruma: tahmin edilemez adres (karekodda), her telefon için bilgisayarda onay, onaylı telefona özel çerez."""
import http.cookies
import http.server
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import threading
import time
import urllib.parse

KAPI = 8765
SAYFA = "/usr/share/dagitim/telefon.html"
TUS = {"geri": ["key", "Left"], "ileri": ["key", "Right"], "oynat": ["key", "XF86AudioPlay"], "sol": ["click", "1"], "sag": ["click", "3"], "cift": ["click", "--repeat", "2", "--delay", "80", "1"],
       "sil": ["key", "BackSpace"], "giris": ["key", "Return"], "kapat": ["key", "Escape"]}
SES = {"kis": ["set-sink-volume", "@DEFAULT_SINK@", "-6%"], "ac": ["set-sink-volume", "@DEFAULT_SINK@", "+6%"], "sus": ["set-sink-mute", "@DEFAULT_SINK@", "toggle"]}


def adres():
    """Bu bilgisayarın yerel ağdaki adresi ya da "". Dışarıya paket yollamaz."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))
        a = s.getsockname()[0]
    except OSError:
        return ""
    finally:
        s.close()
    return a if ozel(a) else ""


def ozel(a):
    import ipaddress
    try:
        i = ipaddress.ip_address(a)
        return i.is_private or i.is_link_local or i in ipaddress.ip_network("100.64.0.0/10")
    except ValueError:
        return False


def temiz_ad(ad):
    ad = re.sub(r"[\x00-\x1f/\\:*?\"<>|]", "_", os.path.basename(ad.replace("\\", "/"))).strip(". ")
    return ad[-150:] or "dosya"


class Sunucu:
    """olay(tur, veri) çağrılır: ("sor", no, ad) onay iste, ("geldi", yol), ("basladi", ad), ("pano", metin)"""

    def __init__(self, klasor, olay, kapi=KAPI):
        self.kod = secrets.token_urlsafe(9)
        self.klasor, self.olay = klasor, olay
        self.cihazlar = {}  # çerez → {"onay": None|True|False, "ad": …}
        self.dosyalar, self.kumanda, self.kilit = {}, True, threading.Lock()
        self.no = 0
        dis = self

        class Istek(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            server_version, sys_version, timeout = "Yalin", "", 30

            def log_message(self, *_a):
                pass

            def yanit(self, kod, govde=b"", tur="text/plain; charset=utf-8", **ek):
                self.send_response(kod)
                self.send_header("Content-Type", tur)
                self.send_header("Content-Length", str(len(govde)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'")
                for a, d in ek.items():
                    self.send_header(a.replace("_", "-"), d)
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(govde)

            def cihaz(self):
                try:
                    c = http.cookies.SimpleCookie(self.headers.get("Cookie", "")).get("yalin")
                except http.cookies.CookieError:
                    return None
                return dis.cihazlar.get(c.value) if c else None

            def yol(self):
                """Koddan sonraki kısım ya da None."""
                if not ozel(self.client_address[0]) and self.client_address[0] != "127.0.0.1":
                    return None
                p = urllib.parse.urlsplit(self.path)
                b = p.path.split("/", 2)
                if len(b) < 2 or not secrets.compare_digest(b[1].encode(), dis.kod.encode()):
                    return None
                self.sorgu = urllib.parse.parse_qs(p.query)
                return "/" + (b[2] if len(b) > 2 else "")

            def do_GET(self):
                y = self.yol()
                if y is None:
                    return self.yanit(404)
                c = self.cihaz()
                if y == "/":
                    ek = {}
                    if c is None:
                        if len(dis.cihazlar) > 20:
                            return self.yanit(429)
                        k = secrets.token_urlsafe(24)
                        ua = self.headers.get("User-Agent", "")
                        ad = "iPhone" if "iPhone" in ua else "iPad" if "iPad" in ua else (re.search(r"Android[^;]*; ([^;)]+)", ua) or [0, "Telefon"])[1]
                        ad = re.sub(r"[^\w .\-]", "", ad)[:30] or "Telefon"
                        dis.cihazlar[k] = {"onay": None, "ad": ad}
                        ek["Set_Cookie"] = f"yalin={k}; Path=/{dis.kod}; HttpOnly; SameSite=Strict"
                        dis.olay("sor", k, ad)
                    with open(SAYFA if os.path.exists(SAYFA) else os.path.join(os.path.dirname(__file__), "telefon.html"), "rb") as f:
                        return self.yanit(200, f.read(), "text/html; charset=utf-8", **ek)
                if c is None:
                    return self.yanit(403)
                if y == "/durum":
                    o = c["onay"] is True
                    return self.yanit(200, json.dumps({"onay": o, "kumanda": dis.kumanda, "dosyalar": [
                        {"no": n, "ad": os.path.basename(d), "boyut": os.path.getsize(d)} for n, d in dis.dosyalar.items() if os.path.exists(d)] if o else []}).encode(), "application/json")
                if c["onay"] is not True:
                    return self.yanit(403)
                m = re.fullmatch(r"/indir/(\d+)", y)
                if m and int(m[1]) in dis.dosyalar:
                    return self.gonder(dis.dosyalar[int(m[1])])
                return self.yanit(404)

            def gonder(self, d):
                try:
                    f = open(d, "rb")
                except OSError:
                    return self.yanit(404)
                with f:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/octet-stream")
                    self.send_header("Content-Length", str(os.fstat(f.fileno()).st_size))
                    self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + urllib.parse.quote(os.path.basename(d)))
                    self.end_headers()
                    shutil.copyfileobj(f, self.wfile, 1 << 20)

            def do_POST(self):
                y, c = self.yol(), self.cihaz()
                if y is None or c is None or c["onay"] is not True or self.headers.get("X-Yalin") != "1":
                    self.close_connection = True
                    return self.yanit(403 if y else 404)
                try:
                    n = int(self.headers.get("Content-Length", ""))
                except ValueError:
                    return self.yanit(411)
                if y == "/yukle":
                    return self.al(n, temiz_ad(self.sorgu.get("ad", ["dosya"])[0]))
                if n > 200_000:
                    self.close_connection = True
                    return self.yanit(413)
                g = self.rfile.read(n).decode(errors="replace")
                if y == "/pano":
                    dis.olay("pano", g, None)
                    return self.yanit(200)
                if y == "/kumanda" and dis.kumanda:
                    try:
                        dis.kumanda_yap(json.loads(g))
                    except (ValueError, TypeError, KeyError, AttributeError):
                        return self.yanit(400)
                    return self.yanit(200)
                return self.yanit(404)

            def al(self, n, ad):
                os.makedirs(dis.klasor, exist_ok=True)
                if n > shutil.disk_usage(dis.klasor).free - 500_000_000:
                    self.close_connection = True
                    return self.yanit(507)
                dis.olay("basladi", ad, n)
                g = os.path.join(dis.klasor, f".{secrets.token_hex(4)}.geliyor")
                kalan = n
                try:
                    with open(g, "xb") as f:
                        while kalan:
                            p = self.rfile.read(min(kalan, 1 << 20))
                            if not p:
                                raise OSError("yarım")
                            f.write(p)
                            kalan -= len(p)
                    with dis.kilit:
                        a, u = os.path.splitext(ad)
                        h, i = os.path.join(dis.klasor, ad), 2
                        while os.path.exists(h):
                            h, i = os.path.join(dis.klasor, f"{a} ({i}){u}"), i + 1
                        os.rename(g, h)
                except OSError:
                    if os.path.exists(g):
                        os.remove(g)
                    self.close_connection = True
                    return self.yanit(500)
                dis.olay("geldi", h, n)
                return self.yanit(200)

        self.s = http.server.ThreadingHTTPServer(("0.0.0.0", kapi), Istek)
        self.s.daemon_threads = True
        self.x = None
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def onayla(self, k, evet):
        if k in self.cihazlar:
            self.cihazlar[k]["onay"] = evet

    def ekle(self, yol):
        self.no += 1
        self.dosyalar[self.no] = yol
        return self.no

    def kumanda_yap(self, d):
        t = d["t"]
        if t == "git":
            x, y, k = (max(-2000, min(2000, int(d.get(a, 0)))) for a in ("x", "y", "k"))
            if x or y:
                self.xdo(f"mousemove_relative -- {x} {y}")
            if k:
                self.xdo(f"click --repeat {min(abs(k), 15)} --delay 1 {4 if k > 0 else 5}")
        elif t in TUS:
            self.xdo(" ".join(TUS[t]))
        elif t in SES:
            subprocess.Popen(["pactl", *SES[t]])
        elif t == "yaz":
            # Metin ayrı değişken olarak gider, komut diye yorumlanmaz
            subprocess.run(["xdotool", "type", "--delay", "4", "--", str(d["m"])[:2000].replace("\n", "\r")], timeout=60)
        else:
            raise KeyError(t)

    def xdo(self, satir):
        with self.kilit:
            if self.x is None or self.x.poll() is not None:
                self.x = subprocess.Popen(["xdotool", "-"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
            self.x.stdin.write(satir + "\n")
            self.x.stdin.flush()

    def kapat(self):
        self.s.shutdown()
        self.s.server_close()
        if self.x:
            self.x.terminate()
        time.sleep(0)
