"""Ekranları okumak ve ayarlamak (xrandr). Kullanıcının seçimi hem burada hem Xfce'nin displays kaydında tutulur:
ekran takılıp çıkarılınca xfsettingsd, oturum açılınca geri_yukle() aynı düzeni kurar."""
import hashlib
import json
import os
import re
import subprocess

AYAR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "dagitim-ekran.json")
DAHILI = re.compile(r"^(eDP|LVDS|DSI)")
DON = {"normal": 0, "left": 90, "inverted": 180, "right": 270}


def komut(*k):
    try:
        return subprocess.run(k, capture_output=True, text=True, timeout=15, env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.TimeoutExpired) as h:
        return subprocess.CompletedProcess(k, 127, "", str(h))


def coz(s):
    """xrandr --prop çıktısından bağlı ekranlar."""
    l, e, edid = [], None, None
    for x in s.splitlines():
        m = re.match(r"^(\S+) (connected|disconnected|unknown connection)( primary)?(?: (\d+)x(\d+)\+(\d+)\+(\d+))?(?: \(0x\w+\))?\s*(normal|left|inverted|right)?", x)
        if m:
            edid = None
            e = {"ad": m[1], "ana": bool(m[3]), "acik": bool(m[4]), "w": int(m[4] or 0), "h": int(m[5] or 0), "x": int(m[6] or 0), "y": int(m[7] or 0), "don": m[8] or "normal",
                 "dahili": bool(DAHILI.match(m[1])), "modlar": {}, "mod": "", "hz": 0.0, "oneri": "", "edid": ""}
            if m[2] == "connected":
                l.append(e)
            continue
        if e is None:
            continue
        if re.match(r"^\s+EDID:", x):
            edid = e
            continue
        if edid is not None and re.match(r"^\s+[0-9a-f]{32}$", x):
            e["edid"] += x.strip()
            continue
        edid = None
        m = re.match(r"^\s+(\d+x\d+i?)\s+(\d.*)$", x)
        if m:
            for hz, isaret in re.findall(r"(\d+\.\d+)([*+ ]*)", m[2]):
                if "i" not in m[1]:
                    e["modlar"].setdefault(m[1], []).append(float(hz))
                if "*" in isaret:
                    e["mod"], e["hz"] = m[1], float(hz)
                if "+" in isaret and not e["oneri"]:
                    e["oneri"] = m[1]
    for e in l:
        e["modlar"] = {a: sorted(set(b), reverse=True) for a, b in e["modlar"].items()}
    return l


def oku():
    return coz(komut("xrandr", "--prop").stdout)


def parmak(e):
    try:
        return hashlib.sha1(bytes.fromhex(e["edid"])[:128]).hexdigest() if len(e["edid"]) >= 256 else ""
    except ValueError:
        return ""


def uygula(l):
    """Verilen düzeni kurar. l: oku() biçiminde, ad/acik/ana/mod/hz/don/x/y değiştirilmiş."""
    k = ["xrandr"]
    for e in l:
        k += ["--output", e["ad"]]
        if not e["acik"] or not e["mod"]:
            k.append("--off")
            continue
        k += ["--mode", e["mod"], "--rate", f"{e['hz']:.2f}", "--rotate", e["don"], "--pos", f"{e['x']}x{e['y']}"]
        if e["ana"]:
            k.append("--primary")
    return komut(*k).returncode == 0


def kimlik(l):
    return "|".join(sorted(f"{e['ad']}:{parmak(e)[:12]}" for e in l))


