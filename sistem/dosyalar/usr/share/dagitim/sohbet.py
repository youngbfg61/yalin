"""Yalın AI'nın sohbeti: dil modelini indirir, gerektiğinde bilgisayarın içinde çalıştırır. Yazılanlar dışarı çıkmaz."""
import datetime
import hashlib
import http.client
import json
import os
import shutil
import socket
import urllib.error
import urllib.request

MOTOR = "/usr/lib/yalin-sohbet/llama-server"
MODEL_AD = "Gemma 4 E2B"
URL = os.environ.get("YALIN_MODEL_URL") or "https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF/resolve/0314792d7f1f7e229411f620751375812bb9faf2/gemma-4-E2B-it-Q4_K_M.gguf"
BOY = int(os.environ.get("YALIN_MODEL_BOY") or 3106738272)
OZET = os.environ.get("YALIN_MODEL_OZET") or "740185b21d22ceb83a11c3aa62ad5842ef32c70f6096d756bbee85a1e4ec34b8"
MODEL = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "yalin-ai", "model.gguf")
KAPI = 8767


def motor_var():
    return os.path.exists(MOTOR)


def kurulu():
    return motor_var() and os.path.exists(MODEL)


def bellek():
    with open("/proc/meminfo", encoding="ascii") as f:
        return int(f.readline().split()[1]) * 1024


def sistem():
    """Modele verilen kurallar."""
    import ogren
    ad = ogren.oku()["ad"]
    t = datetime.datetime.now()
    gun = ("pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi", "pazar")[t.weekday()]
    return (f"Sen Yalın AI'sın: Yalın Linux'un Türkçe yardımcısısın. Bugün {t:%d.%m.%Y}, {gun}." + (f" Kullanıcının adı {ad}." if ad else "") +
            " Kısa, doğru ve sade Türkçeyle yanıt ver. İnternete bağlı değilsin: haber, fiyat, hava, maç sonucu gibi güncel şeyleri bilmediğini söyle ve tarayıcıdan bakmasını öner."
            " Emin olmadığın şeyi uydurma, bilmediğini söyle. Sağlık, hukuk ve para konularında genel bilgi ver, kararı uzmana bırak."
            " Biri kendine zarar vermekten söz ederse ciddiye al, sıcak davran, güvendiği birini ya da 112'yi aramasını söyle. Tehlikeli ya da yasa dışı işlere yardım etme."
            " Bilgisayarda bir işi kendin yapamazsın; uygulama açma, ses, ekran gibi komutları kullanıcı Yalın AI penceresine yazınca bilgisayar yapar.")


def indir(ilerle, dur):
    """Modeli indirir, yarım kalırsa kaldığı yerden sürer. ilerle(inen, toplam). Hata: OSError, ValueError."""
    os.makedirs(os.path.dirname(MODEL), mode=0o700, exist_ok=True)
    g = MODEL + ".iniyor"
    var = os.path.getsize(g) if os.path.exists(g) else 0
    if var > BOY:
        os.remove(g)
        var = 0
    if shutil.disk_usage(os.path.dirname(MODEL)).free < BOY - var + 1_000_000_000:
        raise OSError(28, "Diskte yer yok")
    while var < BOY:
        if dur():
            return False
        try:
            r = urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": f"bytes={var}-", "User-Agent": "Yalin"}), timeout=40)
        except urllib.error.HTTPError as h:
            raise OSError(f"Sunucu {h.code} dedi") from h
        with r, open(g, "ab" if r.status == 206 else "wb") as f:
            if r.status != 206:
                var = 0
            bas = var
            while True:
                try:
                    p = r.read(1 << 20)
                except (OSError, http.client.HTTPException):
                    break
                if not p or dur():
                    break
                f.write(p)
                var += len(p)
                ilerle(var, BOY)
        if var == bas and not dur():
            raise OSError("Bağlantı koptu")
    ozet = hashlib.sha256()
    with open(g, "rb") as f:
        while p := f.read(8 << 20):
            ozet.update(p)
    if ozet.hexdigest() != OZET:
        os.remove(g)
        raise ValueError("İnen dosya bozuk")
    os.replace(g, MODEL)
    return True


def uyandir():
    """Sohbet kapısı açık mı? Paket yeni kurulduysa oturum yeniden açılmadan da açar."""
    import subprocess
    import time
    for i in range(12):
        s = socket.socket()
        s.settimeout(1)
        try:
            s.connect(("127.0.0.1", KAPI))
            return True
        except OSError:
            if not i:
                subprocess.run(["systemctl", "--user", "daemon-reload"], capture_output=True)
                subprocess.run(["systemctl", "--user", "start", "yalin-sohbet.socket"], capture_output=True)
            time.sleep(.3)
        finally:
            s.close()
    return False


def konus(mesajlar, parca, dur=lambda: False):
    """Yanıtı parça parça parca(metin) ile verir. mesajlar: [{"role", "content"}]"""
    uyandir()
    s = http.client.HTTPConnection("127.0.0.1", KAPI, timeout=300)
    try:
        s.request("POST", "/api/sohbet", json.dumps({"mesajlar": mesajlar}).encode(), {"Content-Type": "application/json", "X-Yalin": "1"})
        r = s.getresponse()
        if r.status != 200:
            raise OSError(r.read().decode(errors="replace")[:200])
        for x in r:
            x = x.strip()
            if x:
                v = json.loads(x)
                if "hata" in v:
                    raise OSError(v["hata"])
                parca(v["m"])
            if dur():
                break
    finally:
        s.close()


class Yerel(http.client.HTTPConnection):
    """Motorla Unix soketinden konuşur: ağdan ve web sayfalarından erişilemez."""

    def __init__(self, yol):
        super().__init__("yalin", timeout=600)
        self.yol = yol

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.yol)
