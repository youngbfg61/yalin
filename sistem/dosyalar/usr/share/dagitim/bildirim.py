"""Yalın'ın bildirimleri: org.freedesktop.Notifications hizmeti, ekrandaki kartlar, ses göstergesi ve gelenlerin listesi.
Hızlı Ayarlar süreci açar. Bu süreç çökerse D-Bus bir sonraki bildirimde xfce4-notifyd'yi kendiliğinden başlatır, bildirim kaybolmaz."""
import html
import json
import os
import re
import subprocess
import sys
import time

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango  # noqa: E402

from ceviri import _  # noqa: E402
from panel import Ikon, dugme, karistir, yazi  # noqa: E402

AD, YOL = "org.freedesktop.Notifications", "/org/freedesktop/Notifications"
AYAR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "dagitim-bildirim.json")
KAYIT = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "dagitim", "bildirimler.json")
GENIS, GOLGE, EN_COK, TUT = 372, 22, 4, 40
XML = """<node><interface name="org.freedesktop.Notifications">
<method name="GetCapabilities"><arg type="as" direction="out"/></method>
<method name="GetServerInformation"><arg type="s" direction="out"/><arg type="s" direction="out"/><arg type="s" direction="out"/><arg type="s" direction="out"/></method>
<method name="CloseNotification"><arg type="u" direction="in"/></method>
<method name="Notify"><arg type="s" direction="in"/><arg type="u" direction="in"/><arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="s" direction="in"/>
<arg type="as" direction="in"/><arg type="a{sv}" direction="in"/><arg type="i" direction="in"/><arg type="u" direction="out"/></method>
<signal name="NotificationClosed"><arg type="u"/><arg type="u"/></signal><signal name="ActionInvoked"><arg type="u"/><arg type="s"/></signal>
</interface></node>"""


def css(p, saydam):
    return f"""
window.bildirim, window.bildirim:backdrop {{ background-color: transparent; }}
.bildirim .kart {{ background-color: {p['yuzey']}; color: {p['metin']}; border: 1px solid {p['cizgi']}; border-radius: {17 if saydam else 0}px; padding: 11px 13px 13px 15px;
  {"box-shadow: 0 6px 18px rgba(0,0,0,.32);" if saydam else ""} }}
.bildirim .kart.acele {{ border-color: {'#e0705c' if p['koyu'] else '#c5432f'}; }}
.bildirim label {{ color: inherit; }}
.bildirim .soluk {{ color: {p['soluk']}; }}
.bildirim label link, .bildirim label *:link {{ color: {p['vyazi']}; }}
.bildirim button, .bildirim button:backdrop {{ background-image: none; background-color: transparent; border: none; box-shadow: none; text-shadow: none; outline-offset: -3px; color: {p['metin']}; padding: 0; min-height: 0; min-width: 0; border-radius: 10px; }}
.bildirim button.kapa {{ color: {p['soluk']}; min-width: 26px; min-height: 26px; border-radius: 13px; }}
.bildirim button.kapa:hover {{ background-color: {p['karo']}; color: {p['metin']}; }}
.bildirim button.is, .bildirim button.is:backdrop {{ background-color: {p['karo']}; color: {p['metin']}; padding: 8px 12px; font-weight: 500; }}
.bildirim button.is:hover {{ background-color: {p['ustu']}; }}
.bildirim button.is.ilk, .bildirim button.is.ilk:backdrop {{ background-color: {p['vurgu']}; color: {p['vmetin']}; font-weight: 600; }}
.bildirim button.is.ilk:hover {{ background-color: {p['vurgu2']}; }}
.bildirim .resim {{ border-radius: 10px; }}
.bildirim .gosterge {{ padding: 13px 20px; }}
.bildirim progressbar trough {{ background-image: none; background-color: {p['ustu']}; border: none; min-height: 6px; border-radius: 3px; }}
.bildirim progressbar progress {{ background-image: none; background-color: {p['vurgu']}; border: none; min-height: 6px; border-radius: 3px; }}
.bildirim .cubuksuz {{ color: {karistir(p['yuzey'], p['metin'], .9)}; }}
""".encode()


