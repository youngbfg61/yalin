"""Çubuktan açılan pencerelerin (Başlat ve Hızlı Ayarlar) ortak parçaları: renkler, çizgi simgeler, düğmeler."""
import re

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gtk, Pango  # noqa: E402

from renkler import AILELER  # noqa: E402

CIZIM = {
    "wifi0": "M12 19.600v.01", "wifi1": "M9 16.200a4.300 4.300 0 0 1 6 0M12 19.600v.01",
    "wifi2": "M5.800 12.600a9 9 0 0 1 12.400 0M9 16.200a4.300 4.300 0 0 1 6 0M12 19.600v.01",
    "wifi3": "M2.500 9a14 14 0 0 1 19 0M5.800 12.600a9 9 0 0 1 12.400 0M9 16.200a4.300 4.300 0 0 1 6 0M12 19.600v.01",
    "kablo": "M9.500 3.500h5v4h-5zM4 16.500h5v4H4zM15 16.500h5v4h-5zM12 7.500V12M6.500 16.500V12h11v4.500",
    "agyok": "M3 3l18 18M8.500 9.800c-1 .6-1.900 1.300-2.700 2.800M9 16.200a4.300 4.300 0 0 1 6 0M2.500 9a14 14 0 0 1 3.300-2.400M10.500 5.100A14 14 0 0 1 21.500 9M12 19.600v.01",
    "bt": "M6.500 7.500l11 9L12 21V3l5.500 4.500-11 9",
    "ses2": "M4 10v4h3.500l4.500 4V6L7.500 10zM15.500 9.500a4 4 0 0 1 0 5M18 7a7.500 7.500 0 0 1 0 10",
    "ses1": "M4 10v4h3.500l4.500 4V6L7.500 10zM15.500 9.500a4 4 0 0 1 0 5", "ses0": "M4 10v4h3.500l4.500 4V6L7.500 10zM16 9.500l5 5M21 9.500l-5 5",
    "isik": "M16 12a4 4 0 1 1-8 0a4 4 0 0 1 8 0zM12 3v2M12 19v2M3 12h2M19 12h2M5.600 5.600L7 7M17 17l1.400 1.400M18.400 5.600L17 7M7 17l-1.400 1.400",
    "koyu": "M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500z",
    "gece": "M9 18h6M10 21h4M8.500 14.500a6 6 0 1 1 7 0c-.6.5-1 1.200-1 2v1.500h-5v-1.500c0-.8-.4-1.500-1-2z",
    "sus": "M6 16V11a6 6 0 0 1 9-5.200M18 11v5M4.500 16.500h12M10 20h4M4 4l16 16",
    "yansit": "M3.500 9V7a2 2 0 0 1 2-2h13a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H14M3.500 12.500a6.500 6.500 0 0 1 6.500 6.500M3.500 16a3 3 0 0 1 3 3",
    "ayar": "M4 7h8.800M17.200 7H20M4 17h2.800M11.200 17H20M17.200 7a2.200 2.200 0 1 1-4.400 0a2.200 2.200 0 0 1 4.400 0zM11.200 17a2.200 2.200 0 1 1-4.400 0a2.200 2.200 0 0 1 4.400 0z",
    "kilit": "M7.500 11h9a2.500 2.500 0 0 1 2.500 2.500v4a2.500 2.500 0 0 1-2.500 2.500h-9A2.500 2.500 0 0 1 5 17.500v-4A2.500 2.500 0 0 1 7.500 11zM8 11V8a4 4 0 0 1 8 0v3",
    "guc": "M12 4v8M7 7a7.500 7.500 0 1 0 10 0", "ileri": "M9 5l7 7-7 7", "geri": "M15 5l-7 7 7 7", "carpi": "M7 7l10 10M17 7L7 17", "ev": "M4 11l8-7 8 7M6.500 9.500V19.500h11V9.500M10 19.500v-5h4v5", "belge": "M7 3.500h7l4 4v13H7zM13.500 3.500v4.500H18M10 12.500h5M10 16h5",
    "indir": "M12 4v11M7.500 11l4.500 4.500 4.500-4.500M5 19.500h14", "resim": "M4 5.500h16v13H4zM4 16l4.500-4.500 3.500 3.500 3-3 5 4.500M9 9.200v.01",
    "gece2": "M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500z", "yeniden": "M19.500 12a7.500 7.500 0 1 1-2.200-5.300M19.500 3.500v4h-4",
    "zil": "M6 16v-5a6 6 0 0 1 12 0v5M4.500 16.500h15M10 20h4",
}


