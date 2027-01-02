"""Pil: ölçüm, otomatik tasarruf ve öğrenen asistan. Hiçbir bilgi bilgisayardan çıkmaz.

Nasıl öğrenir: pildeyken dakikada bir toplam tüketim (watt), parlaklık, işlemci, ekran hızı ve ikinci ekran kartının durumu
ölçülür. Bu beş etkenin bu bilgisayarda kaç watt harcadığı küçük bir doğrusal modelle (ön bilgili en küçük kareler) bulunur.
Başta genel dizüstü değerleriyle çalışır, ölçtükçe bu bilgisayarın gerçek değerlerine yaklaşır. Öneriler kazandıracağı
dakikaya göre sıralanır. Fişi genelde ne zaman taktığın ve hangi önerileri geri çevirdiğin de hatırlanır."""
import glob
import json
import os
import re
import subprocess
import time

import ekran
from ceviri import _

SYS = os.environ.get("DAGITIM_SYS", "/sys")
DURUM = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "yalin", "pil.json")
SECENEK = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "dagitim-pil.json")
ESKI = os.path.join(os.path.dirname(SECENEK), "dagitim-guc")
VARSAYILAN = {"oto": True, "hz60": True, "isik": True, "oneri": True, "uzun": False}
ETKEN = (("taban", _("Sistem ve kablosuz")), ("isik", _("Ekran parlaklığı")), ("cpu", _("İşlemci")), ("hz", _("Yüksek ekran hızı")), ("kart", _("İkinci ekran kartı")))
ON = (4.5, 4.0, 24.0, 1.8, 9.0)  # Genel dizüstü değerleri, watt
GUVEN = (12.0, 6.0, 1.2, 4.0, 4.0)  # Bu değerlere ne kadar güvenilir: ölçüm sayısı gibi düşün
KARDES = {"systemd", "xfce4-session", "xfce4-panel", "xfdesktop", "python3", "sh", "bash", "lightdm", "init", "hazir", "xfwm4"}