def duz(m):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m))).strip()


def bicimli(m):
    """Yalnız izinli etiketler kalır. Bozuksa düz yazı olur."""
    m = re.sub(r"<(?!/?(?:b|i|u)>|a\s+href=\"[^\"<>]*\"\s*>|/a>)[^>]*>", "", m, flags=re.I)
    m = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", m).strip()
    try:
        Pango.parse_markup(re.sub(r"</?a\b[^>]*>", "", m), -1, "\0")
        return m
    except GLib.Error:
        return GLib.markup_escape_text(duz(m))


def uygulama(kimlik, ad):
    """Bildirimi gönderen uygulama: menüdeki kaydı."""
    for a in (kimlik, ad):
        if a:
            try:
                u = Gio.DesktopAppInfo.new(a if a.endswith(".desktop") else a + ".desktop")
                if u:
                    return u
            except TypeError:
                pass
    adlar = {x for x in (kimlik, ad) if x}
    return next((u for u in Gio.AppInfo.get_all() if u.get_display_name() in adlar and u.should_show()), None)


def resim(simge, b, olcek=1, ham=None, u=None):
    """Bildirimin resmi: gelen ham resim, dosya, simge adı, olmazsa uygulamanın simgesi."""
    t, p, b2 = Gtk.IconTheme.get_default(), None, b * olcek
    try:
        if ham:
            g, y, satir, saydam, derin, _k, veri = ham
            if g > 0 and y > 0 and derin == 8 and len(veri) >= satir * (y - 1) + g * (4 if saydam else 3):
                p = GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(bytes(veri)), GdkPixbuf.Colorspace.RGB, saydam, 8, g, y, satir)
        if p is None and simge.startswith("file://"):
            simge = Gio.File.new_for_uri(simge).get_path() or ""
        if p is None and simge.startswith("/") and os.path.isfile(simge):
            p = GdkPixbuf.Pixbuf.new_from_file_at_size(simge, b2, b2)
        if p is None and simge and not simge.startswith("/") and t.has_icon(simge):
            p = t.load_icon(simge, b2, Gtk.IconLookupFlags.FORCE_SIZE)
        if p is None and u and u.get_icon():
            e = t.lookup_by_gicon(u.get_icon(), b2, Gtk.IconLookupFlags.FORCE_SIZE)
            p = e.load_icon() if e else None
    except (GLib.Error, TypeError, ValueError):
        p = None
    if p is None:
        return None
    k = b2 / max(p.get_width(), p.get_height())
    if k != 1:
        p = p.scale_simple(max(1, round(p.get_width() * k)), max(1, round(p.get_height() * k)), GdkPixbuf.InterpType.BILINEAR)
    return Gtk.Image.new_from_surface(Gdk.cairo_surface_create_from_pixbuf(p, olcek, None))


class Pencere(Gtk.Window):
    """Odak almayan, her masaüstünde duran küçük pencere."""

    def __init__(self, ad):
        super().__init__(title=ad, decorated=False, skip_taskbar_hint=True, skip_pager_hint=True, resizable=False, app_paintable=True,
                         accept_focus=False, focus_on_map=False, type_hint=Gdk.WindowTypeHint.NOTIFICATION)
        self.set_wmclass("yalin-bildirim", "yalin-bildirim")
        self.set_role("yalin-bildirim")
        self.set_keep_above(True)
        self.stick()
        e = self.get_screen()
        g = e.get_rgba_visual()
        self.saydam = bool(g and e.is_composited())
        if g:
            self.set_visual(g)
        self.get_style_context().add_class("bildirim")
        self.pay = GOLGE if self.saydam else 0
        self.kart = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=self.pay)
        self.kart.get_style_context().add_class("kart")


