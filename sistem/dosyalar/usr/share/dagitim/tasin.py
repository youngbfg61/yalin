"""Windows'tan Taşın'ın işi: Windows diskini bulur, kişisel dosyaları kopyalar, yer imlerini çevirir. Windows'a yazmaz."""
import html
import json
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile

ORTAM = {**os.environ, "LC_ALL": "C.UTF-8"}
# (kod, XDG adı, yedek ad, Windows'taki klasörler)
KLASORLER = (
    ("masaustu", "DESKTOP", "Masaüstü", ("Desktop", "OneDrive/Desktop", "OneDrive/Masaüstü")),
    ("belgeler", "DOCUMENTS", "Belgeler", ("Documents", "OneDrive/Documents", "OneDrive/Belgeler")),
    ("resimler", "PICTURES", "Resimler", ("Pictures", "OneDrive/Pictures", "OneDrive/Resimler")),
    ("muzik", "MUSIC", "Müzik", ("Music",)),
    ("videolar", "VIDEOS", "Videolar", ("Videos",)),
    ("indirilenler", "DOWNLOAD", "İndirilenler", ("Downloads",)),
)
ATLA = re.compile(r"^(desktop\.ini|thumbs\.db|~\$.*|ntuser\..*|.*\.lnk|My (Music|Pictures|Videos))$", re.I)
# Windows programı → (Yalın'daki karşılığı, Yazılım Merkezi kimliği ya da "" hazır geliyorsa)
KARSILIK = (
    (r"microsoft office|office16|winword", "Microsoft Office", "LibreOffice (kurulu geliyor)", ""),
    (r"google/chrome", "Google Chrome", "Google Chrome", "com.google.Chrome"),
    (r"spotify", "Spotify", "Spotify", "com.spotify.Client"),
    (r"discord", "Discord", "Discord", "com.discordapp.Discord"),
    (r"^steam$", "Steam", "Steam", "com.valvesoftware.Steam"),
    (r"epic games", "Epic Games", "Heroic", "com.heroicgameslauncher.hgl"),
    (r"videolan", "VLC", "VLC", "org.videolan.VLC"),
    (r"^zoom$", "Zoom", "Zoom", "us.zoom.Zoom"),
    (r"whatsapp", "WhatsApp", "ZapZap ya da web.whatsapp.com", "com.rtosta.zapzap"),
    (r"telegram", "Telegram", "Telegram", "org.telegram.desktop"),
    (r"adobe photoshop", "Photoshop", "GIMP", "org.gimp.GIMP"),
    (r"adobe premiere|filmora", "Video düzenleme", "Kdenlive", "org.kde.kdenlive"),
    (r"adobe illustrator|corel", "Çizim", "Inkscape", "org.inkscape.Inkscape"),
    (r"obs-studio", "OBS Studio", "OBS Studio", "com.obsproject.Studio"),
    (r"audacity", "Audacity", "Audacity", "org.audacityteam.Audacity"),
    (r"microsoft vs code", "VS Code", "VS Code", "com.visualstudio.code"),
    (r"teamviewer|anydesk", "Uzaktan destek", "AnyDesk", "com.anydesk.Anydesk"),
    (r"qbittorrent|utorrent", "Torrent", "qBittorrent", "org.qbittorrent.qBittorrent"),
    (r"winrar|7-zip", "WinRAR / 7-Zip", "Arşivleyici (kurulu geliyor)", ""),
    (r"acrobat|reader dc", "Adobe Reader", "Atril (kurulu geliyor)", ""),
    (r"autocad", "AutoCAD", "FreeCAD ya da LibreCAD, DWG desteği sınırlı", "org.freecad.FreeCAD"),
)


