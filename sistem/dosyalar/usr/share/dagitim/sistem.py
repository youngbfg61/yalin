"""Ağ, Bluetooth, güç, pil, ses ve parlaklık: Hızlı Ayarlar ile Ayarlar'ın ortak sistem bağlantısı."""
import glob
import html
import os
import re
import subprocess
import time

from gi.repository import Gio, GLib

from ceviri import _

NM, NMY = "org.freedesktop.NetworkManager", "/org/freedesktop/NetworkManager"
OZ = "org.freedesktop.DBus.Properties"


def komut(*k, sure=8):
    try:
        return subprocess.run(k, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=sure, env={**os.environ, "LC_ALL": "C.UTF-8"}).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


# --- Sistem servisleri. Hepsi ayrı parçacıkta çağrılır

class Sistem:
    def __init__(self):
        self.s = Gio.bus_get_sync(Gio.BusType.SYSTEM)
        self.o = Gio.bus_get_sync(Gio.BusType.SESSION)

    def cagir(self, ad, yol, arayuz, ne, v=None, hat=None, sure=4000):
        return (hat or self.s).call_sync(ad, yol, arayuz, ne, v, None, Gio.DBusCallFlags.NONE, sure, None).unpack()

    def nesneler(self, ad, yol):
        return self.cagir(ad, yol, "org.freedesktop.DBus.ObjectManager", "GetManagedObjects")[0]

    def yaz(self, ad, yol, arayuz, oz, v):
        self.cagir(ad, yol, OZ, "Set", GLib.Variant("(ssv)", (arayuz, oz, v)))

    # Ağ
    def ag(self):
        d = {"var": False, "kart": "", "acik": False, "ad": "", "guc": 0, "kablo": False, "aglar": [], "baglaniyor": False, "kilit": False}
        try:
            n = self.nesneler(NM, "/org/freedesktop")
        except GLib.Error:
            return d
        d["acik"] = n.get(NMY, {}).get(NM, {}).get("WirelessEnabled", False)
        d["kilit"] = not n.get(NMY, {}).get(NM, {}).get("WirelessHardwareEnabled", True)
        for yol, a in n.items():
            g = a.get(NM + ".Device")
            if not g:
                continue
            if g.get("DeviceType") == 1 and g.get("State") == 100:
                d["kablo"] = True
            w = a.get(NM + ".Device.Wireless")
            if not w or d["var"] and g.get("State") != 100:
                continue
            d.update(var=True, kart=yol, baglaniyor=40 <= g.get("State", 0) < 100)
            en = {}
            for y in w.get("AccessPoints", []):
                e = n.get(y, {}).get(NM + ".AccessPoint", {})
                ad = bytes(e.get("Ssid", [])).decode("utf-8", "replace").strip("\0 ")
                if not ad:
                    continue
                gv = e.get("RsnFlags", 0) | e.get("WpaFlags", 0)
                bagli = y == w.get("ActiveAccessPoint") and g.get("State", 0) >= 40
                k = {"ad": ad, "ham": bytes(e["Ssid"]), "guc": e.get("Strength", 0), "yol": y, "bagli": bagli, "kurum": bool(gv & 0x200), "parolali": bool(gv & ~0x1800) or bool(e.get("Flags", 0) & 1 and not gv)}
                if ad not in en or bagli or k["guc"] > en[ad]["guc"] and not en[ad]["bagli"]:
                    en[ad] = k
            d["aglar"] = sorted(en.values(), key=lambda k: (not k["bagli"], -k["guc"]))
            b = next((k for k in d["aglar"] if k["bagli"]), None)
            d["ad"], d["guc"] = (b["ad"], b["guc"]) if b else ("", 0)
        return d

    def kayitli(self):
        """Parolası bilinen Wi-Fi ağları: {ham ad: kayıt yolu}"""
        k = {}
        try:
            for y in self.cagir(NM, NMY + "/Settings", NM + ".Settings", "ListConnections")[0]:
                a = self.cagir(NM, y, NM + ".Settings.Connection", "GetSettings")[0]
                if a.get("connection", {}).get("type") == "802-11-wireless":
                    k[bytes(a["802-11-wireless"].get("ssid", []))] = y
        except GLib.Error:
            pass
        return k

    def wifi(self, acik):
        if acik:
            komut("rfkill", "unblock", "wifi")
        self.yaz(NM, NMY, NM, "WirelessEnabled", GLib.Variant("b", acik))

    def tara(self, kart):
        try:
            self.cagir(NM, kart, NM + ".Device.Wireless", "RequestScan", GLib.Variant("(a{sv})", ({},)))
        except GLib.Error:
            pass

    def baglan(self, kart, k, parola=None):
        """Ağa bağlanır ve sonucunu bekler. Boş metin: bağlandı. Yanlış parolayla açılan kayıt silinir."""
        kayit = None if parola else self.kayitli().get(k["ham"])
        try:
            if kayit:
                aktif = self.cagir(NM, NMY, NM, "ActivateConnection", GLib.Variant("(ooo)", (kayit, kart, k["yol"])), sure=15000)[0]
                yeni = None
            else:
                a = {"connection": {"id": GLib.Variant("s", k["ad"]), "type": GLib.Variant("s", "802-11-wireless")}, "802-11-wireless": {"ssid": GLib.Variant("ay", k["ham"])}}
                if parola:
                    a["802-11-wireless-security"] = {"psk": GLib.Variant("s", parola)}
                yeni, aktif = self.cagir(NM, NMY, NM, "AddAndActivateConnection", GLib.Variant("(a{sa{sv}}oo)", (a, kart, k["yol"])), sure=15000)
        except GLib.Error as h:
            return re.sub(r"^GDBus\.Error:[^:]+: ", "", h.message)
        for _i in range(90):
            time.sleep(.5)
            try:
                d = self.cagir(NM, aktif, OZ, "Get", GLib.Variant("(ss)", (NM + ".Connection.Active", "State")))[0]
            except GLib.Error:
                d = 4  # Kayıt kapandı: bağlantı kurulamadı
            if d == 2:
                return ""
            if d == 4:
                break
        if yeni:
            try:
                self.cagir(NM, yeni, NM + ".Settings.Connection", "Delete")
            except GLib.Error:
                pass
        return _("Bağlanamadı. Parolayı kontrol edip yeniden dene.") if k["parolali"] else _("Bağlanamadı. Biraz sonra yeniden dene.")

    def kopar(self, kart):
        self.cagir(NM, kart, NM + ".Device", "Disconnect")

    # Bluetooth
    def bt(self):
        d = {"var": False, "acik": False, "ad": "", "cihaz": [], "yol": ""}
        try:
            n = self.nesneler("org.bluez", "/") if glob.glob("/sys/class/bluetooth/*") or os.environ.get("YALIN_SAHTE") else {}
        except GLib.Error:
            n = {}
        for yol, a in n.items():
            if "org.bluez.Adapter1" in a and not d["var"]:
                d.update(var=True, acik=a["org.bluez.Adapter1"].get("Powered", False), yol=yol)
            c = a.get("org.bluez.Device1")
            if c and c.get("Paired"):
                d["cihaz"].append({"ad": c.get("Alias") or c.get("Address", ""), "bagli": c.get("Connected", False), "yol": yol, "pil": a.get("org.bluez.Battery1", {}).get("Percentage")})
        d["cihaz"].sort(key=lambda c: (not c["bagli"], c["ad"].lower()))
        d["ad"] = next((c["ad"] for c in d["cihaz"] if c["bagli"]), "")
        return d

    def bt_ac(self, yol, acik):
        if acik:
            komut("rfkill", "unblock", "bluetooth")
            time.sleep(.4)
        for _i in range(6):  # Kilit açılınca kartın uyanması biraz sürer
            try:
                return self.yaz("org.bluez", yol, "org.bluez.Adapter1", "Powered", GLib.Variant("b", acik))
            except GLib.Error:
                time.sleep(.5)

    def bt_cihaz(self, c):
        self.cagir("org.bluez", c["yol"], "org.bluez.Device1", "Disconnect" if c["bagli"] else "Connect", sure=25000)

    # Güç ve pil
    GUC = (("org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles"), ("net.hadess.PowerProfiles", "/net/hadess/PowerProfiles"))

    def guc(self):
        for ad, yol in self.GUC:
            try:
                a = self.cagir(ad, yol, OZ, "GetAll", GLib.Variant("(s)", (ad,)))[0]
                return {"var": [x["Profile"] for x in a.get("Profiles", [])], "secili": a.get("ActiveProfile", ""), "kim": (ad, yol)}
            except GLib.Error:
                pass
        return {"var": [], "secili": "", "kim": None}

    def guc_sec(self, kim, mod):
        self.yaz(kim[0], kim[1], kim[0], "ActiveProfile", GLib.Variant("s", mod))

    def pil(self):
        try:
            a = self.cagir("org.freedesktop.UPower", "/org/freedesktop/UPower/devices/DisplayDevice", OZ, "GetAll", GLib.Variant("(s)", ("org.freedesktop.UPower.Device",)))[0]
        except GLib.Error:
            return {"var": False}
        return {"var": a.get("IsPresent", False) and a.get("Type") == 2, "yuzde": round(a.get("Percentage", 0)), "durum": a.get("State", 0), "bos": a.get("TimeToEmpty", 0), "dolu": a.get("TimeToFull", 0)}

    # Ses ve ışık
    def ses(self):
        s, k = komut("pactl", "get-sink-volume", "@DEFAULT_SINK@"), komut("pactl", "get-sink-mute", "@DEFAULT_SINK@")
        m = re.search(r"(\d+)%", s)
        return {"var": bool(m), "yuzde": min(100, int(m[1])) if m else 0, "sus": "yes" in k}

    def isik(self):
        for y in sorted(glob.glob("/sys/class/backlight/*")):
            try:
                with open(y + "/max_brightness", encoding="ascii") as f:
                    en = int(f.read())
                with open(y + "/brightness", encoding="ascii") as f:
                    return {"var": True, "ad": os.path.basename(y), "en": en, "yuzde": max(1, round(int(f.read()) * 100 / en))}
            except (OSError, ValueError, ZeroDivisionError):
                pass
        return {"var": False}

    def isik_yaz(self, i, yuzde):
        v = max(i["en"] // 50, i["en"] * yuzde // 100, 1)
        self.cagir("org.freedesktop.login1", "/org/freedesktop/login1/session/auto", "org.freedesktop.login1.Session", "SetBrightness", GLib.Variant("(ssu)", ("backlight", i["ad"], v)))

    # Bildirimler
    def gunluk(self, ne, v=None):
        return self.cagir("org.xfce.Notifyd", "/org/xfce/Notifyd", "org.xfce.Notifyd.Log", ne, v, self.o)

    def bildirimler(self):
        try:
            l = self.gunluk("List", GLib.Variant("(sub)", ("", 30, False)))[0]
        except GLib.Error:
            return []
        l = [{"id": x[0], "an": x[1] / 1e6, "kimlik": x[3], "uyg": x[4], "simge": x[5], "ad": x[6] or x[4], "alt": re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x[7]))).strip(), "okundu": x[10]} for x in l]
        return sorted(l, key=lambda x: -x["an"])
