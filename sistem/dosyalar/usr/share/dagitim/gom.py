"""Uygulamalarımızı Ayarlar penceresinin içinde gösterir. Ayarlar, uygulamayı `dagitim/gomulu YUVA UYGULAMA` ile açar:
pencere ekrana hiç gelmez, içindekiler Ayarlar'daki yuvaya takılır. Uygulamanın kendisi değişmez."""
import sys

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402


def hazirla(yuva):
    takili = []

    def icini_goster(p):
        c = p.get_child()
        if c:
            c.show_all()

    def tak(p, *_x):
        c = p.get_child()
        if takili or not c:
            return
        t = Gtk.Plug.new(yuva)
        takili.append(t)
        p.remove(c)
        t.add(c)
        t.connect("destroy", lambda *_y: GLib.idle_add(sys.exit, 0))
        c.show()
        t.show()

    ham_init, ham_run = Gtk.Window.__init__, Gtk.Application.run

    def kur(p, *a, **k):
        ham_init(p, *a, **k)
        if type(p) is Gtk.Window:  # Gtk.Application kullanmayan uygulama: penceresini kendisi gösterir
            p.show_all = lambda: (icini_goster(p), tak(p))

    def calis(u, *a):
        u.set_flags(u.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)
        return ham_run(u, *a)

    Gtk.Window.__init__ = kur
    Gtk.Application.run = calis
    Gtk.ApplicationWindow.show_all = lambda p: icini_goster(p)
    Gtk.ApplicationWindow.show = lambda p: None
    Gtk.ApplicationWindow.present = tak