def bolumler():
    """[(aygıt, etiket, boyut, durum)]: NTFS bölümleri. durum: bagli yol, "" bağlı değil, "bitlocker" şifreli."""
    s = subprocess.run(["lsblk", "-J", "-b", "-o", "PATH,FSTYPE,LABEL,SIZE,MOUNTPOINT,TYPE"], capture_output=True, text=True, env=ORTAM).stdout
    cikti = []

    def gez(l):
        for x in l:
            f = (x.get("fstype") or "").lower()
            if f in ("ntfs", "ntfs3") and int(x["size"]) > 200e6:
                cikti.append((x["path"], x.get("label") or "", int(x["size"]), x.get("mountpoint") or ""))
            elif f == "bitlocker":
                cikti.append((x["path"], x.get("label") or "", int(x["size"]), "bitlocker"))
            gez(x.get("children") or [])
    try:
        gez(json.loads(s)["blockdevices"])
    except (ValueError, KeyError):
        pass
    return cikti


def bagla(aygit):
    """Salt okunur bağlar, yolunu döner. Hata: RuntimeError."""
    r = subprocess.run(["udisksctl", "mount", "-b", aygit, "-o", "ro"], capture_output=True, text=True, env=ORTAM)
    m = re.search(r" at (/.+?)\.?\s*$", r.stdout)
    if m:
        return m[1]
    m = re.search(r"already mounted at [`']?(/[^'\n]+?)['.]", r.stderr)
    if m:
        return m[1]
    raise RuntimeError(r.stderr.strip()[-200:])


def coz(aygit):
    subprocess.run(["udisksctl", "unmount", "-b", aygit], capture_output=True, env=ORTAM)


def bul(kok, *parca):
    """Büyük/küçük harfe bakmadan yol bulur."""
    for p in "/".join(parca).split("/"):
        try:
            kok = os.path.join(kok, next(x for x in os.listdir(kok) if x.lower() == p.lower()))
        except (StopIteration, OSError):
            return ""
    return kok


def kullanicilar(kok):
    u = bul(kok, "Users")
    if not u:
        return []
    return [os.path.join(u, x) for x in sorted(os.listdir(u)) if x.lower() not in ("public", "default", "default user", "all users", "defaultapppool", "wdagutilityaccount")
            and os.path.isdir(os.path.join(u, x)) and not os.path.islink(os.path.join(u, x)) and (bul(os.path.join(u, x), "NTUSER.DAT") or bul(os.path.join(u, x), "Desktop"))]


def dosyalar(ev, kod):
    """(kaynak, göreli ad) üretir."""
    for w in next(k[3] for k in KLASORLER if k[0] == kod):
        k = bul(ev, w)
        if not k or os.path.islink(k):
            continue
        for d, alt, dos in os.walk(k):
            alt[:] = [a for a in alt if not os.path.islink(os.path.join(d, a)) and not ATLA.match(a) and not a.startswith("$")]
            for x in dos:
                y = os.path.join(d, x)
                if not ATLA.match(x) and not os.path.islink(y):
                    yield y, os.path.relpath(y, k)


def olc(ev, kod):
    n = b = 0
    for y, _g in dosyalar(ev, kod):
        try:
            b += os.path.getsize(y)
            n += 1
        except OSError:
            pass
    return n, b


def hedef(kod):
    _k, xdg, yedek, _w = next(k for k in KLASORLER if k[0] == kod)
    ev = os.path.expanduser("~")
    y = subprocess.run(["xdg-user-dir", xdg], capture_output=True, text=True).stdout.strip()
    y = y if y and y.rstrip("/") != ev else os.path.join(ev, yedek)
    return y if kod == "masaustu" else os.path.join(y, "Windows'tan")