class Kart(Pencere):
    def __init__(self, yer, n, isler):
        super().__init__(n["ad"])
        self.yer, self.n, self.saat, self.ustunde = yer, n, 0, False
        k, o = self.kart, self.get_scale_factor()
        k.set_size_request(GENIS, -1)
        if n["acele"]:
            k.get_style_context().add_class("acele")
        u = n["uygulama"]
        bas = Gtk.Box(spacing=8)
        kucuk = resim("", 16, o, u=u)
        if kucuk:
            bas.pack_start(kucuk, False, False, 0)
        bas.pack_start(yazi(n["uyg"] or _("Sistem"), 9.2, 500, soluk=True, max_width_chars=28), False, False, 0)
        bas.pack_start(yazi(_("şimdi"), 9.2, soluk=True), False, False, 0)
        bas.pack_end(dugme(Ikon("carpi", 15), "kapa", lambda: yer.kapat(n["id"], 2), _("Kapat")), False, False, 0)
        k.pack_start(bas, False, False, 0)
        orta = Gtk.Box(spacing=13, margin_top=5)
        r = resim(n["simge"], 42, o, n["ham"], u)
        if r:
            r.set_valign(Gtk.Align.START)
            r.set_margin_top(2)
            orta.pack_start(r, False, False, 0)
        m = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, valign=Gtk.Align.CENTER)
        genis = {"wrap": True, "wrap_mode": Pango.WrapMode.WORD_CHAR, "max_width_chars": 34, "width_chars": 24}
        m.add(yazi(n["ad"], 11, 600, lines=2, **genis))
        if n["ham_alt"]:
            g = yazi("", 10, lines=4, **genis)
            b = g.get_attributes()
            g.set_markup(bicimli(n["ham_alt"]))
            g.set_attributes(b)
            m.add(g)
        orta.pack_start(m, True, True, 0)
        k.pack_start(orta, False, False, 0)
        if n["deger"] is not None:
            c = Gtk.ProgressBar(fraction=n["deger"] / 100, margin_top=10)
            k.pack_start(c, False, False, 0)
        self.varsayilan = any(a == "default" for a, _ad in isler)
        isler = [(a, ad) for a, ad in isler if a != "default" and ad.strip()]
        if isler:
            s = Gtk.Box(spacing=8, homogeneous=True, margin_top=12)
            for i, (a, ad) in enumerate(isler[:3]):
                s.add(dugme(yazi(ad, 10, xalign=.5, max_width_chars=14), "is ilk" if not i else "is", lambda a=a: yer.secildi(n["id"], a), ad))
            k.pack_start(s, False, False, 0)
        kutu = Gtk.EventBox(visible_window=False)
        kutu.add(k)
        self.add(kutu)
        self.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.connect("button-release-event", self.basildi)
        self.connect("enter-notify-event", lambda *_x: self.bekle(True))
        self.connect("leave-notify-event", lambda _w, e: e.detail != Gdk.NotifyType.INFERIOR and self.bekle(False))
        self.connect("size-allocate", lambda *_x: yer.diz())
        self.connect("map-event", lambda *_x: GLib.idle_add(self.yerine) and False)  # Pencere yöneticisi ilk açılışta gölge payını ekrana sığdırmaya çalışır
        kutu.show_all()

    def yerine(self):
        self.konum = None
        self.yer.diz()
        return False

    def basildi(self, _w, e):
        if e.button == 1:
            self.yer.secildi(self.n["id"], "default") if self.varsayilan else self.yer.kapat(self.n["id"], 2)
        elif e.button == 2:
            self.yer.kapat(self.n["id"], 2)
        return True

    def sayac(self, ms):
        if self.saat:
            GLib.source_remove(self.saat)
            self.saat = 0
        self.ms = ms
        if ms and not self.ustunde:
            def doldu():
                self.saat = 0
                self.yer.kapat(self.n["id"], 1)
                return False
            self.saat = GLib.timeout_add(ms, doldu)

    def bekle(self, ustunde):
        """Fare üstündeyken kapanmaz, çekilince biraz daha durur."""
        self.ustunde = ustunde
        if self.ms:
            self.sayac(max(2500, self.ms // 2))
        return False


class Gosterge(Pencere):
    """Ses ve parlaklık tuşlarının kısa göstergesi: altta, ortada."""

    def __init__(self):
        super().__init__(_("Gösterge"))
        self.kart.get_style_context().add_class("gosterge")
        self.kart.set_orientation(Gtk.Orientation.HORIZONTAL)
        self.kart.set_spacing(14)
        self.kart.set_size_request(270, -1)
        self.ikon = Ikon("ses2", 22)
        self.cubuk = Gtk.ProgressBar(valign=Gtk.Align.CENTER)
        self.sayi = yazi("", 10.5, 600, width_chars=4, xalign=1)
        self.kart.pack_start(self.ikon, False, False, 0)
        self.kart.pack_start(self.cubuk, True, True, 0)
        self.kart.pack_start(self.sayi, False, False, 0)
        self.add(self.kart)
        self.kart.show_all()
        self.saat = 0

    def goster(self, ikon, v, ms):
        self.ikon.sec(ikon)
        self.cubuk.set_fraction(min(100, max(0, v)) / 100)
        self.sayi.set_text(f"%{v}" if _("Ses") == "Ses" else f"{v}%")
        a = ekran()[0]
        en, boy = self.get_preferred_size()[1].width, self.get_preferred_size()[1].height
        self.move(a.x + (a.width - en) // 2, a.y + a.height - boy + self.pay - 40)
        self.show()
        if self.saat:
            GLib.source_remove(self.saat)

        def bitti():
            self.saat = 0
            self.hide()
            return False
        self.saat = GLib.timeout_add(ms, bitti)


def ekran():
    e = Gdk.Display.get_default()
    m = e.get_primary_monitor() or e.get_monitor(0)
    return m.get_workarea(), m.get_geometry()


class Bildirimler:
    """Hizmetin kendisi. degisti: liste değişince çağrılır, sessiz: şu an rahatsız etme açık mı."""

    def __init__(self, hat, degisti, sessiz):
        self.hat, self.degisti, self.sessiz = hat, degisti, sessiz
        self.kayma = 0         # Panel açıkken kartlar onun soluna geçer
        self.sahip = True      # Başka bir hizmet adı bırakmazsa False olur, panel eski listeyi okur
        self.no, self.kartlar, self.sira, self.gos = 0, {}, [], None
        self.ayar_oku()
        self.l = [n for n in self.oku(KAYIT, []) if isinstance(n, dict) and {"id", "an", "kimlik", "uyg", "simge", "ad", "alt", "okundu"} <= set(n)]
        self.alindi = self.yaz_is = 0
        a = Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0]
        hat.register_object(YOL, a, self.cagri, None, None)
        Gio.bus_own_name_on_connection(hat, AD, Gio.BusNameOwnerFlags.NONE, self.ad_bizde, self.ad_gitti)

    def ad_bizde(self, *_x):
        self.alindi, self.sahip = True, True
        self.degisti()

    def ad_gitti(self, *_x):
        """Xfce'nin bildirim hizmeti önce başlamış: onu durdur, sıradaki biziz."""
        if self.alindi:
            return
        self.alindi = None
        subprocess.Popen(["sh", "-c", "systemctl --user stop xfce4-notifyd.service 2>/dev/null; pkill -u \"$(id -u)\" -x xfce4-notifyd"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def bak():
            if not self.alindi:
                self.sahip = False
                self.degisti()
            return False
        GLib.timeout_add_seconds(8, bak)

    @staticmethod
    def oku(yol, yok):
        try:
            with open(yol, encoding="utf-8") as f:
                v = json.load(f)
            return v if isinstance(v, type(yok)) else yok
        except (OSError, ValueError):
            return yok

    @staticmethod
    def sakla(yol, v):
        try:
            os.makedirs(os.path.dirname(yol), mode=0o700, exist_ok=True)
            with open(os.open(yol + ".yeni", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
                json.dump(v, f, ensure_ascii=False)
            os.replace(yol + ".yeni", yol)
        except OSError as h:
            print("bildirim:", h, file=sys.stderr)

    def ayar_oku(self):
        """Ayarlar uygulaması da bu dosyaya yazar, her kullanımdan önce yeniden okunur."""
        a = self.oku(AYAR, {"susan": [], "uyg": {}})
        try:
            self.ayar = {"susan": [str(x) for x in a.get("susan", [])], "uyg": {str(k): str(v) for k, v in dict(a.get("uyg", {})).items()}}
        except (TypeError, ValueError):
            self.ayar = {"susan": [], "uyg": {}}

    def liste_degisti(self):
        self.degisti()
        if not self.yaz_is:
            def yaz():
                self.yaz_is = 0
                self.sakla(KAYIT, self.l)
                return False
            self.yaz_is = GLib.timeout_add(1500, yaz)

    # --- Panelin kullandıkları
    def liste(self):
        return [dict(n) for n in self.l]

    def sil(self, kimlikler):
        k = set(kimlikler)
        self.l = [n for n in self.l if n["id"] not in k]
        for i in [i for i, w in self.kartlar.items() if w.n["kayit"] in k]:
            self.kapat(i, 2)
        self.liste_degisti()

    def temizle(self):
        self.sil([n["id"] for n in self.l])

    def okundu(self):
        if any(not n["okundu"] for n in self.l):
            for n in self.l:
                n["okundu"] = True
            self.liste_degisti()

    def sustur(self, anahtar, sus):
        self.ayar_oku()
        s = [x for x in self.ayar["susan"] if x != anahtar]
        self.ayar["susan"] = s + [anahtar] if sus else s
        self.sakla(AYAR, self.ayar)

    # --- Hizmet
    def cagri(self, _h, _kim, _yol, _a, ne, v, cevap):
        try:
            if ne == "Notify":
                cevap.return_value(GLib.Variant("(u)", (self.geldi(*v.unpack()),)))
            elif ne == "CloseNotification":
                self.kapat(v.unpack()[0], 3)
                cevap.return_value(None)
            elif ne == "GetCapabilities":
                cevap.return_value(GLib.Variant("(as)", (["actions", "body", "body-markup", "body-hyperlinks", "icon-static", "persistence", "x-canonical-private-synchronous"],)))
            else:
                cevap.return_value(GLib.Variant("(ssss)", ("Yalın", "Yalın", "1.0", "1.2")))
        except Exception as h:
            print("bildirim:", repr(h), file=sys.stderr)
            cevap.return_dbus_error(AD + ".Error", str(h))

    def geldi(self, uyg, yerine, simge, ad, alt, isler, ip, sure):
        if yerine:
            no = yerine
        else:
            self.no = no = self.no % 0xfffffff0 + 1
        kimlik = str(ip.get("desktop-entry") or "")
        deger = ip.get("value")
        deger = min(100, max(0, int(deger))) if isinstance(deger, (int, float)) else None
        if deger is not None and not alt.strip() and (not ad.strip() or ip.get("x-canonical-private-synchronous") or ip.get("synchronous")):
            self.gosterge(simge or str(ip.get("image-path") or ""), deger, sure)
            return no
        self.ayar_oku()
        u = uygulama(kimlik, uyg)
        yol = str(ip.get("image-path") or ip.get("image_path") or simge or "")
        anahtar = (u.get_id() if u else "") or kimlik or uyg
        gor = u.get_display_name() if u else uyg if uyg != "notify-send" else ""
        n = {"id": no, "kayit": f"{time.time():.6f}-{no}", "kimlik": kimlik, "uyg": gor, "uygulama": u, "simge": yol, "ham": ip.get("image-data") or ip.get("image_data") or ip.get("icon_data"),
             "ad": duz(ad) or gor or _("Bildirim"), "ham_alt": alt, "deger": deger, "acele": ip.get("urgency") == 2}
        eski = self.kartlar.get(no)
        if eski:
            self.l = [x for x in self.l if x["id"] != eski.n["kayit"]]
        sus = anahtar in self.ayar["susan"]
        if anahtar and gor and self.ayar["uyg"].get(anahtar) != gor:
            self.ayar["uyg"][anahtar] = gor
            self.sakla(AYAR, self.ayar)
        if not ip.get("transient") and not sus:
            self.l = [{"id": n["kayit"], "an": time.time(), "kimlik": kimlik, "uyg": gor, "simge": yol, "ad": n["ad"], "alt": duz(alt), "okundu": False}, *self.l][:TUT]
            self.liste_degisti()
        if sus or self.sessiz() and not n["acele"]:
            if eski:
                self.kaldir(no)
            # Gösterilmeden kapandı sayılır ki bekleyen uygulama takılmasın
            GLib.idle_add(lambda: self.haber("NotificationClosed", GLib.Variant("(uu)", (no, 1))) and False)
            return no
        if eski:
            self.kaldir(no)
        w = self.kartlar[no] = Kart(self, n, list(zip(isler[::2], isler[1::2])))
        self.sira.append(no)
        w.sayac(0 if n["acele"] and sure <= 0 or sure == 0 else max(2500, sure) if sure > 0 else 9000 if isler else 6000)
        w.resize(1, 1)
        fazla = [i for i in self.sira if not self.kartlar[i].n["acele"]]
        for i in fazla[:max(0, len(self.sira) - EN_COK)]:  # Ekran dolmasın: en eskisi listede kalır
            self.kapat(i, 1)
        self.diz()
        w.show()
        return no

    def gosterge(self, simge, v, sure):
        if not self.gos or self.gos.saydam != self.gos.get_screen().is_composited():
            if self.gos:
                self.gos.destroy()
            self.gos = Gosterge()
        ikon = "isik" if "brightness" in simge else "ses0" if "muted" in simge or not v else "ses1" if v < 40 else "ses2"
        self.gos.goster(ikon, v, min(4000, max(1200, sure)))

    def diz(self):
        """Sağda, çubuğun üstünde birikir, en yenisi çubuğa en yakın. Çubuk üstteyse yukarıdan aşağı."""
        a, g = ekran()
        ustte = a.y > g.y
        y = a.y + 12 if ustte else a.y + a.height - 12  # Çubuk üstteyken pencere onun altına giremez: üstteki gölge payı 12 olur
        for i in reversed(self.sira):
            w = self.kartlar[i]
            ust = min(12, w.pay) if ustte else w.pay
            if w.kart.get_margin_top() != ust:
                w.kart.set_margin_top(ust)
            o = w.get_preferred_size()[1]
            en, boy, p = o.width, o.height, w.pay
            x = a.x + a.width - en + p - 12 - self.kayma
            k = (x, y - ust) if ustte else (x, y - boy + p)
            if k != getattr(w, "konum", None):
                w.konum = k
                w.move(*k)
            y += (boy - ust - p + 10) * (1 if ustte else -1)

    def haber(self, ne, v):
        try:
            self.hat.emit_signal(None, YOL, AD, ne, v)
        except GLib.Error:
            pass
        return True

    def kaldir(self, no):
        w = self.kartlar.pop(no, None)
        if w:
            self.sira.remove(no)
            w.sayac(0)
            w.hide()
            GLib.timeout_add(300, lambda: w.destroy() and False)
            self.diz()
        return w

    def kapat(self, no, neden):
        if self.kaldir(no):
            self.haber("NotificationClosed", GLib.Variant("(uu)", (no, neden)))

    def secildi(self, no, a):
        w = self.kartlar.get(no)
        if w:
            self.haber("ActionInvoked", GLib.Variant("(us)", (no, a)))
            k = w.n["kayit"]
            self.kapat(no, 2)
            self.sil([k])