def kayit():
    try:
        with open(AYAR, encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def sakla(l):
    """Bu ekran takımı için düzeni hatırla."""
    v = kayit()
    v[kimlik(l)] = [{k: e[k] for k in ("ad", "acik", "ana", "mod", "hz", "don", "x", "y")} for e in l]
    os.makedirs(os.path.dirname(AYAR), exist_ok=True)
    with open(AYAR + ".yeni", "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False)
    os.replace(AYAR + ".yeni", AYAR)
    yaz = lambda o, t, d: komut("xfconf-query", "-c", "displays", "-p", o, "-n", "-t", t, "-s", str(d).lower() if t == "bool" else str(d))  # noqa: E731
    komut("xfconf-query", "-c", "displays", "-p", "/Default", "-r", "-R")
    for e in l:
        y = f"/Default/{e['ad']}"
        yaz(y, "string", e["ad"])
        yaz(y + "/Active", "bool", e["acik"])
        if parmak(e):
            yaz(y + "/EDID", "string", parmak(e))
        if e["acik"]:
            for o, t, d in (("Resolution", "string", e["mod"]), ("RefreshRate", "double", f"{e['hz']:.6f}"), ("Rotation", "int", DON[e["don"]]), ("Reflection", "string", "0"),
                            ("Primary", "bool", e["ana"]), ("Scale", "double", "1.0"), ("Position/X", "int", e["x"]), ("Position/Y", "int", e["y"])):
                yaz(f"{y}/{o}", t, d)


def secili_hz(l, ad):
    """Kullanıcının bu ekran için seçtiği yenileme hızı (pil tasarrufu bittiğinde buna dönülür)."""
    for k in kayit().get(kimlik(l), []):
        if k.get("ad") == ad and k.get("hz"):
            return float(k["hz"])
    return 0.0


def geri_yukle():
    """Oturum açılışı: kayıtlı düzen kurulmamışsa kur."""
    l = oku()
    k = {x["ad"]: x for x in kayit().get(kimlik(l), [])}
    if not k or set(k) != {e["ad"] for e in l}:
        return False
    if all(e["acik"] == k[e["ad"]]["acik"] and (not e["acik"] or all(e[a] == k[e["ad"]][a] for a in ("ana", "mod", "don", "x", "y")) and abs(e["hz"] - k[e["ad"]]["hz"]) < .5) for e in l):
        return False
    for e in l:
        if k[e["ad"]]["acik"] and k[e["ad"]]["mod"] not in e["modlar"]:
            return False
        e.update(k[e["ad"]])
    return any(e["acik"] for e in l) and uygula(l)


def hz_sec(ad, hz):
    """Yalnız yenileme hızını değiştirir, seçimi kaydetmez."""
    for e in oku():
        if e["ad"] == ad and e["acik"]:
            return komut("xrandr", "--output", ad, "--mode", e["mod"], "--rate", f"{hz:.2f}").returncode == 0
    return False


def tasarruf_hz(e):
    """Pil için uygun hız: 48-61 arası en yakını 60 olan. Yoksa 0."""
    l = [h for h in e["modlar"].get(e["mod"], []) if 47.5 <= h <= 61]
    return min(l, key=lambda h: abs(h - 60)) if l else 0.0


def diz(l, ad, yon):
    """ad ekranını ana ekranın yon tarafına koyar. yon: sag, sol, ust, alt, ayni."""
    ana = next((e for e in l if e["ana"] and e["acik"]), None) or next(e for e in l if e["acik"] and e["ad"] != ad)
    b = next(e for e in l if e["ad"] == ad)

    def boy(e):
        g, h = (int(v) for v in e["mod"].split("x"))
        return (h, g) if e["don"] in ("left", "right") else (g, h)
    (ag, ah), (bg, bh) = boy(ana), boy(b)
    b["x"], b["y"] = {"sag": (ana["x"] + ag, ana["y"]), "sol": (ana["x"] - bg, ana["y"]), "ust": (ana["x"], ana["y"] - bh), "alt": (ana["x"], ana["y"] + ah), "ayni": (ana["x"], ana["y"])}[yon]
    acik = [e for e in l if e["acik"]]
    mx, my = min(e["x"] for e in acik), min(e["y"] for e in acik)
    for e in acik:
        e["x"], e["y"] = e["x"] - mx, e["y"] - my


def yon(l, ad):
    ana = next((e for e in l if e["ana"] and e["acik"]), None)
    b = next(e for e in l if e["ad"] == ad)
    if not ana or not b["acik"]:
        return "kapali"
    if (b["x"], b["y"]) == (ana["x"], ana["y"]):
        return "ayni"
    return "sag" if b["x"] >= ana["x"] + ana["w"] else "sol" if b["x"] < ana["x"] else "alt" if b["y"] > ana["y"] else "ust"