def kopyala(ev, kodlar, ilerle, dur):
    """Dosyaları kopyalar. ilerle(bayt, ad). Dönüş: (kopyalanan, zaten olan, [okunamayan])"""
    yeni = ayni = 0
    olmayan = []
    for kod in kodlar:
        h = hedef(kod) if kod != "masaustu" else os.path.join(hedef(kod), "Windows masaüstü")
        for y, g in dosyalar(ev, kod):
            if dur():
                return yeni, ayni, olmayan
            v = os.path.join(h, g)
            try:
                s = os.stat(y)
                a, u = os.path.splitext(v)
                i, var = 1, False
                while os.path.exists(v) and not var:  # Aynısı varsa atla, farklıysa yeni adla koy
                    e = os.stat(v)
                    var = e.st_size == s.st_size and abs(e.st_mtime - s.st_mtime) < 3
                    if not var:
                        v = f"{a} (Windows{'' if i == 1 else f' {i}'}){u}"
                        i += 1
                if var:
                    ayni += 1
                    ilerle(s.st_size, g)
                    continue
                os.makedirs(os.path.dirname(v), exist_ok=True)
                with open(y, "rb") as a, open(v + ".tasiniyor", "wb") as b:
                    while True:
                        p = a.read(4 << 20)
                        if not p:
                            break
                        if dur():
                            break
                        b.write(p)
                        ilerle(len(p), g)
                if dur():
                    os.remove(v + ".tasiniyor")
                    return yeni, ayni, olmayan
                os.replace(v + ".tasiniyor", v)
                os.utime(v, (s.st_atime, s.st_mtime))
                yeni += 1
            except OSError as x:
                if x.errno == 28:
                    raise
                olmayan.append(g)
                if os.path.exists(v + ".tasiniyor"):
                    os.remove(v + ".tasiniyor")
    return yeni, ayni, olmayan


# --- Yer imleri
CHROMIUM = (("Chrome", "Google/Chrome"), ("Edge", "Microsoft/Edge"), ("Brave", "BraveSoftware/Brave-Browser"), ("Yandex", "Yandex/YandexBrowser"), ("Opera", ""))


def yer_imleri(ev):
    """{tarayıcı: [(başlık, adres ya da [alt])]}"""
    s = {}
    for ad, yol in CHROMIUM:
        k = bul(ev, "AppData/Local/" + yol + "/User Data") if yol else ""
        adaylar = [os.path.join(k, x, "Bookmarks") for x in sorted(os.listdir(k)) if x == "Default" or x.startswith("Profile ")] if k else []
        if ad == "Opera":
            adaylar = [bul(ev, "AppData/Roaming/Opera Software/Opera Stable/Bookmarks"), bul(ev, "AppData/Roaming/Opera Software/Opera Stable/Default/Bookmarks")]
        for a in adaylar:
            if a and os.path.isfile(a):
                try:
                    with open(a, encoding="utf-8") as f:
                        kokler = json.load(f)["roots"]
                except (OSError, ValueError, KeyError):
                    continue

                def cevir(l):
                    return [(x.get("name", ""), cevir(x.get("children", [])) if x.get("type") == "folder" else x.get("url", "")) for x in l]
                l = [y for x in kokler.values() if isinstance(x, dict) for y in cevir(x.get("children", []))]
                if l:
                    s.setdefault(ad, []).extend(l)
    p = bul(ev, "AppData/Roaming/Mozilla/Firefox/Profiles")
    for x in sorted(os.listdir(p)) if p else []:
        y = os.path.join(p, x, "places.sqlite")
        if os.path.isfile(y):
            l = firefox_oku(y)
            if l:
                s.setdefault("Firefox", []).extend(l)
    return s


def firefox_oku(yol):
    with tempfile.TemporaryDirectory() as t:
        try:
            for u in ("", "-wal"):
                if os.path.exists(yol + u):
                    shutil.copyfile(yol + u, t + "/p" + u)
            b = sqlite3.connect(t + "/p")
            r = b.execute("select b.id,b.parent,b.type,coalesce(b.title,''),coalesce(p.url,''),coalesce(b.guid,'') from moz_bookmarks b left join moz_places p on p.id=b.fk order by b.position").fetchall()
            b.close()
        except (OSError, sqlite3.Error):
            return []
    cocuk = {}
    for x in r:
        cocuk.setdefault(x[1], []).append(x)

    def cevir(i):
        return [(x[3], cevir(x[0]) if x[2] == 2 else x[4]) for x in cocuk.get(i, []) if (x[2] == 2 and cocuk.get(x[0])) or (x[2] == 1 and x[4].startswith("http"))]
    kok = {x[5]: x[0] for x in r}
    return [y for g in ("toolbar_____", "menu________", "unfiled_____", "mobile______") if g in kok for y in cevir(kok[g])]


