"""Yalın AI'nın hafızası: öğretilen cümleler, unutulmaması istenenler, alışkanlıklar.
Hepsi kullanıcının kendi klasöründe tek dosyada durur, hiçbir yere gönderilmez."""
import difflib
import json
import os
import re
import time

DOSYA = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "yalin-ai", "hafiza.json")
BOS = {"kalip": {}, "bilgi": [], "sayac": {}, "ad": "", "ev": "", "is": "", "harita": False}
GIZLI = r"parola|sifre|\bpin\b|kart no|kart numara|iban|tc kimlik|kimlik no|cvv"


def oku():
    try:
        with open(DOSYA, encoding="utf-8") as f:
            v = json.load(f)
        return {k: v[k] if isinstance(v.get(k), type(b)) else type(b)(b) for k, b in BOS.items()}
    except (OSError, ValueError, AttributeError):
        return {k: type(b)(b) for k, b in BOS.items()}


def yaz(v):
    os.makedirs(os.path.dirname(DOSYA), mode=0o700, exist_ok=True)
    with open(os.open(DOSYA + ".yeni", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=1)
    os.replace(DOSYA + ".yeni", DOSYA)


def sabitle(**k):
    v = oku()
    v.update(k)
    yaz(v)


def ogret(kalip, isler, yazi=""):
    v = oku()
    v["kalip"][kalip] = {"is": isler, "yazi": yazi or kalip}
    while len(v["kalip"]) > 300:
        v["kalip"].pop(next(iter(v["kalip"])))
    yaz(v)


def kalip_bul(s):
    """Öğretilen cümle: birebir ya da sesten gelen küçük farkla."""
    k = oku()["kalip"]
    if s in k:
        return k[s]["is"]
    if len(s) > 6:
        y = difflib.get_close_matches(s, [x for x in k if abs(len(x) - len(s)) < 4], 1, .9)
        if y:
            return k[y[0]]["is"]
    return None


def say(cumle):
    """Alışkanlık: işe yarayan cümle bir kez daha kullanıldı."""
    if len(cumle) > 60:
        return
    v = oku()
    a = v["sayac"].get(cumle, [0, 0])
    v["sayac"][cumle] = [a[0] + 1, int(time.time())]
    if len(v["sayac"]) > 200:
        for x in sorted(v["sayac"], key=lambda x: tuple(v["sayac"][x]))[:50]:
            del v["sayac"][x]
    yaz(v)


def sik(n=3):
    """En çok kullanılan cümleler. Üç aydır kullanılmayan önerilmez."""
    s = oku()["sayac"]
    return [c for c, (k, z) in sorted(s.items(), key=lambda x: -x[1][0]) if k >= 3 and time.time() - z < 90 * 86400][:n]


def kokler(s, atla=()):
    return [w[:5] if len(w) > 5 else w for w in s.split() if len(w) > 2 and w not in atla]


SORU = {"nerede", "nerde", "neredeydi", "neydi", "nedir", "ne", "zaman", "kim", "kimdi", "kac", "kacti", "kacta", "kactaydi", "hangi", "hangisi", "hangisiydi", "nereye", "koydum", "birakmistim", "biraktim",
        "park", "etmistim", "ettim", "hatirliyor", "musun", "soyle", "neresi", "benim", "bizim", "bir", "var", "miydi", "mi", "gun", "saat", "saatte"}


def bilgi_bul(s):
    """"araba nerede" → "araba 3. katta". Sorunun bütün anlamlı sözcükleri notta geçmeli."""
    k = kokler(s, SORU)
    if not k or not set(s.split()) & (SORU - {"bir", "var", "benim", "bizim", "park"}):
        return None
    for m, z in reversed(oku()["bilgi"]):
        from ai import sade
        n = kokler(sade(m))
        if all(any(a.startswith(x[:4]) or x.startswith(a[:4]) for a in n) for x in k):
            return m, z
    return None


def bilgi_ekle(m):
    v = oku()
    v["bilgi"] = [x for x in v["bilgi"] if x[0] != m][-199:] + [[m, int(time.time())]]
    yaz(v)


def unut(sadece, sade):
    """Adı geçen her şeyi siler, silineni döner. sadece boşsa hepsini."""
    v = oku()
    if not sadece:
        yaz({k: type(b)(b) for k, b in BOS.items()})
        return ["hepsi"]
    k, silinen = kokler(sadece), []
    if not k:
        return []

    def uyar(m):
        n = kokler(sade(m))
        return all(any(a.startswith(x[:4]) for a in n) for x in k)
    for x in [x for x in v["kalip"] if uyar(x)]:
        silinen.append(v["kalip"].pop(x)["yazi"])
    for x in [x for x in v["bilgi"] if uyar(x[0])]:
        silinen.append(x[0])
        v["bilgi"].remove(x)
    if silinen:
        yaz(v)
    return silinen


def gizli(s):
    return bool(re.search(GIZLI, s))
