"""Yalın AI'nın beyni: Türkçe cümleden ne istendiğini çıkarır ve yapar. İnternet kullanmaz.
coz(metin) → [Yanit]. Yanıtın düğmeleri vardır; tehlikeli işler (kapatma gibi) düğmeyle onaylanır."""
import ast
import glob
import importlib.machinery
import importlib.util
import locale
import operator
import os
import re
import shlex
import shutil
import subprocess
import time
from dataclasses import dataclass, field

import ogren
import sohbet

KATLA = str.maketrans("ıİşŞğĞüÜöÖçÇâÂîÎûÛ", "iissgguuooccaaiiuu")
ORTAM = {**os.environ, "LC_ALL": "C.UTF-8"}


def sade(s):
    s = (s or "").replace("’", "'").translate(KATLA).lower()
    s = re.sub(r"(\w)'(\w)", r"\1 \2", s)
    return re.sub(r"\s+", " ", re.sub(r"[^\w+*/=%.,()\- ]+", " ", s)).strip()


@dataclass
class Yanit:
    metin: str
    dugmeler: list = field(default_factory=list)  # [(yazı, iş)]  iş: komut listesi ya da çağrılabilir → Yanit | None
    niyet: str = ""
    iyi: bool = True  # False: anlaşılmadı


def calis(*k, sure=10):
    try:
        return subprocess.run(k, capture_output=True, text=True, errors="replace", env=ORTAM, timeout=sure)
    except (OSError, subprocess.TimeoutExpired):
        return subprocess.CompletedProcess(k, 127, "", "")