def say(l):
    return sum(say(x[1]) if isinstance(x[1], list) else 1 for x in l)


def html_yaz(hepsi, yol):
    def yaz(l, g):
        for ad, i in l:
            if isinstance(i, list):
                yield f"{g}<DT><H3>{html.escape(ad)}</H3>\n{g}<DL><p>\n"
                yield from yaz(i, g + "    ")
                yield f"{g}</DL><p>\n"
            elif i.startswith(("http://", "https://")):
                yield f'{g}<DT><A HREF="{html.escape(i)}">{html.escape(ad or i)}</A>\n'
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        f.write('<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">\n<TITLE>Bookmarks</TITLE>\n<H1>Bookmarks</H1>\n<DL><p>\n')
        f.writelines(yaz([(f"Windows'tan ({t})", l) for t, l in hepsi.items()], "    "))
        f.write("</DL><p>\n")


def profil():
    """Yalın'daki Firefox profili (profiles.ini'nin seçili olanı) ya da "". Yeni Firefox ~/.config altını kullanır."""
    for k in (os.path.expanduser("~/.mozilla/firefox"), os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "mozilla/firefox")):
        try:
            with open(k + "/profiles.ini", encoding="utf-8") as f:
                s = f.read()
        except OSError:
            continue
        for y in re.findall(r"^Default=(.*[^\d\s].*)$", s, re.M) + re.findall(r"^Path=(.+)$", s, re.M):
            if os.path.isdir(os.path.join(k, y)):
                return os.path.join(k, y)
    return ""


def firefoxa_aktar(html_yolu):
    """Firefox'un kendi içe aktarmasını kullanır. Bu işlem eski yer imlerinin yerine geçtiği için sadece
    kullanıcının hiç yer imi yoksa yapılır. True: bir sonraki açılışta gelecek. False: dosyadan elle alınır."""
    if not subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", "firefox-esr"], capture_output=True).returncode:
        return False
    p = profil()
    if not p or not os.path.exists(p + "/prefs.js"):
        try:  # Firefox hiç açılmamış: görünmeden bir kez açıp profil oluştur
            subprocess.run(["timeout", "25", "firefox-esr", "--headless", "about:blank"], capture_output=True, timeout=40)
        except (OSError, subprocess.TimeoutExpired):
            return False
        p = profil()
    if not p or not os.path.exists(p + "/prefs.js"):
        return False
    if os.path.exists(p + "/places.sqlite") and [1 for x in duz(firefox_oku(p + "/places.sqlite")) if not re.search(r"//[^/]*(mozilla|firefox|debian)\.", x)]:
        return False
    shutil.copyfile(html_yolu, p + "/bookmarks.html")
    with open(p + "/prefs.js", "a", encoding="utf-8") as f:
        f.write('\nuser_pref("browser.places.importBookmarksHTML", true);\n')
    return True


def duz(l):
    for _ad, x in l:
        if isinstance(x, list):
            yield from duz(x)
        else:
            yield x


def programlar(kok, ev):
    """Windows'ta kurulu bilinen programlar: [(Windows'taki, Yalın'daki, kimlik)]"""
    ad = []
    for k in (bul(kok, "Program Files"), bul(kok, "Program Files (x86)"), bul(ev, "AppData/Local"), bul(ev, "AppData/Roaming"), bul(ev, "AppData/Local/Programs"), bul(ev, "AppData/Local/Packages")):
        try:
            for x in os.listdir(k) if k else []:
                ad.append(x.lower())
                if x.lower() in ("google", "adobe"):
                    ad += [f"{x}/{y}".lower() if x.lower() == "google" else y.lower() for y in os.listdir(os.path.join(k, x))]
        except OSError:
            pass
    return [(w, y, i) for r, w, y, i in KARSILIK if any(re.search(r, a) for a in ad)]