def oku(yol, yok=""):
    try:
        with open(yol, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return yok


def sayi(yol):
    v = oku(yol)
    return int(v) if re.fullmatch(r"-?\d+", v) else None


def json_oku(yol, yok):
    try:
        with open(yol, encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, type(yok)) else yok
    except (OSError, ValueError):
        return yok


def json_yaz(yol, v):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".yeni", "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False)
    os.replace(yol + ".yeni", yol)


def secenek(ad=None, deger=None):
    v = {**VARSAYILAN, **json_oku(SECENEK, {})}
    if not os.path.exists(SECENEK) and oku(ESKI) == "kapali":
        v["oto"] = False
    if ad is None:
        return v
    if deger is not None:
        v[ad] = deger
        json_yaz(SECENEK, v)
    return v[ad]


# --- Ölçüm
def piller():
    return [p for p in sorted(glob.glob(f"{SYS}/class/power_supply/*")) if oku(f"{p}/type") == "Battery" and oku(f"{p}/scope") != "Device"]


def pil():
    """Toplam pil: {yuzde, durum, pilde, wh, dolu, ilk, watt} ya da None."""
    l = piller()
    if not l:
        return None
    wh = dolu = ilk = watt = 0.0
    durum = ""
    for p in l:
        v = (sayi(f"{p}/voltage_now") or sayi(f"{p}/voltage_min_design") or 11400000) / 1e6
        vt = (sayi(f"{p}/voltage_min_design") or v * 1e6) / 1e6

        def enerji(ek):
            e = sayi(f"{p}/energy_{ek}")
            if e is not None:
                return e / 1e6
            return (sayi(f"{p}/charge_{ek}") or 0) / 1e6 * vt
        wh, dolu, ilk = wh + enerji("now"), dolu + enerji("full"), ilk + enerji("full_design")
        g = sayi(f"{p}/power_now")
        if g is None:
            g = (sayi(f"{p}/current_now") or 0) * v
        watt += abs(g) / 1e6
        d = oku(f"{p}/status")
        durum = d if not durum or d in ("Discharging", "Charging") else durum
    yuzde = sayi(f"{l[0]}/capacity") if len(l) == 1 else None
    fis = [oku(f"{p}/online") for p in glob.glob(f"{SYS}/class/power_supply/*") if oku(f"{p}/type") in ("Mains", "USB")]
    return {"yuzde": yuzde if yuzde is not None else round(100 * wh / dolu) if dolu else 0, "durum": durum, "pilde": durum == "Discharging" and "1" not in fis, "fis": "1" in fis,
            "wh": wh, "dolu": dolu, "ilk": ilk, "watt": watt, "saglik": min(100, round(100 * dolu / ilk)) if dolu and ilk else None,
            "cevrim": sayi(f"{l[0]}/cycle_count") or None}


def isik(sinif="backlight", desen="*"):
    for y in sorted(glob.glob(f"{SYS}/class/{sinif}/{desen}")):
        en, v = sayi(f"{y}/max_brightness"), sayi(f"{y}/brightness")
        if en and v is not None:
            return {"ad": os.path.basename(y), "en": en, "v": v, "oran": v / en, "sinif": sinif}
    return None


def isik_yaz(i, oran):
    v = max(0 if i["sinif"] == "leds" else max(1, i["en"] // 50), round(i["en"] * oran))
    return ekran.komut("busctl", "call", "org.freedesktop.login1", "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session", "SetBrightness", "ssu", i["sinif"], i["ad"], str(v)).returncode == 0


def ikinci_kart():
    """Görüntüyü vermeyen ekran kartı: {ad, uyanik} ya da None."""
    k = [p for p in glob.glob(f"{SYS}/bus/pci/devices/*") if oku(f"{p}/class").startswith("0x03")]
    if len(k) < 2:
        return None
    for p in sorted(k):
        if oku(f"{p}/boot_vga") != "1":
            return {"ad": {"0x10de": "NVIDIA", "0x1002": "AMD", "0x8086": "Intel"}.get(oku(f"{p}/vendor"), _("İkinci ekran kartı")), "uyanik": oku(f"{p}/power/runtime_status") not in ("suspended", "suspending", ""), "yol": p}
    return None


def karti_tutan():
    """İkinci kartı uyanık tutan kendi uygulamaların."""
    s = set()
    for f in glob.glob("/proc/[0-9]*/fd/*"):
        try:
            h = os.readlink(f)
        except OSError:
            continue
        if re.match(r"/dev/nvidia(\d+|-uvm)$", h):
            s.add(surec_adi(f.split("/")[2]))
    return sorted(x for x in s if x and x not in ("Xorg", "picom"))


def surec_adi(pid):
    return oku(f"/proc/{pid}/comm")


class Islemci:
    """İki okuma arasındaki işlemci kullanımı: toplam ve uygulama uygulama (0-1, bütün çekirdekler)."""

    def __init__(self):
        self.son = self.al()

    @staticmethod
    def al():
        ilk = oku("/proc/stat").split("\n")[0].split()[1:9]
        t = [int(x) for x in ilk] or [0] * 8
        s = {}
        for y in glob.glob("/proc/[0-9]*/stat"):
            m = re.match(r"^(\d+) \((.*)\) \S (\d+) (?:\S+ ){9}(\d+) (\d+)", oku(y), re.S)
            if m:
                s[int(m[1])] = (m[2], int(m[3]), int(m[4]) + int(m[5]))
        return sum(t), t[3] + t[4], s

    def fark(self):
        eski, self.son = self.son, self.al()
        t = max(1, self.son[0] - eski[0])
        bos = self.son[1] - eski[1]
        s, uyg = self.son[2], {}
        for pid, (ad, ana, c) in s.items():
            d = c - (eski[2][pid][2] if pid in eski[2] and eski[2][pid][0] == ad else 0 if pid not in eski[2] else c)
            if d <= 0:
                continue
            kok, no = ad, ana
            for _i in range(12):  # Alt süreçler asıl uygulamaya yazılsın
                if no not in s or s[no][0] in KARDES or no <= 2:
                    break
                kok, no = s[no][0], s[no][1]
            uyg[kok] = uyg.get(kok, 0) + d / t
        return min(1.0, max(0.0, 1 - bos / t)), uyg


def dahili_ekran():
    return next((e for e in ekran.oku() if e["dahili"] and e["acik"]), None)


# --- Öğrenen model
class Model:
    def __init__(self, v=None):
        n = len(ON)
        self.A, self.b, self.n = [[0.0] * n for _i in range(n)], [0.0] * n, 0
        try:
            if v and len(v["A"]) == n and all(len(x) == n for x in v["A"]) and len(v["b"]) == n:
                self.A, self.b, self.n = [[float(y) for y in x] for x in v["A"]], [float(x) for x in v["b"]], int(v["n"])
        except (KeyError, TypeError, ValueError):
            pass
        self.w = self.coz()

    def veri(self):
        return {"A": self.A, "b": self.b, "n": self.n}

    def coz(self):
        n = len(ON)
        m = [[self.A[i][j] + (GUVEN[i] if i == j else 0) for j in range(n)] + [self.b[i] + GUVEN[i] * ON[i]] for i in range(n)]
        for i in range(n):
            p = max(range(i, n), key=lambda r: abs(m[r][i]))
            m[i], m[p] = m[p], m[i]
            for r in range(n):
                if r != i:
                    k = m[r][i] / m[i][i]
                    m[r] = [a - k * b for a, b in zip(m[r], m[i])]
        return [max(ON[i] * .1, m[i][n] / m[i][i]) for i in range(n)]

    def ogren(self, x, watt):
        if not .5 < watt < 250:
            return
        for i in range(len(x)):
            for j in range(len(x)):
                self.A[i][j] = self.A[i][j] * .9985 + x[i] * x[j]  # Eski ölçümler yavaşça unutulur
            self.b[i] = self.b[i] * .9985 + x[i] * watt
        self.n += 1
        self.w = self.coz()

    def paylar(self, x):
        return [a * b for a, b in zip(self.w, x)]


def etkenler(isik_, cpu, hz, kart):
    return [1.0, (isik_ or 0), cpu, min(2.0, max(0.0, (hz - 60) / 84)) if hz else 0.0, 1.0 if kart else 0.0]


def kucuk(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def penceresi_var(ad):
    return bool(ekran.komut("xdotool", "search", "--class", re.escape(ad)).stdout.strip())


def sure_yaz(dk):
    dk = max(0, int(dk))
    return _("{0} sa {1} dk").format(dk // 60, dk % 60) if dk >= 60 else _("{0} dk").format(dk)


class Asistan:
    """Ölçer, öğrenir, önerir. Ayarlar'daki pil sayfası da aynı sınıfı yalnız okumak için kullanır."""

    def __init__(self, yazar=False):
        self.yazar = yazar
        self.d = {"model": None, "gecmis": [], "fis": [], "tepki": {}, "gun": {}, "sarj": [0, 0], **json_oku(DURUM, {})}
        self.m = Model(self.d["model"])
        self.islemci = Islemci()
        self.watt = self.son = None
        self.uyg, self.kart_say, self.pil_bas = {}, 0, 0
        self.ek = None
        self.ek_an = 0

    def sakla(self):
        if self.yazar:
            self.d["model"] = self.m.veri()
            json_yaz(DURUM, self.d)

    def ekran_bak(self):
        if time.monotonic() - self.ek_an > 240 or self.ek is None:
            self.ek, self.ek_an = dahili_ekran() or {}, time.monotonic()
        return self.ek

    def olc(self, ogren=True):
        p = pil()
        if not p:
            return None
        cpu, uyg = self.islemci.fark()
        i, k, e = isik(), ikinci_kart(), self.ekran_bak()
        x = etkenler(i["oran"] if i else 0, cpu, e.get("hz", 0), k and k["uyanik"])
        for a in set(self.uyg) | set(uyg):
            self.uyg[a] = self.uyg.get(a, 0) * .8 + uyg.get(a, 0) * .2
        self.uyg = {a: v for a, v in self.uyg.items() if v > .0005}
        self.kart_say = self.kart_say + 1 if k and k["uyanik"] else 0
        if p["pilde"]:
            self.pil_bas = self.pil_bas or time.time()
            w = p["watt"] or sum(self.m.paylar(x))
            self.watt = w if self.watt is None else self.watt * .7 + w * .3
            if ogren and p["watt"] and time.time() - self.pil_bas > 60:  # Fişten çıkınca ilk dakika ölçüm oturmaz
                self.m.ogren(x, p["watt"])
        else:
            self.pil_bas, self.watt = 0, None
        self.son = {**p, "x": x, "cpu": cpu, "isik": i, "kart": k, "hz": e.get("hz", 0), "ekran": e}
        return self.son

    def paylar(self):
        """Etken başına watt. Toplamı gerçekten ölçülen tüketime eşitlenir: tahmin ölçümle çelişmesin."""
        p = self.m.paylar(self.son["x"])
        k = self.watt / max(.1, sum(p)) if self.watt else 1
        return [x * k for x in p]

    def kalan(self, ek=0.0):
        """Kalan dakika. ek: tüketim bu kadar watt azalsaydı."""
        if not self.son or not self.watt:
            return None
        return 60 * self.son["wh"] / max(1.0, self.watt - ek)

    def kazanc(self, watt):
        k = self.kalan()
        return 0 if k is None else max(0, self.kalan(min(watt, self.watt * .8)) - k)

    def fis_saati(self):
        """Genelde saat kaçta takıyorsun? En az 4 gün aynı saate yakınsa dakika olarak, yoksa None."""
        l = sorted(t % 1440 for t in self.d["fis"][-20:])
        if len(l) < 4:
            return None
        o = l[len(l) // 2]
        return o if sum(abs(x - o) < 75 for x in l) >= len(l) * .6 else None

    def oneriler(self, aktif=""):
        """[{kod, ad, alt, dk, dugme}] En çok kazandırandan başlar."""
        s, l = self.son, []
        if not s:
            return l
        k = min(1.0, self.watt / max(.1, sum(self.m.paylar(s["x"])))) if self.watt else 1
        w = [x * k for x in self.m.w]
        if s["pilde"] and self.watt:
            if s["hz"] > 62 and ekran.tasarruf_hz(s["ekran"]):
                l.append(("hz", _("Ekranı 60 Hz'e indir"), _("Şu an {0} Hz. Yazı ve videoda fark etmezsin.").format(round(s["hz"])), w[3] * s["x"][3], _("60 Hz yap")))
            if s["isik"] and s["isik"]["oran"] > .58:
                l.append(("isik", _("Parlaklığı biraz kıs"), _("Şu an %{0}. Ekran ışığı pili en çok harcayanlardan.").format(round(s["isik"]["oran"] * 100)), w[1] * (s["isik"]["oran"] - .45), _("%45 yap")))
            if s["kart"] and s["kart"]["uyanik"] and self.kart_say >= 3:
                t = karti_tutan()
                l.append(("kart", _("{0} kartı uyumuyor").format(s["kart"]["ad"]), _("Uyanık tutan: {0}. Kapatırsan kart uyur.").format(", ".join(t[:3])) if t else _("Pilde boşuna harcıyor. HDMI takılıysa çıkar, oyun ya da 3B program açıksa kapat."), w[4], ""))
            for a, v in sorted(self.uyg.items(), key=lambda x: -x[1])[:3]:
                if v > .04 and a.lower() not in (aktif.lower(), "xorg", "picom", "kworker", "ayarlar", "yalin-ai", "guc-ekran", "pencereler", "rihtim", "apt", "dpkg") and not a.startswith("kworker") and penceresi_var(a):
                    l.append(("uyg:" + a, _("{0} arkada çalışıyor").format(a), _("İşlemcinin %{0} kadarını kullanıyor. İşin yoksa kapat.").format(round(v * 100)), w[2] * v, _("Penceresini kapat")))
            kl = isik("leds", "*kbd_backlight")
            if kl and kl["v"] > 0:
                l.append(("klavye", _("Klavye ışığını kapat"), "", .7 * kl["oran"], _("Kapat")))
            f, k = self.fis_saati(), self.kalan()
            if f is not None and k and not secenek("uzun"):
                t = time.localtime()
                gerek = (f - (t.tm_hour * 60 + t.tm_min)) % 1440
                if k + 10 < gerek < 600:
                    bit = time.strftime("%H:%M", time.localtime(time.time() + k * 60))
                    l.append(("uzun", _("Pil {0} gibi biter").format(bit), _("Sen genelde {0} civarında takıyorsun. En uzun pil modu yetişmene yardım eder.").format(f"{f // 60:02d}:{f % 60:02d}"), self.watt * .18, _("Modu aç")))
        a, b = self.d["sarj"]
        if sinir_var() and sinir() in (None, 100) and a > 3000 and b / a > .85:
            l.append(("sinir", _("Şarjı %80'de tut"), _("Bilgisayar neredeyse hep fişte. %80'de durmak pilin ömrünü uzatır."), 0, _("Ayarla")))
        c = []
        for kod, ad, alt, watt, d in l:
            t = self.d["tepki"].get(kod, {})
            dk = round(self.kazanc(watt)) if watt else 0
            c.append({"kod": kod, "ad": ad, "alt": alt, "watt": watt, "dk": dk, "dugme": d, "kapali": t.get("ret", 0) >= 3, "puan": (dk or 12) * (1 + t.get("kabul", 0)) / (1 + 2 * t.get("ret", 0))})
        return sorted(c, key=lambda x: -x["puan"])

    def tepki(self, kod, ne):
        """ne: kabul, ret. Üç kez geri çevrilen öneri bir daha bildirim olarak gelmez."""
        t = self.d["tepki"].setdefault(kod, {})
        t[ne] = t.get(ne, 0) + 1
        if ne == "kabul":
            t["ret"] = 0
        self.sakla()

    def soylenecek(self, aktif=""):
        """Şimdi bildirim göstermeye değer tek öneri ya da None: en az 10 dakika kazandırsın, yarım saatte bir, günde en çok 3."""
        if not secenek("oneri") or not self.son:
            return None
        g, simdi = time.strftime("%Y-%m-%d"), time.time()
        b = self.d["gun"]
        if b.get("g") != g:
            b.clear()
            b.update({"g": g, "n": 0, "son": b.get("son", 0), "kod": []})
        if b["n"] >= 3 or simdi - b["son"] < 1800 or self.son["pilde"] and (simdi - self.pil_bas < 300 or self.son["yuzde"] > 92):
            return None
        for o in self.oneriler(aktif):
            if not o["kapali"] and o["kod"] not in b["kod"] and (o["dk"] >= 10 or o["kod"] in ("uzun", "sinir")):
                b["n"], b["son"] = b["n"] + 1, simdi
                b["kod"].append(o["kod"])
                self.sakla()
                return o
        return None

    def kaydet(self):
        """Beş dakikada bir: geçmiş ve alışkanlık."""
        s = self.son
        if not s:
            return
        t = time.time()
        self.d["gecmis"] = [x for x in self.d["gecmis"] if t - x[0] < 172800] + [[int(t), s["yuzde"], round(self.watt or 0, 1), int(s["pilde"])]]
        a, b = self.d["sarj"]
        if a > 20000:
            a, b = a / 2, b / 2
        self.d["sarj"] = [a + 5, b + (5 if s["fis"] and s["yuzde"] >= 90 else 0)]
        self.sakla()

    def takildi(self):
        t = time.localtime()
        if self.pil_bas and time.time() - self.pil_bas > 1200:  # Kısa kesintiler alışkanlık değildir
            self.d["fis"] = (self.d["fis"] + [t.tm_hour * 60 + t.tm_min])[-20:]
        self.sakla()

    def ozet(self):
        """Yalın AI'nın söyleyeceği düz metin."""
        s = self.son
        if not s:
            return "Bu bilgisayarda pil görünmüyor."
        if not s["pilde"]:
            return f"Şu an fiştesin, pil yüzde {s['yuzde']}." + (f" Pil ilk günkü kapasitesinin yüzde {s['saglik']} kadarını tutuyor." if s["saglik"] else "") + " Neyin harcadığını ölçebilmem için fişten çıkar, birkaç dakika sonra sor."
        p = sorted(zip((e[1] for e in ETKEN), self.paylar()), key=lambda x: -x[1])
        m = f"Pil yüzde {s['yuzde']}, şu an {self.watt:.1f} watt harcıyorsun, yaklaşık {sure_yaz(self.kalan())} gider. En çok harcayan: {kucuk(p[0][0])} ({p[0][1]:.1f} W), sonra {kucuk(p[1][0])} ({p[1][1]:.1f} W)."
        o = [x for x in self.oneriler() if x["dk"] >= 3][:2]
        return m + (" " + " ".join(f"{x['ad']}: yaklaşık {x['dk']} dakika kazandırır." for x in o) if o else " Boşa giden bir şey görmüyorum.")


# --- Uygulamak
def yardimci(*k):
    return subprocess.run(["pkexec", "/usr/lib/dagitim/guncelle-yardimci", "pil", *k], capture_output=True).returncode == 0


def sinir_yolu():
    return next((f"{p}/charge_control_end_threshold" for p in piller() if os.path.exists(f"{p}/charge_control_end_threshold")), None)


def sinir_var():
    return sinir_yolu() is not None


def sinir():
    y = sinir_yolu()
    return sayi(y) if y else None


def uygula(kod, aktif=None):
    """Önerinin düğmesi."""
    if kod == "hz":
        e = dahili_ekran()
        return bool(e and ekran.hz_sec(e["ad"], ekran.tasarruf_hz(e)))
    if kod == "isik":
        i = isik()
        return bool(i and isik_yaz(i, .45))
    if kod == "klavye":
        i = isik("leds", "*kbd_backlight")
        return bool(i and isik_yaz(i, 0))
    if kod == "uzun":
        uzun(True)
        return True
    if kod == "sinir":
        return yardimci("sinir", "80")
    if kod.startswith("uyg:"):  # Pencereye kapanmasını söyle: kaydedilmemiş iş varsa uygulama sorar
        return pencere_kapat(kod[4:])
    return False


def pencere_kapat(ad):
    k = '''import sys, gi
gi.require_version("Gtk", "3.0"); gi.require_version("Wnck", "3.0")
from gi.repository import Gtk, GLib, Wnck
e = Wnck.Screen.get_default(); e.force_update(); n = 0
def comm(p):
    try: return open(f"/proc/{p}/comm").read().strip()
    except OSError: return ""
for w in e.get_windows():
    if w.get_window_type() == Wnck.WindowType.NORMAL and sys.argv[1].lower() in (comm(w.get_pid()).lower(), (w.get_class_group_name() or "").lower()):
        w.close(0); n += 1
GLib.timeout_add(300, Gtk.main_quit); Gtk.main(); sys.exit(0 if n else 1)'''
    return subprocess.run(["python3", "-c", k, ad], capture_output=True).returncode == 0


def profil(ad):
    """Güç modu. Xfce'nin güç yöneticisi de fiş değişince kendi modunu yazar, ikisi çatışmasın."""
    return ekran.komut("powerprofilesctl", "set", ad).returncode == 0


def xfpm(oz, tur, v):
    ekran.komut("xfconf-query", "-c", "xfce4-power-manager", "-p", "/xfce4-power-manager/" + oz, "-n", "-t", tur, "-s", str(v))


class Tasarruf:
    """Fişten çıkınca kıs, takınca geri aç. Elle değiştirdiğin şeye dokunmaz."""
    KAYIT = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/tmp", "yalin-pil-onceki.json")

    def __init__(self):
        self.o = json_oku(self.KAYIT, {})

    def yaz(self):
        json_yaz(self.KAYIT, self.o)

    def pile(self):
        s = secenek()
        if not s["oto"] or self.o.get("pilde"):
            return
        self.o = {"pilde": True, "profil": ekran.komut("powerprofilesctl", "get").stdout.strip() or "balanced"}
        profil("power-saver")
        e = dahili_ekran()
        if s["hz60"] and e and e["hz"] > 62:
            h = ekran.tasarruf_hz(e)
            if h and ekran.hz_sec(e["ad"], h):
                self.o.update(ekran=e["ad"], hz=ekran.secili_hz(ekran.oku(), e["ad"]) or e["hz"], inen=h)
        i, hedef = isik(), .35 if s["uzun"] else .55
        if s["isik"] and i and i["oran"] > hedef and isik_yaz(i, hedef):
            self.o.update(isik=i["oran"], isik_inen=hedef)
        kl = isik("leds", "*kbd_backlight")
        if s["uzun"] and kl and kl["v"] and isik_yaz(kl, 0):
            self.o["klavye"] = kl["oran"]
        self.yaz()

    def fise(self):
        o, self.o = self.o, {}
        self.yaz()
        if not o.get("pilde"):
            return
        if ekran.komut("powerprofilesctl", "get").stdout.strip() == "power-saver":
            profil(o.get("profil") if o.get("profil") != "power-saver" else "balanced")
        if o.get("hz"):
            e = next((x for x in ekran.oku() if x["ad"] == o["ekran"] and x["acik"]), None)
            if e and abs(e["hz"] - o["inen"]) < 1:
                ekran.hz_sec(e["ad"], o["hz"])
        i = isik()
        if o.get("isik") and i and i["oran"] <= o["isik_inen"] + .03:
            isik_yaz(i, o["isik"])
        kl = isik("leds", "*kbd_backlight")
        if o.get("klavye") and kl and not kl["v"]:
            isik_yaz(kl, o["klavye"])


def uzun(acik):
    """En uzun pil modu: ek olarak parlaklık daha düşük, işlemcinin turbo hızı kapalı."""
    secenek("uzun", bool(acik))
    yardimci("uzun", "1" if acik else "0")
    p = pil()
    if p and p["pilde"]:
        t = Tasarruf()
        if acik:
            i = isik()
            if i and i["oran"] > .35:
                t.o.setdefault("isik", i["oran"])
                t.o["isik_inen"] = .35
                isik_yaz(i, .35)
            e = dahili_ekran()
            if e and e["hz"] > 62 and ekran.tasarruf_hz(e):
                t.o.update(ekran=e["ad"], hz=ekran.secili_hz(ekran.oku(), e["ad"]) or e["hz"], inen=ekran.tasarruf_hz(e))
                ekran.hz_sec(e["ad"], t.o["inen"])
            t.o.setdefault("profil", ekran.komut("powerprofilesctl", "get").stdout.strip() or "balanced")
            t.o["pilde"] = True
            profil("power-saver")
            t.yaz()


# --- Arka planda (guc-ekran --izle)
def asistan_baslat(GLib, Gio):
    """Yalnız pilde dakikada bir ölçer. Fişte beş dakikada bir bakar: kendisi pil harcamasın."""
    a, t = Asistan(True), Tasarruf()
    if secenek("oto"):
        xfpm("profile-on-battery", "string", "power-saver")
    durum = {"pilde": None, "saat": 0, "n": 0}

    def aktif():
        x = ekran.komut("xdotool", "getactivewindow", "getwindowpid").stdout.strip()
        return surec_adi(x) if x.isdigit() else ""

    def bildir(o):
        """Düğmeli bildirim. Ana döngü beklemesin diye sonucu ayrı süreçten okunur."""
        k = ["notify-send", "-a", _("Pil asistanı"), "-i", "battery", "-t", "25000"]
        if o["dugme"]:
            k += ["-A", "yap=" + o["dugme"]]
        k += ["-A", "gec=" + _("Gerek yok"), "-A", "default=" + _("Aç"), o["ad"], (o["alt"] + (" " + _("Yaklaşık {0} dakika kazandırır.").format(o["dk"]) if o["dk"] else "")).strip()]
        try:
            p = Gio.Subprocess.new(k, Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_SILENCE)
        except GLib.Error:
            return

        def bitti(p, s):
            try:
                _ok, c, _e = p.communicate_utf8_finish(s)
            except GLib.Error:
                return
            c = (c or "").strip()
            if c == "yap":
                a.tepki(o["kod"], "kabul")
                uygula(o["kod"])
                n = a.d["tepki"][o["kod"]]["kabul"]
                if o["kod"] in ("hz", "isik") and n >= 2:  # İki kez kabul etti: bundan sonra kendiliğinden
                    secenek("hz60" if o["kod"] == "hz" else "isik", True)
            elif c == "gec":
                a.tepki(o["kod"], "ret")
            elif c == "default":
                subprocess.Popen(["ayarlar", "guc"], start_new_session=True)
        p.communicate_utf8_async(None, None, bitti)

    def bak():
        s = a.olc()
        if not s:
            return False
        durum["n"] += 1
        if not s["pilde"] or durum["n"] % 5 == 0:
            a.kaydet()
        o = a.soylenecek(aktif() if s["pilde"] else "")
        if o:
            bildir(o)
        return True

    def saat_kur(pilde):
        if durum["saat"]:
            GLib.source_remove(durum["saat"])
        durum["saat"] = GLib.timeout_add_seconds(60 if pilde else 300, bak)

    def degisti(*_x):
        p = pil()
        pilde = bool(p and p["pilde"])
        if pilde == durum["pilde"]:
            return False
        ilk, durum["pilde"] = durum["pilde"] is None, pilde
        if pilde:
            t.pile()
        else:
            t.fise()
            if not ilk:
                a.takildi()
        a.ek = None
        a.olc()
        saat_kur(pilde)
        return False
    v = None
    try:
        v = Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM, 0, None, "org.freedesktop.UPower", "/org/freedesktop/UPower", "org.freedesktop.UPower", None)
        v.connect("g-properties-changed", lambda *_x: GLib.timeout_add(1200, degisti) and None)  # Sürücü durumu biraz geç yazar
    except GLib.Error:
        pass
    degisti()
    return a, v
