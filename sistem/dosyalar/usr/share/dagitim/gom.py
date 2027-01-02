"""Uygulamalarımızı Ayarlar penceresinin içinde gösterir. Uygulama aynı süreçte çalıştırılır, penceresi ekrana hiç gelmez,
içindekiler Ayarlar'a taşınır. Böylece tekerlek, odak ve tema öbür sayfalardaki gibi davranır. Uygulamanın kendisi değişmez."""
import os
import runpy
import sys

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

_init, _goster, _goster1, _one = Gtk.Window.__init__, Gtk.Window.show_all, Gtk.Window.show, Gtk.Window.present


def _ic(p):
    return getattr(p, "yalin_ic", None) or p.get_child()


def _sar(ham, icerik):
    def f(p, *a):
        if getattr(p, "yalin_gomulu", False):
            c = _ic(p)
            if icerik and c:
                c.show_all()
        else:
            ham(p, *a)
    return f


Gtk.Window.show_all, Gtk.Window.show, Gtk.Window.present = _sar(_goster, True), _sar(_goster1, False), _sar(_one, False)


class _Uygulama:
    """Gtk.Application'ın yerine geçer: çalıştırılınca pencereyi kurdurur ve hemen döner."""

    def __init__(self, *_a, **_k):
        self.is_ = None

    def connect(self, ad, f, *a):
        if ad == "activate":
            self.is_ = lambda: f(self, *a)

    def get_active_window(self):
        return None

    def run(self, *_a):
        if self.is_:
            self.is_()
        return 0

    def quit(self):
        pass


def al(ad, *secenek):
    """/usr/bin/AD uygulamasını çalıştırır, penceresinin içindekini verir. Dönen: (içerik, pencere)"""
    pencere = []

    def kur(p, *a, **k):
        if type(p) is Gtk.Window or isinstance(p, Gtk.ApplicationWindow):
            k.pop("application", None)
            p.yalin_gomulu = True
            pencere.append(p)
        _init(p, *a, **k)
    eski = Gtk.Application, Gtk.main, sys.argv, getattr(sys, "yalin_cocuk", None)
    Gtk.Window.__init__, Gtk.Application, Gtk.main = kur, _Uygulama, lambda: None
    sys.argv, sys.yalin_cocuk = [f"/usr/bin/{ad}", *secenek], True  # Hazır süreç araya girmesin
    try:
        runpy.run_path(os.environ.get("YALIN_BIN", "/usr/bin") + "/" + ad, run_name="__main__")
    except SystemExit:
        pass
    finally:
        Gtk.Window.__init__ = _init
        Gtk.Application, Gtk.main, sys.argv = eski[:3]
        if eski[3] is None:
            del sys.yalin_cocuk
        else:
            sys.yalin_cocuk = eski[3]
    p = pencere[0]
    c = p.get_child()
    p.yalin_ic = c
    p.remove(c)
    return c, p


def tekerlek(w):
    """Sayfayı kaydırırken fare kaydırıcının ya da açılır kutunun üstüne gelince değeri değişmesin, sayfa kaymayı sürdürsün."""
    if getattr(w, "yalin_teker", False):
        return
    w.yalin_teker = True
    if isinstance(w, (Gtk.Scale, Gtk.ComboBox, Gtk.SpinButton)):
        w.connect("scroll-event", _kaydir)
    if isinstance(w, Gtk.Container):
        w.connect("add", lambda _c, x: tekerlek(x))
        w.forall(tekerlek)


def _kaydir(w, o):
    k = w.get_ancestor(Gtk.ScrolledWindow)
    if k:
        a = k.get_vadjustment()
        var, _dx, dy = o.get_scroll_deltas()
        if not var:
            dy = {Gdk.ScrollDirection.UP: -1, Gdk.ScrollDirection.DOWN: 1}.get(o.direction, 0)
        a.set_value(a.get_value() + dy * a.get_page_size() ** (2 / 3))
    return True