def karistir(a, b, o):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - o) + int(b[i:i + 2], 16) * o):02x}" for i in (1, 3, 5))


def palet():
    """Seçili Yalın temasından panelin renkleri."""
    ad = Gtk.Settings.get_default().get_property("gtk-theme-name") or ""
    m = re.fullmatch(r"Yalin-(\w+?)(-koyu)?", ad)
    koyu = bool(m and m[2]) or ad.lower().endswith("dark")
    _a, acik, koyu_v, panel, _g = AILELER.get(m[1] if m else "orman", AILELER["orman"])
    if koyu:
        v = karistir(koyu_v, "#ffffff", .26)
        y = karistir("#1a2022", panel, .42)
        return {"koyu": True, "yuzey": y, "metin": "#eef3f1", "soluk": karistir(y, "#ffffff", .68), "karo": karistir(y, "#ffffff", .08), "ustu": karistir(y, "#ffffff", .14),
                "cizgi": karistir(y, "#ffffff", .15), "vurgu": v, "vurgu2": karistir(v, "#ffffff", .14), "vmetin": karistir(panel, "#000000", .55), "vyazi": karistir(v, "#ffffff", .22), "panel": panel}
    y = karistir("#ffffff", acik, .03)
    return {"koyu": False, "yuzey": y, "metin": karistir("#101a1a", panel, .5), "soluk": karistir("#4c5a5c", panel, .22), "karo": karistir("#ffffff", acik, .12), "ustu": karistir("#ffffff", acik, .20),
            "cizgi": karistir("#ffffff", acik, .20), "vurgu": acik, "vurgu2": karistir(acik, "#000000", .12), "vmetin": "#ffffff", "vyazi": karistir(acik, "#000000", .12), "panel": panel}


def svg(ad, renk, b, olcek, kalin=1.9):
    k = (ad, renk, b, olcek, kalin)
    if k not in svg.bellek:
        y = GdkPixbuf.PixbufLoader.new_with_type("svg")
        y.set_size(b * olcek, b * olcek)
        y.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{CIZIM[ad]}" fill="none" stroke="{renk}" stroke-width="{kalin}" stroke-linecap="round" stroke-linejoin="round"/></svg>'.encode())
        y.close()
        if len(svg.bellek) > 400:
            svg.bellek.clear()
        svg.bellek[k] = Gdk.cairo_surface_create_from_pixbuf(y.get_pixbuf(), olcek, None)
    return svg.bellek[k]


svg.bellek = {}


class Ikon(Gtk.Image):
    """Çizgi simge. Rengi, içinde durduğu düğmenin yazı rengini izler."""

    def __init__(self, ad, b=21):
        super().__init__()
        self.ad, self.b = ad, b
        self.connect("style-updated", lambda *_x: self.yap())
        self.connect("state-flags-changed", lambda *_x: self.yap())
        self.yap()

    def sec(self, ad):
        if ad != self.ad:
            self.ad = ad
            self.yap()

    def yap(self):
        c = self.get_style_context()
        r = c.get_color(c.get_state())
        self.set_from_surface(svg(self.ad, f"#{round(r.red * 255):02x}{round(r.green * 255):02x}{round(r.blue * 255):02x}", self.b, self.get_scale_factor()))


def yazi(metin, b=10.5, kalin=0, soluk=False, **k):
    e = Gtk.Label(label=metin, **{"xalign": 0, "ellipsize": Pango.EllipsizeMode.END, **k})
    n = Pango.AttrList()
    n.insert(Pango.attr_size_new(int(b * Pango.SCALE)))
    if kalin:
        n.insert(Pango.attr_weight_new(Pango.Weight(kalin)))
    e.set_attributes(n)
    if soluk:
        e.get_style_context().add_class("soluk")
    return e


def dugme(ic, sinif, is_, ad=""):
    d = Gtk.Button()
    d.add(ic)
    for s in sinif.split():
        d.get_style_context().add_class(s)
    d.connect("clicked", lambda *_x: is_())
    if ad:
        d.get_accessible().set_name(ad)
        d.set_tooltip_text(ad if isinstance(ic, Ikon) else None)
    return d


def sinif(w, ad, var):
    (w.get_style_context().add_class if var else w.get_style_context().remove_class)(ad)


def bosalt(k):
    for c in k.get_children():
        c.destroy()