def ac(*k):
    try:
        subprocess.Popen(k, start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


# --- Sayılar ve hesap
BIR = {"sifir": 0, "bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9}
ON = {"on": 10, "yirmi": 20, "otuz": 30, "kirk": 40, "elli": 50, "altmis": 60, "yetmis": 70, "seksen": 80, "doksan": 90}
KAT = {"bin": 1000, "milyon": 10 ** 6, "milyar": 10 ** 9}


def sayilari_yaz(s):
    """"yirmi beş" → 25. Konuşmadan gelen sayılar için. "bir" tek başınaysa sözcük olarak kalır."""
    cikti, top, ara, var, tek = [], 0, 0, False, []

    def bitir():
        nonlocal top, ara, var, tek
        if var:
            cikti.append("bir" if tek == ["bir"] else str(top + ara))
        top, ara, var, tek = 0, 0, False, []
    for k in s.split():
        if k in BIR or k in ON or k == "yuz" or k in KAT:
            tek.append(k)
            var = True
            if k in BIR:
                ara += BIR[k]
            elif k in ON:
                ara += ON[k]
            elif k == "yuz":
                ara = (ara % 100 or 1) * 100 + ara // 100 * 100 if ara < 10 else ara + 100
            else:
                top += (ara or 1) * KAT[k]
                ara = 0
        else:
            bitir()
            cikti.append(k)
    bitir()
    return " ".join(cikti)


ISLEM = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}


def hesapla(s):
    """Dört işlem ve yüzde. Hesap değilse None."""
    s = sayilari_yaz(sade(s))
    s = re.sub(r"\b(kac eder|kac yapar|kactir|kac|nedir|eder|yapar|hesapla|sonucu|esittir)\b|=", " ", s)
    s = re.sub(r"(\d)\.(\d{3})\b", r"\1\2", s).replace(",", ".")
    m = re.fullmatch(r"\s*([\d.]+)\s*(?:n?[iu]n)?\s*(?:yuzde|%)\s*([\d.]+)\s*\w{0,3}\s*", s) or None
    if m:
        a, y = m[1], m[2]
    else:
        m = re.fullmatch(r"\s*(?:yuzde|%)\s*([\d.]+)\s*\w{0,3}\s+([\d.]+)\s*|\s*([\d.]+)\s*(?:n?[iu]n)\s*(?:yuzde|%)\s*([\d.]+)\s*\w{0,3}\s*", s)
        if m:
            a, y = (m[2], m[1]) if m[1] else (m[3], m[4])
    try:
        if m:
            return float(a) * float(y) / 100
        for sz, i in ((r"carpi|kere|defa|\bx\b", "*"), (r"bolu", "/"), (r"arti", "+"), (r"eksi", "-")):
            s = re.sub(rf"\b(?:{sz})\b" if "x" not in sz else sz, f" {i} ", s)
        s = s.strip()
        if not re.fullmatch(r"[\d.+\-*/() ]+", s) or not re.search(r"\d\s*[+\-*/]\s*[\d(\-]", s) or len(s) > 80:
            return None

        def don(d):
            if isinstance(d, ast.Expression):
                return don(d.body)
            if isinstance(d, ast.Constant) and isinstance(d.value, (int, float)):
                return d.value
            if isinstance(d, ast.BinOp):
                return ISLEM[type(d.op)](don(d.left), don(d.right))
            if isinstance(d, ast.UnaryOp):
                return ISLEM[type(d.op)](don(d.operand))
            raise ValueError
        return don(ast.parse(re.sub(r"\b0+(\d)", r"\1", s), mode="eval"))
    except ZeroDivisionError:
        return float("inf")
    except (ValueError, SyntaxError, KeyError, OverflowError):
        return None


def sayi(x):
    if x == float("inf"):
        return "Sıfıra bölünmez."
    s = f"{x:,.6f}".rstrip("0").rstrip(".") if isinstance(x, float) and x != int(x) else f"{int(x):,}"
    return s.replace(",", " ").replace(".", ",").replace(" ", ".")


# --- Teşhis: Donanım Kontrolü'nün gözleriyle bakar
def donanim():
    y = "/usr/bin/donanim-kontrol"
    o = importlib.util.spec_from_loader("donanim_kontrol", importlib.machinery.SourceFileLoader("donanim_kontrol", y))
    m = importlib.util.module_from_spec(o)
    o.loader.exec_module(m)
    return m


DON = ("Donanım Kontrolü'nü aç", ["donanim-kontrol"])


def teshis(ad, *dugme):
    try:
        m = donanim()
        s = getattr(m, ad)(type("D", (), {"yazilim": [], "disk": {}})())
    except Exception:
        return Yanit("Buna şu an bakamadım.", [DON])
    if not s:
        return Yanit("Bu bilgisayarda böyle bir parça görünmüyor.", [DON])
    return Yanit(f"Baktım: {s[1]}." + (f" {s[2]}" if s[2] and s[0] != "iyi" else ""), [*dugme, DON])


def ses_yok():
    ses = calis("pactl", "get-sink-volume", "@DEFAULT_SINK@").stdout
    kapali = "yes" in calis("pactl", "get-sink-mute", "@DEFAULT_SINK@").stdout
    m = re.search(r"(\d+)%", ses)
    if kapali or (m and int(m[1]) < 20):
        calis("pactl", "set-sink-mute", "@DEFAULT_SINK@", "0")
        calis("pactl", "set-sink-volume", "@DEFAULT_SINK@", "60%")
        return Yanit(f"Buldum: ses {'kapalıydı' if kapali else 'çok kısıktı'}. Açtım, şimdi yüzde 60.", [("Ses ayarları", ["pavucontrol"]), DON])
    y = teshis("ses", ("Ses ayarları", ["pavucontrol"]))
    if "hazır" in y.metin:
        y.metin = ("Ses kartı çalışıyor ve sesi açık. Ses yanlış yere gidiyor olabilir (HDMI ya da kulaklık). "
                   "Ses ayarları > Çıkış Aygıtları'ndan hoparlörünü seç.")
    return y


def internet_yok():
    s = calis("nmcli", "networking", "connectivity", "check", sure=15).stdout.strip()
    if s == "full":
        return Yanit("İnternet çalışıyor görünüyor. Sorun tek bir sitedeyse o site kapalı olabilir.", [("Wi-Fi bağlantıları", ["nm-connection-editor"])])
    if "disabled" in calis("nmcli", "radio", "wifi").stdout and glob.glob("/sys/class/net/*/wireless"):
        calis("nmcli", "radio", "wifi", "on")
        return Yanit("Buldum: Wi-Fi kapalıydı, açtım. Birkaç saniye içinde bilinen ağına bağlanır.", [DON])
    y = teshis("wifi", ("Ağı yeniden başlat", agi_yenile))
    if glob.glob("/sys/class/net/*/wireless"):
        y.metin += " Paneldeki ağ simgesinden ağını seç, bağlıysan modemi kapatıp aç."
    return y


def agi_yenile():
    calis("nmcli", "networking", "off")
    time.sleep(1)
    calis("nmcli", "networking", "on")
    return Yanit("Ağı kapatıp açtım. On saniye sonra yeniden dene.")


def yavas():
    """En çok işlemci ve bellek kullananı bulur."""
    calis("true")
    s = calis("ps", "-eo", "pid=,user:32=,pcpu=,rss=,comm=", "--sort=-rss").stdout
    uyg = {}
    for x in s.splitlines():
        p = x.split(None, 4)
        if len(p) == 5:
            a = uyg.setdefault(re.sub(r"^(firefox|forkserver|Isolated|Web|WebExtensions|Privileged|RDD|Socket|Utility).*", "firefox-esr", p[4]), [0.0, 0])
            a[0] += float(p[2])
            a[1] += int(p[3])
    m = dict(re.findall(r"^(\w+):\s+(\d+)", open("/proc/meminfo", encoding="ascii").read(), re.M))
    bos = int(m["MemAvailable"]) / int(m["MemTotal"])
    b = shutil.disk_usage("/")
    buyuk = max(uyg.items(), key=lambda x: x[1][1], default=("", [0, 0]))
    n = []
    if bos < .15:
        n.append(f"Bellek neredeyse dolu. En çok {buyuk[0]} kullanıyor ({buyuk[1][1] // 1024} MB), kapatırsan rahatlar")
    if os.getloadavg()[0] > (os.cpu_count() or 1) * 1.2:
        c = max(uyg.items(), key=lambda x: x[1][0])
        n.append(f"İşlemci çok meşgul, başı {c[0]} çekiyor")
    if b.free < 3e9:
        n.append(f"Diskte sadece {b.free / 1e9:.0f} GB yer kalmış")
    d = [("Görev Yöneticisi", ["xfce4-taskmanager"]), ("Güç modu", ["guc-ekran"])]
    return Yanit("Baktım. " + ". ".join(n) + "." if n else
                 f"Baktım: bellek, işlemci ve disk rahat görünüyor. En çok belleği {buyuk[0]} kullanıyor ({buyuk[1][1] // 1024} MB). Uzun süredir açıksa yeniden başlatmayı dene.", d)


def pil_durumu():
    """Pil asistanının ölçümü: neye gidiyor, ne yapsan uzar."""
    import pil
    if not pil.pil():
        return Yanit("Bu bilgisayarda pil görünmüyor.", [("Güç modu", ["ayarlar", "guc"])])
    a = pil.Asistan()
    time.sleep(1.5)
    a.olc(False)
    return Yanit(a.ozet(), [("Pil ayarları", ["ayarlar", "guc"]), ("En uzun pil modunu aç", lambda: (pil.uzun(True), Yanit("En uzun pil modunu açtım. Ağır işler biraz yavaşlar, kapatmak için Ayarlar > Pil ve uyku."))[1])])


# --- Uygulamalar
TAKMA = {"tarayici": "firefox-esr", "internet": "firefox-esr", "fire fox": "firefox-esr", "firefox": "firefox-esr", "google": "firefox-esr", "word": "libreoffice-writer",
         "yazi programi": "libreoffice-writer", "belge": "libreoffice-writer", "excel": "libreoffice-calc", "tablo": "libreoffice-calc", "powerpoint": "libreoffice-impress",
         "sunum": "libreoffice-impress", "dosya yoneticisi": "thunar", "dosyalar": "thunar", "dosyalarim": "thunar", "dosyalari": "thunar", "bilgisayarim": "thunar",
         "terminal": "xfce4-terminal", "ucbirim": "xfce4-terminal", "konsol": "xfce4-terminal", "hesap makinesi": "org.gnome.Calculator|galculator", "gorev yoneticisi": "xfce4-taskmanager",
         "ayarlar": "xfce-settings-manager", "ayarlari": "xfce-settings-manager", "denetim masasi": "xfce-settings-manager", "yazilim merkezi": "org.gnome.Software", "magaza": "org.gnome.Software",
         "uygulama merkezi": "org.gnome.Software", "guncelleme yoneticisi": "guncelleme-yoneticisi", "not defteri": "org.xfce.mousepad", "fotograflar": "thunar", "gorunum": "gorunum",
         "donanim kontrolu": "donanim-kontrol", "video oynatici": "org.xfce.Parole", "geri yukleme": "timeshift-gtk"}
EK = r"(?:lari|leri|larini|lerini|ini|ini|unu|sini|sunu|yi|yu|ni|nu|i|u|in|un|a|e)?"


def uygulamalar():
    """{sade ad: (görünen ad, kimlik)}"""
    import gi
    gi.require_version("Gio", "2.0")
    from gi.repository import Gio
    s = {}
    for a in Gio.AppInfo.get_all():
        if a.should_show():
            for ad in {a.get_display_name(), a.get_name(), a.get_id().removesuffix(".desktop").split(".")[-1]}:
                s.setdefault(sade(ad), (a.get_display_name(), a.get_id()))
    return s


def uygulama_bul(ad):
    """"firefoxu", "hesap makinesini" → (görünen ad, kimlik) ya da None."""
    ad = ad.strip()
    if not ad:
        return None
    try:
        hep = uygulamalar()
    except Exception:
        hep = {}
    kim = {k.removesuffix(".desktop").lower(): (g, k) for g, k in hep.values()}

    def uyar(aranan):
        return re.fullmatch(re.escape(aranan) + r"\s?" + EK, ad)
    for t in sorted(TAKMA, key=len, reverse=True):
        if uyar(t) or (t.endswith("i") and re.fullmatch(re.escape(t[:-1]) + r"(i|sini|ni)", ad)):
            for k in TAKMA[t].split("|"):
                if k.lower() in kim:
                    return kim[k.lower()]
    for k in sorted(hep, key=len, reverse=True):
        if len(k) > 2 and uyar(k):
            return hep[k]
    parca = [x for x in ad.split() if len(x) > 3]
    for k in sorted(hep, key=len):  # "gimpi", "writeri": adın bir sözcüğü
        if any(re.fullmatch(re.escape(w) + EK, p) for p in parca for w in k.split() if len(w) > 3):
            return hep[k]
    return None


def baslat(kimlik):
    import gi
    from gi.repository import Gio
    try:
        return Gio.DesktopAppInfo.new(kimlik).launch([], None)
    except Exception:
        return ac("gtk-launch", kimlik)


def uygulama_ac(ad):
    u = uygulama_bul(ad)
    if u:
        return Yanit(f"{u[0]} açılıyor.") if baslat(u[1]) else Yanit(f"{u[0]} açılamadı.")
    ek = katalogda(ad)
    if ek:
        return Yanit(f"{ek['ad']} kurulu değil ama Yazılım Merkezi'nde var.", [(f"{ek['ad']} sayfasını aç", ["yazilim-merkezi", f"--uygulama={ek['kimlik']}"])])
    return None


def katalogda(ad):
    try:
        import katalog
        import sqlite3
        b = sqlite3.connect(f"file:{katalog.DOSYA}?mode=ro", uri=True)
        b.row_factory = sqlite3.Row
        try:
            for a in dict.fromkeys((ad, re.sub(EK[:-1] + "$", "", ad))):
                if len(a) > 2:
                    s = b.execute("select kimlik,ad from uyg where sad=? or sad like ? order by length(sad) limit 1", (a, a + " %")).fetchone()
                    if s:
                        return dict(s)
        finally:
            b.close()
    except Exception:
        pass
    return None


def uygulama_kur(ad):
    e = katalogda(ad)
    if e:
        return Yanit(f"{e['ad']} Yazılım Merkezi'nde var. Sayfasında Kur'a bas.", [(f"{e['ad']} sayfasını aç", ["yazilim-merkezi", f"--uygulama={e['kimlik']}"])])
    return Yanit(f"Yazılım Merkezi'nde “{ad}” diye arayayım mı?", [("Ara", ["yazilim-merkezi", f"--ara={ad}"])])


# --- Küçük işler
def ses_ayarla(yon):
    def is_():
        if yon == "ac":
            calis("pactl", "set-sink-mute", "@DEFAULT_SINK@", "0")
        if yon == "sus":
            calis("pactl", "set-sink-mute", "@DEFAULT_SINK@", "1")
            return Yanit("Sesi kapattım.", [("Geri aç", ses_ayarla("ac"))])
        m = re.search(r"(\d+)%", calis("pactl", "get-sink-volume", "@DEFAULT_SINK@").stdout)
        n = max(0, min(100, (int(m[1]) if m else 50) + {"kis": -15, "ac": 15}[yon]))
        calis("pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{n}%")
        return Yanit(f"Ses yüzde {n}.")
    return is_


def ses_yuzde(n):
    n = max(0, min(100, n))
    calis("pactl", "set-sink-mute", "@DEFAULT_SINK@", "0")
    calis("pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{n}%")
    return Yanit(f"Sesi yüzde {n} yaptım.")


AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
GUNLER = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()


def saat():
    return Yanit(time.strftime("Saat %H:%M."))


def tarih():
    t = time.localtime()
    return Yanit(f"Bugün {t.tm_mday} {AYLAR[t.tm_mon - 1]} {t.tm_year}, {GUNLER[t.tm_wday]}.")


def klasor(tur, yedek):
    return calis("xdg-user-dir", tur).stdout.strip() or os.path.expanduser(f"~/{yedek}")


def ekran_goruntusu():
    k = klasor("PICTURES", "Resimler")
    os.makedirs(k, exist_ok=True)
    y = os.path.join(k, time.strftime("Ekran %Y-%m-%d %H.%M.%S.png"))
    subprocess.Popen(["sh", "-c", 'sleep 1; exec xfce4-screenshooter -f -s "$1"', "sh", y], start_new_session=True)
    return Yanit(f"Çekiyorum. {os.path.basename(k)} klasörüne kaydedilecek.", [("Klasörü aç", ["thunar", k])])


def mod(koyu):
    ac("gorunum", "--mod", "koyu" if koyu else "acik")
    return Yanit("Koyu moda geçiyorum." if koyu else "Açık moda geçiyorum.", [("Geri al", lambda: mod(not koyu)), ("Görünüm", ["gorunum"])])


def wifi_ayarla(ac_):
    calis("nmcli", "radio", "wifi", "on" if ac_ else "off")
    return Yanit("Wi-Fi'ı açtım." if ac_ else "Wi-Fi'ı kapattım.", [] if ac_ else [("Geri aç", lambda: wifi_ayarla(True))])


def bluetooth_ayarla(ac_):
    calis("rfkill", "unblock" if ac_ else "block", "bluetooth")
    return Yanit("Bluetooth'u açtım. Cihaz eşlemek için ayarlarını aç." if ac_ else "Bluetooth'u kapattım.", [("Bluetooth ayarları", ["blueman-manager"])])


def muzik(ne):
    s = calis("busctl", "--user", "list", "--no-legend", "--acquired").stdout
    o = [x.split()[0] for x in s.splitlines() if x.startswith("org.mpris.MediaPlayer2.")]
    if not o:
        return Yanit("Şu an çalan bir şey bulamadım.")
    for x in o[:1] if ne != "Pause" else o:
        calis("busctl", "--user", "call", x, "/org/mpris/MediaPlayer2", "org.mpris.MediaPlayer2.Player", ne)
    return Yanit({"Pause": "Durdurdum.", "Play": "Devam ediyor.", "Next": "Sonrakine geçtim.", "Previous": "Öncekine döndüm."}[ne])


def hatirlat(s, ham):
    m = re.search(r"(\d+)\s*(saniye|dakika|dk|saat)", s)
    if not m:
        return Yanit("Ne kadar sonra hatırlatayım? Örneğin “10 dakika sonra çayı hatırlat” de.", niyet="hatirlat")
    sn = int(m[1]) * {"san": 1, "dak": 60, "dk": 60, "saa": 3600}[m[2][:3]]
    if not 0 < sn <= 86400:
        return Yanit("En fazla 24 saat sonrasına hatırlatabilirim.")
    ne = sayilari_yaz_ham(ham)
    ne = re.sub(r"(?i)\b(bana|yalın|lütfen|hatırlat\w*|haber ver|uyar|beni|kur|alarm|sonra(ya|sına)?|\d+\s*(saniye|dakika|dk|saat)\w*)\b", " ", ne)
    ne = re.sub(r"\s+", " ", ne).strip(" .,!") or "Süre doldu"
    r = calis("systemd-run", "--user", f"--on-active={sn}", "--timer-property=AccuracySec=1s", "--collect", "notify-send", "-u", "critical", "-a", "Yalın AI", "-i", "appointment-soon", "Hatırlatma", ne)
    return Yanit(f"Tamam, {m[1]} {m[2].replace('dk', 'dakika')} sonra hatırlatacağım: {ne}." if not r.returncode else "Hatırlatma kurulamadı.")


def sayilari_yaz_ham(ham):
    """Türkçe harfleri koruyarak baştaki sayı sözcüklerini rakama çevirir."""
    c = [k for k in ham.split()]
    s = [sade(k) for k in c]
    o = []
    i = 0
    while i < len(c):
        j = i
        while j < len(c) and (s[j] in BIR or s[j] in ON or s[j] == "yuz"):
            j += 1
        if j > i:
            o.append(sayilari_yaz(" ".join(s[i:j])).replace("bir", "1"))
            i = j
        else:
            o.append(c[i])
            i += 1
    return " ".join(o)


def not_al(ham):
    m = re.sub(r"(?i)^\s*(yalın\s+)?(bana\s+)?(bir\s+)?(not\s+al(ır mısın)?|not\s+et|şunu\s+yaz|not)\s*[:,]?\s*", "", ham).strip()
    if not m:
        return Yanit("Ne yazayım? Örneğin “not al: süt alınacak” de.")
    y = os.path.join(klasor("DESKTOP", "Masaüstü"), "Notlarım.txt")
    os.makedirs(os.path.dirname(y), exist_ok=True)
    with open(y, "a", encoding="utf-8") as f:
        f.write(time.strftime("%d.%m.%Y %H:%M  ") + m + "\n")
    return Yanit(f"Yazdım: “{m}”. Masaüstündeki Notlarım dosyasında.", [("Notları aç", ["xdg-open", y])])


def dosya_bul(ad):
    ev = os.path.expanduser("~")
    par = [p for p in sade(ad).split() if len(p) > 1]
    if not par:
        return Yanit("Hangi dosyayı arayayım?")
    s, t = [], time.time()
    for k, alt, dos in os.walk(ev):
        alt[:] = [a for a in alt if not a.startswith(".")]
        for d in dos:
            if not d.startswith(".") and all(p in sade(d) for p in par):
                s.append(os.path.join(k, d))
        if len(s) > 200 or time.time() - t > 4:
            break
    s.sort(key=lambda y: -os.path.getmtime(y) if os.path.exists(y) else 0)
    if not s:
        return Yanit(f"Ev klasöründe adında “{ad}” geçen dosya bulamadım.", [("Ayrıntılı ara", ["catfish", f"--path={ev}", ad])])
    return Yanit(f"{len(s)} dosya buldum." if len(s) > 1 else "Buldum.", [(os.path.basename(y)[:48], ["xdg-open", y]) for y in s[:5]])


def webde_ara(ne):
    from urllib.parse import quote_plus
    ac("xdg-open", "https://www.google.com/search?q=" + quote_plus(ne))
    return Yanit(f"Tarayıcıda “{ne}” aranıyor.")


def surum():
    try:
        with open("/usr/share/dagitim/surum", encoding="utf-8") as f:
            b = dict(re.findall(r'^(\w+)="?(.*?)"?$', f.read(), re.M))
    except OSError:
        b = {}
    return Yanit(f"{b.get('AD', 'Yalın')} {b.get('SURUM', '')} {b.get('SURUM_ADI', '')} kullanıyorsun.", [("Yalın Hakkında", ["hakkinda"]), ("Güncelleme Yöneticisi", ["guncelleme-yoneticisi"])])


def onay(soru, yazi, *k):
    return lambda: Yanit(soru, [(yazi, list(k))])


def yardim():
    return Yanit("Bana şöyle şeyler diyebilirsin:\n• Sesim çıkmıyor\n• Firefox'u aç, Spotify kur\n• Sesi kıs, karanlık moda geç, ekranı kilitle\n• 10 dakika sonra çayı hatırlat\n"
                 "• Not al: süt alınacak\n• Fatura dosyasını bul\n• 250'nin yüzde 18'i kaç\n• Yazıcı nasıl kurulur, Ankara'ya nasıl giderim\n\nBana öğretebilirsin de:\n• Çalışma modu deyince Writer'ı aç ve sesi kıs\n• Unutma, araba 3. katta", niyet="yardim")


def ses_tam():
    return ses_yuzde(100)


def kapat_sonra(n):
    m = re.search(r"(\d+)\s*(dakika|dk|saat)", n)
    if not m:
        return Yanit("Kaç dakika sonra kapatayım? Örneğin “bilgisayarı 30 dakika sonra kapat” de.")
    dk = int(m[1]) * (60 if m[2] == "saat" else 1)

    def kur():
        r = calis("shutdown", "-P", f"+{dk}")
        return Yanit(f"Tamam, {dk} dakika sonra kapanacak." if not r.returncode else "Kurulamadı.", [("Vazgeç", lambda: calis("shutdown", "-c") and Yanit("İptal ettim, kapanmayacak."))])
    return Yanit(f"Bilgisayar {dk} dakika sonra kapansın mı?", [("Evet, kur", kur)])


def ekran_kapat():
    subprocess.Popen(["sh", "-c", "sleep 1; exec xset dpms force off"], start_new_session=True)
    return Yanit("Ekranı kapatıyorum. Fareyi oynatınca açılır.")


def parlaklik(yon):
    k = sorted(glob.glob("/sys/class/backlight/*"))
    if not k:
        return Yanit("Bu ekranın parlaklığı bilgisayardan değişmiyor. Monitörün üstündeki tuşları kullan.", [("Ekran ayarları", ["ayarlar", "ekran"])])
    try:
        with open(k[0] + "/max_brightness", encoding="ascii") as f:
            en = int(f.read())
        with open(k[0] + "/brightness", encoding="ascii") as f:
            su = int(f.read())
    except (OSError, ValueError):
        return Yanit("Parlaklık okunamadı.")
    y = max(en // 20, min(en, su + yon * en // 5))
    calis("busctl", "call", "org.freedesktop.login1", "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session", "SetBrightness", "ssu", "backlight", os.path.basename(k[0]), str(y))
    return Yanit(f"Parlaklık yüzde {y * 100 // en}.")


def isinma():
    e = 0
    for y in glob.glob("/sys/class/hwmon/hwmon*/temp*_input") + glob.glob("/sys/class/thermal/thermal_zone*/temp"):
        try:
            with open(y, encoding="ascii") as f:
                e = max(e, int(f.read()) // 1000)
        except (OSError, ValueError):
            pass
    d = [("Güç modu", ["guc-ekran"]), ("Görev Yöneticisi", ["xfce4-taskmanager"])]
    if not 10 < e < 130:
        return Yanit("Bu bilgisayar sıcaklığını söylemiyor. Güç tasarrufu modu fanı ve ısıyı azaltır.", d)
    return Yanit(f"En sıcak yeri {e} derece. " + ("Yüksek. Havalandırma deliklerini kapatma, güç tasarrufuna geç, fan tozluysa temizlet." if e > 85 else
                 "Çalışırken normal. Fan rahatsız ediyorsa güç tasarrufuna geç." if e > 60 else "Gayet normal."), d)


def klasor_ac(tur, yedek):
    k = klasor(tur, yedek)
    return Yanit(f"{os.path.basename(k)} klasörünü açıyorum.") if ac("thunar", k) else Yanit("Açılamadı.")


def cop():
    return Yanit("Çöp kutusu boşaltılsın mı? İçindekiler geri gelmez.", [("Boşalt", lambda: calis("gio", "trash", "--empty") and Yanit("Çöp kutusu boş.")), ("Önce içine bak", ["thunar", "trash:///"])])


SITE = {"youtube": "https://www.youtube.com", "gmail": "https://mail.google.com", "facebook": "https://www.facebook.com", "instagram": "https://www.instagram.com", "netflix": "https://www.netflix.com",
        "whatsapp": "https://web.whatsapp.com", "e devlet": "https://www.turkiye.gov.tr", "edevlet": "https://www.turkiye.gov.tr", "haritalar": "https://www.google.com/maps", "harita": "https://www.google.com/maps",
        "ceviri": "https://translate.google.com", "eba": "https://www.eba.gov.tr", "e okul": "https://e-okul.meb.gov.tr", "twitter": "https://x.com", "chatgpt": "https://chatgpt.com", "claude": "https://claude.ai"}


def site_ac(ad):
    ac("xdg-open", SITE[ad])
    return Yanit(f"{ad.capitalize()} tarayıcıda açılıyor.")


def canli_bilgi(ham):
    return Yanit("İnternetsiz çalıştığım için güncel bilgiyi bilmem. Tarayıcıda arayayım mı?", [("Ara", lambda: webde_ara(ham))])


# --- Niyetler: her grup için en az bir kök geçmeli. Kök sözcüğün başıyla eşleşir ("kis" → kıs, kısar, kısalım). "=ac" tam sözcük.
YOKLUK = "yok|algilam|tanimi|bulami|alamiyo|gelmi|calismi|cikmi|gitti|kesil|bozul|olmuyor|duyul|duyam|duymu|baglanmi|baglanam|kopu|gorunmu|gormu|acilmi|sorun|ariza"
AC = "=ac|=acar|=acsana|=acabilir|=acin|=acik|=acalim|=agac|=sac|baslat|calistir|goster|=acilsin"
N = (
    ("ses-yok", ("ses|hoparlor|kulaklik", YOKLUK), "", ses_yok),
    ("mikrofon-yok", ("mikrofon", YOKLUK + "|test|kontrol|calis|bak"), "", lambda: teshis("mikrofon", ("Ses ayarları", ["pavucontrol"]))),
    ("internet-yok", ("internet|wifi|wi-fi|kablosuz|=ag|=aga|modem|sebeke|=net|=nete|=netim", YOKLUK + "|giremi"), "sesi|cek", internet_yok),
    ("bluetooth-yok", ("bluetooth|blutut", YOKLUK), "", lambda: teshis("bluetooth", ("Bluetooth ayarları", ["blueman-manager"]))),
    ("kamera-yok", ("kamera|webcam", YOKLUK + "|test|kontrol|calis|bak"), "", lambda: teshis("kamera")),
    ("dokunmatik-yok", ("dokunmatik|touchpad", YOKLUK), "", lambda: teshis("dokunmatik", ("Fare ayarları", ["ayarlar", "fare"]))),
    ("isinma", ("isin|=fan|=fani|=fanlar|=sicak",), "hava", isinma),
    ("yavas", ("yavas|=kasiyor|=kasma|takiliyor|donuyor|=agir|agirlas", ), "internet", yavas),
    ("yavas", ("bilgisayar|=pc", "gec acil|gec kapan"), "", yavas),
    ("donanim", ("donanim|=parca|surucu", "kontrol|bak|sorun|test|calis|durum|eksik"), "", lambda: Yanit("Bütün donanıma bakıyorum.", [DON]) if ac("donanim-kontrol") else Yanit("Açılamadı.")),
    ("ses-tam", ("ses", "=fulle|=full|sonuna kadar|=en yuksek|=sonuna"), "", ses_tam),
    ("ses-ac", ("ses", "=az|=dusuk|=kisik"), "", ses_ayarla("ac")),
    ("ses-kis", ("ses", "yariya"), "", lambda: ses_yuzde(30)),
    ("ses-sus", ("ses", "=kapat|=kapa|=sustur|=kes|=kis tamamen"), "", ses_ayarla("sus")),
    ("ses-sus", ("=sus|=sustur|sessiz",), "", ses_ayarla("sus")),
    ("ses-kis", ("ses", "=kis|=kisar|=kissana|=azalt|=dusur|=al çalt"), "", ses_ayarla("kis")),
    ("ses-ac", ("ses", "=ac|=yukselt|=arttir|=artir|=acar|=acsana|=agac|=sac|=cogalt"), "ayar", ses_ayarla("ac")),
    ("kilitle", ("ekran|bilgisayar|pc|=oturumu", "kilitle|=kitle|kilit"), "", lambda: Yanit("Kilitliyorum.") if ac("xflock4") else Yanit("Kilitlenemedi.")),
    ("ekran-goruntusu", ("ekran", "goruntu|resmi|foto|=ss", "al|cek|kaydet"), "nasil", ekran_goruntusu),
    ("ekran-kapat", ("ekran", "=kapat|=kapa|karart|=sondur"), "", ekran_kapat),
    ("cop", ("=cop|copu|=copleri|=cope", "bosalt|temizle|=sil"), "", cop),
    ("oturum", ("cikis yap|=oturumdan cik",), "", onay("Oturum kapatılsın mı?", "Oturumu kapat", "xfce4-session-logout", "--logout")),
    ("parlaklik-az", ("parlakli", "azalt|=kis|dusur|indir"), "", lambda: parlaklik(-1)),
    ("parlaklik-cok", ("parlakli", "arttir|artir|=ac|yukselt|cogalt"), "", lambda: parlaklik(1)),
    ("klasor", ("indirdi|indirilen", "nerede|nerde|=ac|goster|=nereye"), "", lambda: klasor_ac("DOWNLOAD", "İndirilenler")),
    ("klasor", ("=fotograflarim|=resimlerim|=fotolarim|=resimlerimi|=fotograflarimi", "nerede|nerde|=ac|goster"), "", lambda: klasor_ac("PICTURES", "Resimler")),
    ("klasor", ("=belgelerim|=belgelerimi|=dosyalarim", "nerede|nerde|=ac|goster"), "", lambda: klasor_ac("DOCUMENTS", "Belgeler")),
    ("kapat", ("bilgisayar|=pc|sistem|makine", "=kapat|=kapa|=kapansin|=kapatir"), "", onay("Bilgisayar kapatılsın mı? Açık belgelerini kaydet.", "Kapat", "systemctl", "poweroff")),
    ("yeniden", ("yeniden|tekrar", "baslat"), "ag", onay("Yeniden başlatılsın mı? Açık belgelerini kaydet.", "Yeniden başlat", "systemctl", "reboot")),
    ("uyku", ("uyku|uyut|=uyu|=uyusun",), "sorun|uyanm|uyumu|denen", onay("Uykuya alayım mı?", "Uyut", "systemctl", "suspend")),
    ("uyku-yok", ("uyku|uyan|uyu", YOKLUK + "|uyanm|uyumu"), "", lambda: teshis("uyku")),
    ("oturum", ("oturum|kullanici", "=kapat|cik|degistir"), "", onay("Oturum kapatılsın mı?", "Oturumu kapat", "xfce4-session-logout", "--logout")),
    ("koyu", ("karanlik|=koyu|gece modu|siyah tema",), "kapat|cik", lambda: mod(True)),
    ("acik", ("aydinlik|acik mod|acik tema|beyaz tema|gunduz modu",), "", lambda: mod(False)),
    ("acik", ("karanlik|=koyu", "kapat|cik"), "", lambda: mod(False)),
    ("wifi-ac", ("wifi|wi-fi|kablosuz", "=ac|=acar|=agac|=sac"), "", lambda: wifi_ayarla(True)),
    ("wifi-kapat", ("wifi|wi-fi|kablosuz", "=kapat|=kapa"), "", lambda: wifi_ayarla(False)),
    ("bluetooth-ac", ("bluetooth|blutut", "=ac|=acar|=agac|=sac"), "", lambda: bluetooth_ayarla(True)),
    ("bluetooth-kapat", ("bluetooth|blutut", "=kapat|=kapa"), "", lambda: bluetooth_ayarla(False)),
    ("muzik-dur", ("muzik|muzig|sarki|video|=calani", "durdur|=dur|kapat|beklet"), "", lambda: muzik("Pause")),
    ("muzik-dur", ("=durdur",), "", lambda: muzik("Pause")),
    ("muzik-devam", ("muzik|muzig|sarki|video", "devam"), "", lambda: muzik("Play")),
    ("muzik-sonraki", ("sonraki|siradaki", "sarki|parca|muzik|gec"), "", lambda: muzik("Next")),
    ("muzik-onceki", ("onceki", "sarki|parca|muzik|don"), "", lambda: muzik("Previous")),
    ("saat", ("saat", "=kac|=kaci|=kacta|=soyle"), "toplanti|sonra", saat),
    ("tarih", ("=bugun|tarih|=gunlerden", "gunlerden|=gun|=ne|=kac|ayin"), "hava|yap|yemek", tarih),
    ("pil", ("=pil|=pilim|=pili|sarj|batarya",), "", pil_durumu),
    ("disk", ("disk|=yer|depolama|hafiza", "=kac|=ne|kadar|kaldi|dol|bos|var"), "indir", lambda: teshis("disk", ("Dosyalar", ["thunar"]))),
    ("bellek", ("=ram|=rami|=ramim|bellek", ), "yavas", lambda: teshis("bellek", ("Görev Yöneticisi", ["xfce4-taskmanager"]))),
    ("hakkinda", ("islemci|=cpu|hangi linux|hangi isletim|ozellikleri|ekran kartim", "=ne|hangi|=neler|goster|=nedir|=neymis|bu"), "", lambda: Yanit("Bilgisayarının özeti açılıyor.") if ac("hakkinda") else Yanit("Açılamadı.")),
    ("geri-don", ("guncelle", "bozul|calismi|sorun|acilmi"), "", lambda: Yanit("Güncellemeden önce alınan noktaya dönebilirsin. Listeden bir tarih seç, Geri Yükle'ye bas. Kişisel dosyalarına dokunulmaz.", [("Geri dönüş noktaları", ["timeshift-launcher"])])),
    ("surum", ("surum|=versiyon", "=ne|=kac|hangi|yalin|sistem"), "guncel|yeni|duyar", surum),
    ("guncelle", ("guncelle",), "yazici|uygulamayi|surucu", lambda: Yanit("Güncelleme Yöneticisi açılıyor, oradan Denetle'ye bas.") if ac("guncelleme-yoneticisi") else Yanit("Açılamadı.")),
    ("saka", ("saka|fikra|=guldur",), "", lambda: Yanit("Bilgisayar doktora gitmiş. Doktor sormuş: “Neyin var?” “Bir virüs kapmışım.” Doktor: “Geçmiş olsun, sende Yalın kurulu değil miydi?”")),
    ("selam", ("=merhaba|=selam|=selamlar|gunaydin|=iyi aksamlar|=iyi gunler|=iyi geceler|=naber|=nasilsin|=nasilsiniz|=ne haber",), "", lambda: Yanit(f"Merhaba{' ' + ogren.oku()['ad'] if ogren.oku()['ad'] else ''}! Ne yapalım? “Neler yapabilirsin” dersen örnek veririm.")),
    ("tesekkur", ("tesekkur|=sagol|=sag ol|eyvallah|=eline saglik|=aferin|=bravo",), "", lambda: Yanit("Rica ederim. Başka bir şey olursa buradayım.")),
    ("kimsin", ("=kimsin|=adin ne|=nesin|=sen kimsin|kim yapti|seni kim|yalin ai|a.i nedir|=ai nedir|=yapay zeka misin|kac yasinda",), "", lambda: Yanit("Ben Yalın AI. Bu bilgisayarın içinde çalışırım, dediklerin dışarı gitmez. Yalın'ı youngbfg61 yaptı.")),
    ("sohbet-kur", ("sohbet|dil model", "=kur|yukle|indir|=ac|baslat"), "nasil", lambda: Yanit("Sohbet zaten kurulu, ne istersen yaz.") if sohbet.kurulu() else SOHBET_KUR),
    ("sohbet-sil", ("sohbet|dil model", "=sil|=kaldir"), "nasil", lambda: sohbet_sil()),
    ("yardim", ("neler yap|ne yapabil|neler bil|=yardim|=komutlar|ne ise yar",), "nasil", yardim),
)

# --- Nasıl yapılır: (kod, gruplar, anlatım, düğmeler)
K = (
    ("yazici", ("yazici|printer|=cikti|yazdir", ), "Yazıcını aç ve USB'ye tak ya da aynı Wi-Fi'a bağla. Çoğu kendiliğinden eklenir. Görünmüyorsa Yazıcılar'da Ekle'ye bas.", [("Yazıcılar", ["system-config-printer"])]),
    ("tarayici", ("belge tara|tarayicidan|=tarama|=scanner|kagit tara",), "Tarayıcını tak, Belge Tarayıcı'yı açıp Tara'ya bas.", [("Belge Tarayıcı", ["simple-scan"])]),
    ("geridon", ("onceki hal|eski hal|geri don|geri yukle|geri al|bozuldu guncel", ), "Güncellemeden önce alınan noktaya dönebilirsin. Listeden bir tarih seç, Geri Yükle'ye bas. Kişisel dosyalarına dokunulmaz.", [("Geri dönüş noktaları", ["timeshift-launcher"])]),
    ("internetyavas", ("internet|=net|=wifi", "yavas|=agir"), "Modeme yaklaş, modemi kapatıp aç, büyük bir indirme sürüyorsa bitmesini bekle. Kabloyla bağlanınca hızlanıyorsa sorun Wi-Fi sinyalinde.", [("Hız testi", ["xdg-open", "https://www.speedtest.net"])]),
    ("wifisifre", ("wifi|wi-fi|=ag|kablosuz|internet", "sifre|parola"), "Wi-Fi bağlantılarını aç, ağına çift tıkla, Kablosuz Güvenliği sekmesinde Parolayı göster'i işaretle.", [("Wi-Fi bağlantıları", ["nm-connection-editor"])]),
    ("goruntu", ("ekran goruntu|print screen",), "Print Screen tuşuna bas ya da “ekran görüntüsü al” de. Benim çektiklerim Resimler klasöründe.", [("Ekran görüntüsü al", ekran_goruntusu)]),
    ("bluetooth", ("bluetooth|blutut", ), "Kulaklığını ya da cihazını eşleştirme moduna al, Bluetooth ayarlarında Ara'ya bas, listeden seçip Eşleştir de.", [("Bluetooth ayarları", ["blueman-manager"])]),
    ("oyun", ("=oyun|=oyunlar|=oynamak|=steam",), "Yazılım Merkezi > Oyunlar'da ücretsiz oyunlar var. Steam de kurabilirsin, birçok Windows oyunu orada çalışır.", [("Steam sayfası", ["yazilim-merkezi", "--uygulama=com.valvesoftware.Steam"]), ("Yazılım Merkezi", ["yazilim-merkezi"])]),
    ("film", ("=film|=dizi|=video", "=izle|=izlemek|=izleyecegim|=ac|oynat"), "Netflix ve YouTube tarayıcıda çalışır. Bilgisayarındaki filme çift tıkla. Açılmazsa Yazılım Merkezi'nden VLC kur.", [("YouTube", lambda: site_ac("youtube")), ("VLC sayfası", ["yazilim-merkezi", "--uygulama=org.videolan.VLC"])]),
    ("office", ("=word|=excel|office|=ofis|powerpoint|=docx|=xlsx|=slayt", ), "Word, Excel ve PowerPoint dosyaları LibreOffice ile açılır, çift tıklaman yeter. Kaydederken aynı biçimi seçebilirsin.", [("Writer", ["libreoffice", "--writer"]), ("Calc", ["libreoffice", "--calc"])]),
    ("windowstan", ("windows", "=tasin|=tasi|=tasima|=tasinma|aktar|getir|dosyalarimi|=al|eski"), "Windows aynı bilgisayardaysa belgelerini, fotoğraflarını ve yer imlerini alabilirim. Windows'a dokunulmaz.", [("Windows'tan Taşın", ["windowstan-tasin"])]),
    ("telefon", ("telefon|=iphone|=android",), "Telefonunla ekrandaki karekodu okut. Uygulama kurmadan dosya gönderip alabilir, telefonu kumanda yapabilirsin.", [("Telefonunu Bağla", ["telefon-bagla"])]),
    ("exe", ("=exe|windows program|windows uygulama|=wine|windows oyun",), ".exe dosyasına çift tıkla. İlk seferde Windows uygulama desteği kurulur. Çoğu program çalışır, hepsi değil.", []),
    ("deb", ("=deb",), "İndirdiğin .deb dosyasına çift tıkla, Kur'a bas. Sadece güvendiğin siteden indirdiğini kur.", []),
    ("duvar", ("duvar kagid|arka plan|arkaplan|masaustunu|=tema|temayi|temalar",), "Görünüm uygulamasından tema ve duvar kağıdı seçebilirsin.", [("Duvar kağıtları", ["gorunum", "--duvar"]), ("Temalar", ["gorunum"])]),
    ("yazitipi", ("yazi tipi|=font|yazilar kucuk|yazilar buyuk|yazilar cok|bulanik|yaziyi buyut|yazi boyut|buyuk yazi",), "Görünüm > İnce ayar'dan yazı tipini ve boyunu değiştirebilirsin.", [("İnce ayar", ["gorunum", "--ince"])]),
    ("dil", ("=dil|=dili|klavye|=saat dilimi|ingilizce|turkce karakter",), "Dil, klavye düzeni ve saat dilimi Dil ve Saat uygulamasında.", [("Dil ve Saat", ["dil-saat"])]),
    ("parola", ("parola|sifre", "degis|unut|yenile"), "Uçbirimi açıp passwd yaz. Önce eski parolanı, sonra iki kez yenisini ister. Yazarken ekranda bir şey görünmez, bu normal.", [("Uçbirim", ["xfce4-terminal"])]),
    ("yansit", ("yansit|televizyon|=tv|=tvye|miracast|ikinci ekran|projeksiyon|hdmi",), "Kabloyla: HDMI'ı tak, açılan pencereden seç. Kablosuz: televizyonda ekran yansıtmayı aç, sonra Win+K'ya bas.", [("Ekran ayarları", ["ayarlar", "ekran"]), ("Kablosuz yansıt", ["ekran-yansit"])]),
    ("cozunurluk", ("cozunurluk|=hertz|=hz|ekran ayar|parlakli|ekran karanlik|ekran cok parlak",), "Çözünürlük ve yenileme hızı Ekran ayarlarında. Parlaklık için klavyendeki güneş simgeli tuşları ya da paneldeki güç simgesini kullan.", [("Ekran ayarları", ["ayarlar", "ekran"])]),
    ("guc", ("guc mod|performans|tasarruf|nvidia|ekran kart|fps",), "Güç ve Ekran Kartı uygulamasında güç modunu değiştirebilir, NVIDIA sürücüsünü kurabilirsin.", [("Güç ve Ekran Kartı", ["guc-ekran"])]),
    ("fare", ("=fare|=mouse|=faremi|=farem",), "Fareyi çıkarıp başka bir USB girişine tak, kablosuzsa pilini değiştir. Hızı ve kaydırma yönü Fare ayarlarında.", [("Fare ayarları", ["ayarlar", "fare"])]),
    ("kullanici", ("yeni kullanici|kullanici ekle|=hesap|cocuk hesab",), "Uçbirimde sudo adduser isim yaz (isim yerine küçük harfle kullanıcı adını). Parolasını ve adını sırayla sorar, sonra giriş ekranında görünür.", [("Uçbirim", ["xfce4-terminal"])]),
    ("kopya", ("kopyala|yapistir|=kes",), "Seç, Ctrl+C ile kopyala, Ctrl+V ile yapıştır. Kesmek için Ctrl+X. Uçbirimde Ctrl+Shift+C ve Ctrl+Shift+V.", []),
    ("tamekran", ("tam ekran|=f11",), "F11'e bas, çıkmak için yine F11. Pencereyi büyütmek için başlığına çift tıkla, yana sürüklersen ekranın yarısına oturur.", []),
    ("gizli", ("gizli dosya",), "Dosyalar'da Ctrl+H'ye bas. Gizlemek için yine aynı tuş.", [("Dosyalar", ["thunar"])]),
    ("sikistir", ("=zip|=rar|sikistir|arsiv|=7z",), "Arşive sağ tıklayıp Buraya Çıkart de. Sıkıştırmak için dosyaları seç, sağ tıkla, Arşiv Oluştur.", []),
    ("usb", ("bicimlendir|=format|formatla|=usb|=usbyi|=usbmi|flash|flas|harici disk",), "Taktığın bellek masaüstünde ve Dosyalar'da görünür. Çıkarmadan önce yanındaki çıkar simgesine bas. Biçimlendirmek için Diskler'i aç, doğru diski seçtiğinden emin ol: içindeki her şey silinir.", [("Diskler", ["gnome-disks"])]),
    ("pdf", ("=pdf",), "PDF'ler çift tıklayınca açılır. Writer'da yazdığını PDF yapmak için Dosya > Dışa Aktar > PDF Olarak Dışa Aktar.", []),
    ("yedek", ("=yedek|yedekle|yedegi",), "Kişisel dosyalarını harici bir diske kopyala, en sağlamı bu. Timeshift sistemin yedeğini alır, belgelerinin değil.", [("Dosyalar", ["thunar"]), ("Timeshift", ["timeshift-launcher"])]),
    ("virus", ("virus|guvenli mi|antivirus|guvenlik duvar",), "Yalın'da güvenlik duvarı açık gelir ve güvenlik yamaları her gün kurulur. Çoğu kişiye antivirüs gerekmez. Yine de bilmediğin .exe ve .deb dosyalarını açma.", [("Güvenlik duvarı", ["gufw"])]),
    ("kisayol", ("kisayol|=tuslar|=tuslari",), "Win: menü. Win+Y: Yalın AI. Win+I: Ayarlar. Win+L: kilitle. Win+K: kablosuz ekran. Print Screen: ekran görüntüsü. Alt+Tab: pencere değiştir.", [("Klavye ayarları", ["ayarlar", "klavye"])]),
    ("kaldir", ("kaldir|=sil", "uygulama|program"), "Yazılım Merkezi > Kurulu sekmesinde uygulamanın yanındaki Kaldır'a bas.", [("Yazılım Merkezi", ["yazilim-merkezi"])]),
    ("kur", ("uygulama|program|oyun", "=kur|kurulur|yukle|indir|=nasil"), "Yazılım Merkezi'ni aç, adını yaz, Kur'a bas. Yaklaşık 5.000 uygulama var.", [("Yazılım Merkezi", ["yazilim-merkezi"])]),
    ("panel", ("gorev cubug|=panel|=paneli|baslat menu|=menu|=menuyu",), "Menü stilini Görünüm > Menü'den değiştir. Panele sağ tıklayıp Panel Tercihleri'nden yerini ve boyunu ayarla.", [("Menü stilleri", ["gorunum", "--menu"])]),
    ("eposta", ("e-posta|eposta|=mail|=maili|outlook",), "Tarayıcıdan posta sitene girebilir ya da Yazılım Merkezi'nden Thunderbird kurabilirsin.", [("Thunderbird sayfası", ["yazilim-merkezi", "--uygulama=org.mozilla.Thunderbird"])]),
    ("foto", ("foto|resim", "duzenle|kirp|kucult"), "Küçük işler için resmi çift tıklayıp açman yeter. Düzenlemek için Yazılım Merkezi'nden GIMP kur.", [("GIMP sayfası", ["yazilim-merkezi", "--uygulama=org.gimp.GIMP"])]),
)
def kok_var(kokler, s):
    """kökler: "ses|=kis|ekran kart". Baş eşleşmesi; = ile tam sözcük."""
    b = f" {s} "
    return any(f" {k[1:]} " in b if k[0] == "=" else f" {k}" in b for k in kokler.split("|") if k)


def uyar(gruplar, degil, s):
    return all(kok_var(g, s) for g in gruplar) and not (degil and kok_var(degil, s))


def yer_adi(x):
    """"Taksim'e", "Ankara'ya", "havalimanına" → yer adı. Harita ek almış adı da bulur, kesme işaretlisi tam ayrılır."""
    x = re.sub(r"['’](?:y?[ae]|n[ae]|d[ae]n|t[ae]n|d[ae]|t[ae])\b", "", x.strip())
    s = sade(x)
    if s not in IL:
        for e in ("ya", "ye", "a", "e"):
            if s.endswith(e) and s[:-len(e)] in IL:
                return x[:-len(e)]
    return x


def niyet_bul(ham):
    """(kod, iş) ya da None. Hiçbir şey çalıştırmaz: sınanabilsin diye ayrı."""
    s = sade(ham)
    s = re.sub(r"^(hey |selam |ya |yahu |bi |lutfen )*(yalin|yilin)\b[ ,]*|\b(lutfen|bana|benim icin|bi zahmet|hadi|artik|ya)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" .,")
    if not s:
        return "yardim", yardim
    n = sayilari_yaz(s)
    ham_ = re.sub(r"(?i)^\s*(hey\s+)?yalın\b[\s,]*", "", ham).strip()
    if re.match(r"(bir )?not (al|et)\b|sunu yaz\b", s):
        return "not", lambda: not_al(ham_)
    if kok_var("hatirlat|alarm kur|haber ver|=uyar|uyandir", s):
        return "hatirlat", lambda: hatirlat(n, ham_)
    h = hesapla(s)
    if h is not None:
        return "hesap", lambda: Yanit(sayi(h) if h != float("inf") else "Sıfıra bölünmez.")
    m = re.search(r"(?:google da |internette |webde |internetten )(.+?) (?:ara|arat|arastir|bul)\w*$|^(?:google da |internette |webde |internetten )?(?:ara|arat)\s+(.+)$", s)
    if m:
        ne = kes(ham_, m[1] or m[2])
        return "web", lambda: webde_ara(ne)
    m = (re.search(r"^(?:(.+?)(?:dan|den|tan|ten) )?(.+?) (?:nasil (?:giderim|gidilir|gidebilirim|gidecegim|varirim|ulasirim)|yol tarifi\w*(?: ver| goster| al)?|icin yol tarifi\w*(?: ver| goster)?|kac (?:km|kilometre)\w*|kac saat(?: surer)?|git(?:mek)? istiyorum|yolunu (?:goster|tarif et))$", re.sub(r"\b(arabayla|yuruyerek|otobusle|metroyla|toplu tasimayla|acaba|ne kadar surer|ben)\b ?", "", s))
         or re.search(r"^(?:beni )?()(.+?) (?:gotur)$", s))
    if m and not kok_var("site|sayfa|ayar|klasor|=moda|=mod|menu", m[2]):
        a = kes(ham_, m[1]) if m[1] else ""
        b = yer_adi(kes(ham_, m[2]))
        return "yol", lambda: yol(b, yer_adi(a), s)
    m = re.search(r"^(.+?)(?: (?:adli|isimli))? (?:dosya|belge|klasor|foto|resm|resim)\w* (?:bul|ara|nerede|nerde)\w*$|^(.+?) (?:nerede|nerde|bul|bulsana)$", s)
    if m and not kok_var("ayar|=saat|kaydet|indir|=fotograflarim|=resimlerim|=fotolarim|=belgelerim|=dosyalarim", s):
        ne = kes(ham_, m[1] or m[2])
        return "dosya", lambda: dosya_bul(ne)
    m = re.search(r"ses\w* (?:seviyesini |duzeyini )?(?:yuzde |%)?(\d+)\s*\w* ?(?:yap|getir|ayarla|olsun|cikar|indir)?$", n)
    if m:
        return "ses-yuzde", lambda: ses_yuzde(int(m[1]))
    if kok_var("bilgisayar|=pc|sistem", s) and kok_var("=kapat|=kapansin|=kapa", s) and kok_var("sonra|dakika|=dk|=saat", n):
        return "kapat-sonra", lambda: kapat_sonra(n)
    if re.fullmatch(r"(?:bugun |yarin )?hava (?:durumu|nasil)\w*(?: nasil| ne)?|.*\b(dolar|euro|altin|bitcoin|sterlin)\w*\b.*\b(kac|ne kadar)\b.*|.*\bmac\w* (kac|ne zaman).*", s):
        return "canli", lambda: canli_bilgi(ham_)
    m = re.fullmatch(r"(.+?)(?:'|\s)?(?:yi|yu|i|u|a|e|ya|ye)?(?: (?:sitesini|sitesi))? (?:ac|agac|sac|gir|acar misin|acsana)", s)
    if m and m[1].strip() in SITE and not uygulama_bul(m[1].strip()):
        return "site", lambda: site_ac(m[1].strip())
    if re.fullmatch(r"(?:(?:internet|web) )?(?:tarayici|internet|browser)(?:yi|i|e|ye|'i|'e)? (?:ac|gir|baslat|acsana|acar misin|agac|sac)", s):
        return "tarayici", lambda: Yanit("Yalın Tarayıcı açılıyor.") if ac("yalin-tarayici") else Yanit("Açılamadı.")
    if re.search(r"\b(php|phpmyadmin|xampp|laragon|wamp|mysql|mariadb|sql server|mssql|ssms|management studio|visual studio)\w*\b.*\b(kur|ac|yukle|indir|baslat|calistir|lazim|istiyorum)\w*$", s) and not uygulama_bul(re.sub(r" \w+$", "", s)):
        return "gelistirici", lambda: Yanit("Yalın Geliştirici açılıyor: PHP, veritabanı, SQL Server ve kod araçları orada tek düğmeyle kurulur.") if ac("yalin-gelistirici") else Yanit("Açılamadı.")
    if s in ("kapat", "kapa", "ac", "bagla", "sil", "kur"):
        return "eksik", lambda: Yanit({"kapat": "Neyi kapatayım?", "kapa": "Neyi kapatayım?", "ac": "Neyi açayım?", "bagla": "Neyi bağlayayım?", "sil": "Neyi sileyim?", "kur": "Ne kurayım?"}[s] + " Biraz daha uzun söyle.",
                                      [("Bilgisayarı kapat", onay("Bilgisayar kapatılsın mı? Açık belgelerini kaydet.", "Kapat", "systemctl", "poweroff")), ("Sesi kapat", ses_ayarla("sus"))] if s[:3] == "kap" else [])
    nasil = kok_var("=nasil|=nasi|=nerden|=nereden|=nereye|istiyorum|lazim|=neden|=niye", s)
    if not nasil:
        for kod, g, d, is_ in N:
            if uyar(g, d, s):
                return kod, is_
    else:
        for kod, g, d, is_ in N:  # "sesim neden çıkmıyor", "bilgisayar neden yavaş"
            if kod.endswith("-yok") or kod in ("yavas", "guncelle"):
                if uyar(g, d, s):
                    return kod, is_
    m = re.fullmatch(r"(.+?)(?: (?:uygulamasini|programini|uygulamasi|oyununu|sayfasini))? (kur|yukle|indir|kursana|kurar misin|yukler misin|indirir misin)", s)
    if m and m[1] not in ("uygulama", "program", "oyun", "yazici", "bir uygulama", "bir program"):
        ne = m[1]
        return "kur-uygulama", lambda: uygulama_kur(ne)
    m = re.fullmatch(r"(.+?)(?: (?:uygulamasini|programini|oyununu))? (?:kaldir|sil|kaldirsana)", s)
    if m and (uygulama_bul(m[1]) or katalogda(m[1])):
        ad = m[1]
        return "kaldir-uygulama", lambda: Yanit("Uygulama sayfasında Kaldır'a bas.", [("Kurulu uygulamalar", ["yazilim-merkezi", "--kurulu"]), ("Uygulamayı ara", ["yazilim-merkezi", f"--ara={(uygulama_bul(ad) or (ad,))[0]}"])])
    m = re.fullmatch(r"(.+?)(?: (?:uygulamasini|programini|uygulamasi))? (ac|acar misin|acsana|baslat|calistir|agac|sac|acilsin|acabilir misin)|ac (.+)", s)
    if m and not nasil:
        ne = m[1] or m[3]
        for kod, g, metin, dug in K:  # "yazıcıları aç", "duvar kağıtlarını aç"
            if dug and uyar(g[:1], "", ne) and not uygulama_bul(ne):
                return "ac-ayar", lambda dug=dug: Yanit(f"{dug[0][0]} açılıyor.") if ac(*dug[0][1]) else Yanit("Açılamadı.")
        if kok_var("gizli dosya|yeni kullanici", ne):
            return next(("nasil-" + k, lambda a=a, b=b: Yanit(a, list(b))) for k, g, a, b in K if uyar(g, "", ne))
        return "ac-uygulama", lambda: uygulama_ac(ne) or Yanit(f"“{ne}” diye bir uygulama bulamadım.", [("Yazılım Merkezi'nde ara", ["yazilim-merkezi", f"--ara={ne}"])], iyi=False)
    for kod, g, metin, dug in K:
        if uyar(g, "", s):
            return "nasil-" + kod, lambda metin=metin, dug=dug: Yanit(metin, list(dug))
    if len(s.split()) <= 3 and uygulama_bul(s):
        return "ac-uygulama", lambda: uygulama_ac(s)
    return None


def kes(ham, parca):
    """Sadeleştirilmiş parçanın ham metindeki Türkçe karşılığı."""
    n = len(parca.split())
    c = re.sub(r"[?!.]+$", "", ham).split()
    for i in range(len(c)):
        for j in range(i + 1, min(len(c), i + n + 2) + 1):
            if sade(" ".join(c[i:j])) == parca:
                return " ".join(c[i:j])
    for i in range(len(c)):  # "Ankara'ya": ek ayrılınca
        for j in range(i + 1, min(len(c), i + n) + 1):
            if sade(re.sub(r"['’]\w+$", "", " ".join(c[i:j]))) == parca:
                return re.sub(r"['’]\w+$", "", " ".join(c[i:j]))
    return parca


BASLIK = {"yazici": "Yazıcı", "tarayici": "Belge tarama", "geridon": "Sistemi eski haline döndürme", "windowstan": "Windows'tan dosya alma", "telefon": "Telefon bağlama", "exe": "Windows programları",
          "duvar": "Tema ve duvar kağıdı", "yazitipi": "Yazı boyu", "dil": "Dil ve klavye", "parola": "Parola", "yansit": "Televizyona bağlama", "cozunurluk": "Ekran ayarları", "guc": "Güç modu",
          "usb": "USB bellek", "yedek": "Yedek alma", "virus": "Güvenlik", "kisayol": "Kısayollar", "kur": "Uygulama kurma", "panel": "Menü ve panel", "bluetooth": "Bluetooth", "oyun": "Oyunlar",
          "office": "Word ve Excel dosyaları", "goruntu": "Ekran görüntüsü", "wifisifre": "Wi-Fi parolası"}


def benzer(ham):
    """Anlaşılmayan cümleye en yakın konular. Yazım hatalarını da yakalar ("yazcı")."""
    import difflib
    soz = [x for x in sade(ham).split() if len(x) > 3]
    p = []
    for kod, g, metin, dug in K:
        if kod not in BASLIK:
            continue
        kok = [k.lstrip("=") for k in "|".join(g[:1]).split("|") if " " not in k and len(k) > 3]
        b = max((difflib.SequenceMatcher(None, x[:len(k) + 1], k).ratio() for x in soz for k in kok), default=0)
        if b >= .8:
            p.append((b, BASLIK[kod], lambda metin=metin, dug=dug: Yanit(metin, list(dug))))
    return [(a, f) for _b, a, f in sorted(p, key=lambda x: -x[0])[:3]]


# --- Yol tarifi: mesafe burada hesaplanır, adım adım yol haritada açılır
IL = {"adana": (37.00, 35.32), "adiyaman": (37.76, 38.28), "afyon": (38.76, 30.54), "afyonkarahisar": (38.76, 30.54), "agri": (39.72, 43.05), "aksaray": (38.37, 34.04), "amasya": (40.65, 35.83),
      "ankara": (39.93, 32.86), "antalya": (36.90, 30.70), "ardahan": (41.11, 42.70), "artvin": (41.18, 41.82), "aydin": (37.85, 27.85), "balikesir": (39.65, 27.88), "bartin": (41.63, 32.34),
      "batman": (37.88, 41.13), "bayburt": (40.26, 40.22), "bilecik": (40.14, 29.98), "bingol": (38.88, 40.50), "bitlis": (38.40, 42.11), "bolu": (40.73, 31.61), "burdur": (37.72, 30.29),
      "bursa": (40.19, 29.06), "canakkale": (40.15, 26.41), "cankiri": (40.60, 33.61), "corum": (40.55, 34.95), "denizli": (37.78, 29.09), "diyarbakir": (37.91, 40.24), "duzce": (40.84, 31.16),
      "edirne": (41.68, 26.56), "elazig": (38.68, 39.22), "erzincan": (39.75, 39.49), "erzurum": (39.90, 41.27), "eskisehir": (39.78, 30.52), "gaziantep": (37.07, 37.38), "antep": (37.07, 37.38),
      "giresun": (40.91, 38.39), "gumushane": (40.46, 39.48), "hakkari": (37.58, 43.74), "hatay": (36.20, 36.16), "antakya": (36.20, 36.16), "igdir": (39.92, 44.04), "isparta": (37.76, 30.55),
      "istanbul": (41.01, 28.98), "izmir": (38.42, 27.14), "maras": (37.58, 36.93), "kahramanmaras": (37.58, 36.93), "karabuk": (41.20, 32.62), "karaman": (37.18, 33.22), "kars": (40.60, 43.10),
      "kastamonu": (41.38, 33.78), "kayseri": (38.72, 35.49), "kilis": (36.72, 37.12), "kirikkale": (39.85, 33.51), "kirklareli": (41.73, 27.22), "kirsehir": (39.15, 34.16), "kocaeli": (40.77, 29.94),
      "izmit": (40.77, 29.94), "konya": (37.87, 32.48), "kutahya": (39.42, 29.98), "malatya": (38.35, 38.31), "manisa": (38.61, 27.43), "mardin": (37.31, 40.74), "mersin": (36.81, 34.64),
      "mugla": (37.22, 28.36), "bodrum": (37.03, 27.43), "mus": (38.73, 41.49), "nevsehir": (38.62, 34.71), "nigde": (37.97, 34.68), "ordu": (40.98, 37.88), "osmaniye": (37.07, 36.25),
      "rize": (41.02, 40.52), "sakarya": (40.77, 30.40), "adapazari": (40.77, 30.40), "samsun": (41.29, 36.33), "sanliurfa": (37.17, 38.79), "urfa": (37.17, 38.79), "siirt": (37.93, 41.94),
      "sinop": (42.03, 35.15), "sivas": (39.75, 37.02), "sirnak": (37.52, 42.46), "tekirdag": (40.98, 27.51), "tokat": (40.31, 36.55), "trabzon": (41.00, 39.72), "tunceli": (39.11, 39.55),
      "usak": (38.68, 29.41), "van": (38.50, 43.38), "yalova": (40.65, 29.27), "yozgat": (39.82, 34.81), "zonguldak": (41.45, 31.79)}


def il_bul(s):
    return next((IL[w] for w in sade(s).split() if w in IL), None)


def kus_ucusu(a, b):
    from math import asin, cos, radians, sin, sqrt
    x1, y1, x2, y2 = map(radians, (*a, *b))
    return 12742 * asin(sqrt(sin((x2 - x1) / 2) ** 2 + cos(x1) * cos(x2) * sin((y2 - y1) / 2) ** 2))


def harita_ac(nereye, nereden="", nasil=""):
    from urllib.parse import quote_plus
    y = "https://www.google.com/maps/dir/?api=1&destination=" + quote_plus(nereye)
    if nereden:
        y += "&origin=" + quote_plus(nereden)
    if nasil:
        y += "&travelmode=" + nasil
    return None if ac("xdg-open", y) else Yanit("Tarayıcı açılamadı.")


def yol(nereye, nereden, s):
    """Ev ve iş hatırlanan adreslerden çözülür. Haritaya gitmeden önce ilk seferde sorulur."""
    h = ogren.oku()
    for ad, k in (("ev", r"^(eve|evim|evime|ev|evimize)$"), ("is", r"^(ise|is|isime|isyerine|is yerine|ofise|ofis)$")):
        if re.match(k, sade(nereye)):
            if not h[ad]:
                return Yanit(f"{'Evinin' if ad == 'ev' else 'İşinin'} nerede olduğunu bilmiyorum. “{'Evim Kadıköy Moda' if ad == 'ev' else 'İşim Levent'}'de” gibi söyle, aklımda tutayım.")
            nereye = h[ad]
        if nereden and re.match({"ev": r"^(evden|evimden|ev|evim)$", "is": r"^(isten|is|isyerinden|ofisten)$"}[ad], sade(nereden)) and h[ad]:
            nereden = h[ad]
    nasil = "walking" if kok_var("yuruyerek|yurume|yaya", s) else "transit" if kok_var("otobus|metro|toplu tasima|vapur|tramvay|marmaray", s) else ""
    a, b = il_bul(nereden or h["ev"]), il_bul(nereye)
    m = ""
    if a and b and a != b and not nasil:
        km = kus_ucusu(a, b) * 1.28  # Karayolu kuş uçuşundan ortalama bu kadar uzun
        sa = km / 82
        m = f"{nereye} {'buradan' if not nereden else nereden + ' tarafından'} kabaca {int(round(km, -1))} km, arabayla {'yaklaşık ' + str(round(sa)) if sa >= 1.5 else '1-1,5'} saat. "
    if not h["harita"]:
        def izin():
            ogren.sabitle(harita=True)
            return harita_ac(nereye, nereden, nasil) or Yanit("Haritada açtım.")
        return Yanit(m + "Yol tarifini Google Haritalar'da açacağım, gideceğin yer Google'a gider. Açayım mı?", [("Haritada aç", izin)])
    harita_ac(nereye, nereden, nasil)
    return Yanit(m + f"{nereye} için yol tarifi haritada açılıyor. Konum izni isterse izin ver, tam yerinden başlasın.")


# --- Öğrenme
SON = {"kacan": None, "yapilan": None}  # Anlaşılmayan son cümle ve yapılan son iş


def temiz(ham):
    s = sade(ham)
    s = re.sub(r"^(hey |selam |ya )*(yalin|yilin)\b[ ,]*|\b(lutfen|bi zahmet|hadi)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip(" .,")


def parcala(ham):
    return [x.strip(" ,.") for x in re.split(r"(?i)\s*,\s*|\s+(?:ve|sonra da|sonra|ardından)\s+", ham) if x.strip(" ,.")]


def ogrenme(ham):
    """Öğretme, hatırlama ve unutma cümleleri. (kod, iş) ya da None."""
    h = re.sub(r"(?i)^\s*(hey\s+)?yalın\b[\s,]*", "", ham).strip().replace("“", '"').replace("”", '"')
    s = temiz(ham)
    m = re.match(r"(?i)^(?:ben(?: sana)? )?(.+?)\s+(?:deyince|dediğimde|dediğim zaman|dersem|diyince|desem)\s*,?\s+(.+)$", h)
    if m:
        kalip, isler = m[1].strip('" '), parcala(m[2].strip('" .'))
        return "ogret", lambda: ogret(temiz(kalip), isler, kalip)
    m = re.match(r"(?i)^(?:bunu |şunu )?(?:unutma|aklında tut|aklında olsun|hatırında olsun)\s*[:,]?\s+(.+)$", h) or re.match(r"(?i)^(.+?)\s*,?\s+(?:bunu |şunu )?(?:unutma|aklında tut|aklında olsun)$", h)
    if m:
        return "akilda", lambda: akilda(m[1].strip('" .,'))
    m = re.match(r"(?i)^(?:benim )?(?:adım|ismim)\s+(?!ne\b)([\wçğıöşüÇĞİÖŞÜ]+(?: [\wçğıöşüÇĞİÖŞÜ]+)?)$", h) or re.match(r"(?i)^bana\s+([\wçğıöşüÇĞİÖŞÜ]+)\s+de$", h)
    if m:
        ad = m[1][0].replace("i", "İ").upper() + m[1][1:]
        return "ad", lambda: ogren.sabitle(ad=ad) or Yanit(f"Memnun oldum {ad}! Aklımda.")
    if re.fullmatch(r"(benim )?(adim|ismim) ne(ydi)?|ben kimim", s):
        return "ad", lambda: Yanit(f"Adın {ogren.oku()['ad']}." if ogren.oku()["ad"] else "Henüz söylemedin. “Adım Ayşe” gibi söyle, aklımda tutayım.")
    m = re.match(r"(?i)^(evim|işim|iş yerim|ofisim)\s*[:,]?\s+(.{3,80})$", h)
    if m and not re.search(r"(?i)\b(var|yok|çok|bitti|zor)\b|nerede|\?", m[2]):
        k, y = ("ev" if m[1].lower() == "evim" else "is"), re.sub(r"['’]?(?:de|da|te|ta)$", "", m[2].strip(" ."))
        return "adres", lambda: ogren.sabitle(**{k: y}) or Yanit(f"Tamam, {'evin' if k == 'ev' else 'işin'}: {y}. Artık “{'eve' if k == 'ev' else 'işe'} nasıl giderim” diyebilirsin.")
    if re.fullmatch(r"(ne|neler|neleri) (ogrendin|biliyorsun hakkimda|hatirliyorsun|aklinda)( benden| hakkimda)?|(benim )?hakkimda ne(ler)? biliyorsun|hafizani goster", s):
        return "ne-ogrendin", ne_ogrendin
    if re.fullmatch(r"(her seyi|hepsini|ogrendiklerini|ogrendigin her seyi|hafizani) (unut|sil|temizle)", s):
        return "unut", lambda: Yanit("Öğrendiğim her şeyi sileyim mi? Geri gelmez.", [("Hepsini unut", lambda: ogren.unut("", sade) and Yanit("Sildim, sıfırdan başlıyoruz."))])
    m = re.fullmatch(r"(.+?)(?: demistim| yazmistim)?(?: bilgisini| komutunu| cumlesini|yi|i|u)? (?:unut|unutabilirsin)", s)
    if m:
        def is_():
            x = ogren.unut(m[1], sade)
            return Yanit("Unuttum: " + ", ".join(f"“{a}”" for a in x[:5]) + "." if x else "Aklımda öyle bir şey yoktu.")
        return "unut", is_
    if re.fullmatch(r"(yanlis|yanlis anladin|onu demedim|oyle demedim|bunu demedim|onu istemedim|hayir onu demedim)", s):
        def is_():
            if not SON["yapilan"]:
                return Yanit("Tamam. Ne istediğini başka türlü söyle.")
            SON["kacan"] = (temiz(SON["yapilan"]), time.time(), SON["yapilan"])
            return Yanit(f"Kusura bakma. “{SON['yapilan']}” derken ne istemiştin? Bildiğim bir cümleyle söyle, öğreneyim.")
        return "duzelt", is_
    return None


def ogret(kalip, isler, yazi):
    if not kalip or len(kalip) > 60:
        return Yanit("Biraz daha kısa bir cümle seç, örneğin “çalışma modu deyince Writer'ı aç”.", iyi=False)
    if ogren.gizli(kalip + " " + " ".join(map(sade, isler))):
        return Yanit("Parola gibi gizli şeyleri aklımda tutmam.", iyi=False)
    tamam = []
    for x in isler[:6]:
        a = next((y for y in (x, re.sub(r"(?i)\s+(yap|olsun)$", "", x)) if (n := niyet_bul(y)) and n[0] not in ("eksik",)), None)
        if not a:
            return Yanit(f"“{x}” kısmını yapmayı bilmiyorum, o yüzden öğrenemedim. Tek başına söyleyince yapabildiğim işlerden seç.", iyi=False)
        tamam.append(a)
    ogren.ogret(kalip, tamam, yazi)
    return Yanit(f"Öğrendim! Artık “{yazi}” dediğinde: " + ", ".join(tamam) + ".", [("Şimdi dene", lambda: coz(kalip))])


def akilda(m):
    if ogren.gizli(sade(m)):
        return Yanit("Parola, kart ya da kimlik numarası gibi şeyleri aklımda tutmam: hafızam şifreli değil. Onlar için bir parola yöneticisi kullan.", iyi=False)
    ogren.bilgi_ekle(m)
    return Yanit(f"Aklımda: “{m}”.")


def ne_ogrendin():
    v = ogren.oku()
    l = ([f"Adın {v['ad']}"] if v["ad"] else []) + ([f"Evin: {v['ev']}"] if v["ev"] else []) + ([f"İşin: {v['is']}"] if v["is"] else [])
    l += [f"“{k['yazi']}” deyince: {', '.join(k['is'])}" for k in list(v["kalip"].values())[-12:]] + [f"Aklımda: {m}" for m, _z in v["bilgi"][-12:]]
    s = ogren.sik(3)
    if s:
        l.append("En çok istediklerin: " + ", ".join(s))
    if not l:
        return Yanit("Henüz bir şey öğretmedin. Şunları dene:\n• “Çalışma modu deyince Writer'ı aç ve sesi kıs”\n• “Unutma, araba 3. katta”\n• “Adım Ayşe”")
    return Yanit("Senden öğrendiklerim, sadece bu bilgisayarda duruyor:\n• " + "\n• ".join(l) + "\n\nSilmek için “araba bilgisini unut” gibi söyle.", [("Hepsini unut", lambda: ogren.unut("", sade) and Yanit("Sildim, sıfırdan başlıyoruz."))])


def coz(ham, ic=False):
    """Cümleyi yapar: önce öğrendiklerine, sonra bildiklerine bakar."""
    ham = ham.strip()[:300]
    s = temiz(ham)
    if not ic:
        o = ogrenme(ham)
        if o:
            r = o[1]()
            r.niyet = o[0]
            return [r]
        k = ogren.kalip_bul(s)
        if k:
            ogren.say(s)
            return [y for x in k for y in coz(x, True)]
        n = niyet_bul(ham)
        if n is None or n[0] in ("dosya", "canli", "ac-uygulama"):
            b = ogren.bilgi_bul(s)
            if b:
                return [Yanit(f"“{b[0]}” demiştin ({time.strftime('%d.%m.%Y', time.localtime(b[1]))}).", niyet="akilda")]
    y = coz_ic(ham)
    if ic:
        return y
    if y and all(x.iyi for x in y):
        kod = y[0].niyet
        if kod not in ("not", "web", "hesap", "canli", "dosya", "hatirlat", "eksik", "yol", "selam", "tesekkur", "yardim"):
            ogren.say(s)
        SON["yapilan"] = re.sub(r"(?i)^\s*(hey\s+)?yalın\b[\s,]*", "", ham)
        kacan, SON["kacan"] = SON["kacan"], None
        if kacan and time.time() - kacan[1] < 90 and kacan[0] != s and kod not in ("selam", "tesekkur", "yardim", "eksik", "canli"):
            y.append(Yanit(f"Bir dahaki sefere “{kacan[2]}” deyince de bunu yapayım mı?", [("Evet, öğren", lambda: ogren.ogret(kacan[0], [ham], kacan[2]) or Yanit("Öğrendim, bir daha sormam."))]))
    elif s and not sohbet.kurulu():
        SON["kacan"] = (s, time.time(), ham)
    return y


SOHBET_KUR = Yanit("", niyet="sohbet-kur")  # Pencere bunu görünce modeli indirir


def sohbet_sil():
    import os
    if not os.path.exists(sohbet.MODEL):
        return Yanit("Sohbet zaten kurulu değil.")
    return Yanit("Sohbet modelini sileyim mi? 3 GB yer açılır, komutlar çalışmaya devam eder.", [("Sil", lambda: os.remove(sohbet.MODEL) or Yanit("Sildim. İstersen “sohbeti kur” diyerek yeniden indirebilirsin."))])


def coz_ic(ham):
    """Cümleyi yapar. "sesi kıs ve ekranı kilitle" gibi iki işi de sırayla."""
    ham = ham.strip()[:300]
    p = [x for x in re.split(r"(?i)\s+(?:ve|sonra da|ardından)\s+", ham) if x.strip()]
    s = [niyet_bul(x) for x in p] if 1 < len(p) <= 3 and not re.match(r"(?i)\s*(yalın\s+)?(not|şunu)\b", ham) else []
    if not s or not all(s):
        s = [niyet_bul(ham)]
    if s == [None]:
        yakin = benzer(ham)
        if yakin:
            return [Yanit("Tam anlayamadım. Bunlardan biri mi?", yakin + [("İnternette ara", lambda: webde_ara(ham))], iyi=False, niyet="yakin")]
        a = re.sub(r"(?i)^\s*(hey\s+)?yalın\b[\s,]*", "", ham)
        return [Yanit("Bunu henüz bilmiyorum. İstersen internette arayayım.", [("İnternette ara", lambda: webde_ara(a)), ("Neler yapabilirsin?", yardim)] + ([] if sohbet.kurulu() else [("Sohbeti kur", lambda: SOHBET_KUR)]), iyi=False, niyet="bilinmiyor")]
    y = []
    for kod, is_ in s:
        try:
            r = is_()
        except Exception as h:
            r = Yanit(f"Yapamadım ({type(h).__name__}).", iyi=False)
        r.niyet = r.niyet or kod
        y.append(r)
    return y


def yap(is_):
    """Düğmeye basılınca."""
    if callable(is_):
        return is_()
    return None if ac(*is_) else Yanit(f"{shlex.join(is_)} açılamadı.")
