"""Ayarlar'ın donanım sayfaları: ekran, pil, fare, klavye, erişilebilirlik, pencereler, açılışta çalışanlar, dosya türleri.
ayarlar'daki Pencere sınıfına eklenir, satır ve kartları oradan kullanır."""
import glob
import json
import locale
import os
import re
import shutil
import subprocess
import time

import ekran
import pil
from ceviri import _
from panel import palet, yazi

from gi.repository import Gdk, Gio, GLib, Gtk, Pango

PM, FK = "xfce4-power-manager", "pointers"
SURE = (0, 1, 2, 3, 5, 10, 15, 20, 30, 45, 60, 120)
TUSLAR = "xfce4-keyboard-shortcuts"
PENCERE_IS = {"close_window_key": _("Pencereyi kapat"), "maximize_window_key": _("Pencereyi büyüt"), "hide_window_key": _("Pencereyi küçült"), "tile_left_key": _("Sola yanaştır"), "tile_right_key": _("Sağa yanaştır"),
              "tile_up_key": _("Yukarı yanaştır"), "tile_down_key": _("Aşağı yanaştır"), "show_desktop_key": _("Masaüstünü göster"), "cycle_windows_key": _("Pencereler arasında geç"), "fullscreen_key": _("Tam ekran"),
              "move_window_key": _("Pencereyi taşı"), "resize_window_key": _("Pencereyi boyutlandır"), "switch_application_key": _("Uygulamalar arasında geç"), "switch_window_key": _("Aynı uygulamanın pencereleri"),
              "next_workspace_key": _("Sonraki çalışma alanı"), "prev_workspace_key": _("Önceki çalışma alanı"), "left_workspace_key": _("Soldaki çalışma alanı"), "right_workspace_key": _("Sağdaki çalışma alanı")}
KOMUT_AD = (("dagitim/yerlesim", _("Pencere yerleşimleri")), ("settings-manager", _("Ayarlar")), ("baslat", _("Başlat menüsü")), ("yalin-ai", _("Yalın AI")), ("xflock4", _("Ekranı kilitle")), ("session-logout", _("Oturumu kapat")),
            ("screenshooter -w", _("Pencere görüntüsü al")), ("screenshooter -r", _("Alan görüntüsü al")), ("screenshooter", _("Ekran görüntüsü al")), ("taskmanager", _("Görev yöneticisi")), ("appfinder", _("Uygulama çalıştır")),
            ("FileManager", _("Dosyalar")), ("thunar", _("Dosyalar")), ("TerminalEmulator", _("Terminal")), ("xfce4-terminal", _("Terminal")), ("WebBrowser", _("Tarayıcı")), ("MailReader", _("E-posta")), ("display-settings", _("Ekranı yansıt ya da genişlet")), ("ekran-yansit", _("Ekranı yansıt ya da genişlet")), ("xkill", _("Takılan pencereyi kapat")))


def kanal(ad):
    """Kanalın bütün değerleri. Dizi değerler atlanır."""
    d = {}
    for x in ekran.komut("xfconf-query", "-c", ad, "-lv").stdout.splitlines():
        p = x.split(None, 1)
        if p and p[0].startswith("/"):
            d[p[0]] = p[1].strip() if len(p) > 1 else ""
    return d


def xf_yaz(k, o, tur, v):
    ekran.komut("xfconf-query", "-c", k, "-p", o, "-n", "-t", tur, "-s", str(v).lower() if tur == "bool" else str(v))


def xf_sil(k, o):
    ekran.komut("xfconf-query", "-c", k, "-p", o, "-r")


def sayi(v, yok):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return yok


def tus_adi(t):
    """<Primary><Alt>t -> Ctrl+Alt+T"""
    for a, b in (("<Primary>", "Ctrl+"), ("<Control>", "Ctrl+"), ("<Ctrl>", "Ctrl+"), ("<Alt>", "Alt+"), ("<Mod1>", "Alt+"), ("<Shift>", "Shift+"), ("<Super>", "Win+"), ("<Mod4>", "Win+")):
        t = t.replace(a, b)
    on, _a, son = t.rpartition("+")
    ozel = {"Return": "Enter", "space": _("Boşluk"), "Left": "←", "Right": "→", "Up": "↑", "Down": "↓", "Print": "Print Screen", "Escape": "Esc", "Delete": "Del", "Super_L": "Win", "idotless": "I", "Iabovedot": "İ", "Page_Up": "Page Up", "Page_Down": "Page Down", "Up": "↑", "Down": "↓"}
    return (on + "+" if on else "") + ozel.get(son, son.upper() if len(son) == 1 else ozel.get(son.removeprefix("KP_"), son.removeprefix("XF86").replace("KP_", "Num ")))


class Grafik(Gtk.DrawingArea):
    """Son 24 saatin pil yüzdesi. Pilde geçen süre renkli, fişte geçen soluk."""

    def __init__(self, veri):
        super().__init__(height_request=130, margin_start=16, margin_end=16, margin_top=8, margin_bottom=8)
        self.v = [x for x in veri if time.time() - x[0] < 86400]
        self.get_accessible().set_name(_("Son 24 saat"))
        self.connect("draw", self.ciz)

    def ciz(self, _w, c):
        p, W, H = palet(), self.get_allocated_width(), self.get_allocated_height()
        r = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))  # noqa: E731
        m, v = r(p["metin"]), r(p["vurgu"])
        alt, sol, simdi = H - 18, 34, time.time()
        c.select_font_face("Inter")
        c.set_font_size(10)
        c.set_line_width(1)
        for y in (0, 50, 100):
            yy = round(8 + (alt - 8) * (1 - y / 100)) + .5
            c.set_source_rgba(*m, .12)
            c.move_to(sol, yy)
            c.line_to(W, yy)
            c.stroke()
            c.set_source_rgba(*m, .6)
            c.move_to(0, yy + 3.5)
            c.show_text(f"%{y}")
        for s in range(0, 25, 6):
            x = sol + (W - sol) * s / 24
            e = time.strftime("%H:%M", time.localtime(simdi - (24 - s) * 3600)) if s < 24 else _("şimdi")
            g = c.text_extents(e).width
            c.move_to(min(max(sol, x - g / 2), W - g), H - 3)
            c.show_text(e)
        yer = lambda q: (sol + (W - sol) * (1 - (simdi - q[0]) / 86400), 8 + (alt - 8) * (1 - q[1] / 100))  # noqa: E731
        for a, b in zip(self.v, self.v[1:]):
            if b[0] - a[0] > 1500:  # Kapalıydı ya da uyuyordu
                continue
            (x1, y1), (x2, y2) = yer(a), yer(b)
            renk = v if b[3] else m
            c.move_to(x1, alt)
            c.line_to(x1, y1)
            c.line_to(x2, y2)
            c.line_to(x2, alt)
            c.set_source_rgba(*renk, .22 if b[3] else .08)
            c.fill()
            c.move_to(x1, y1)
            c.line_to(x2, y2)
            c.set_line_width(2)
            c.set_source_rgba(*renk, 1 if b[3] else .4)
            c.stroke()
        return False


class EkranResmi(Gtk.DrawingArea):
    """Ekranların yan yana duruşu."""

    def __init__(self, l):
        super().__init__(height_request=150, margin=14)
        self.l = [e for e in l if e["acik"]]
        self.get_accessible().set_name(_("Ekranların yeri"))
        self.connect("draw", self.ciz)

    def ciz(self, _w, c):
        p, W, H = palet(), self.get_allocated_width(), self.get_allocated_height()
        r = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))  # noqa: E731
        en, boy = max(e["x"] + e["w"] for e in self.l), max(e["y"] + e["h"] for e in self.l)
        k = min((W - 20) / en, (H - 8) / boy)
        ox, oy = (W - en * k) / 2, (H - boy * k) / 2
        for i, e in enumerate(self.l):
            x, y, g, h = ox + e["x"] * k + 2, oy + e["y"] * k + 2, e["w"] * k - 4, e["h"] * k - 4
            c.rectangle(x, y, g, h)
            c.set_source_rgba(*r(p["vurgu"]), 1 if e["ana"] or len(self.l) == 1 else .45)
            c.fill()
            c.set_source_rgb(*r(p["vmetin"]))
            c.select_font_face("Inter")
            c.set_font_size(12)
            t = ekran_adi(e)
            b = c.text_extents(t)
            c.move_to(x + (g - b.width) / 2, y + h / 2 + 4)
            c.show_text(t)
        return False


def ekran_adi(e):
    return _("Dahili ekran") if e["dahili"] else {"HDMI": "HDMI", "Virtual": _("Ekran"), "DP": "DisplayPort", "DisplayPort": "DisplayPort", "VGA": "VGA", "DVI": "DVI"}.get(re.split(r"[-\d]", e["ad"])[0], e["ad"]) + (f" ({e['ad']})" if "-" in e["ad"] else "")


def tur_adi(t):
    return _("Düz metin") if t == "text/plain" else Gio.content_type_get_description(t) or t


class Sayfalar:
    def oran(self, k, ad, alt, v, bas, son, adim, is_, bicim=None, ikon=None):
        o = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, bas, son, adim)
        o.set_value(v)
        o.set_size_request(250, -1)
        o.set_value_pos(Gtk.PositionType.RIGHT)
        if bicim:
            o.connect("format-value", lambda _w, x: bicim(x))
        bekle = [0]

        def yaz():
            bekle[0] = 0
            is_(o.get_value())
            return False

        def degisti(*_x):
            if bekle[0]:
                GLib.source_remove(bekle[0])
            bekle[0] = GLib.timeout_add(160, yaz)
        o.connect("value-changed", degisti)
        self.satir(k, ad, alt, o, ikon)
        return o

    @staticmethod
    def not_(k, metin):
        y = yazi(metin, 9.5, soluk=True, wrap=True, ellipsize=Pango.EllipsizeMode.NONE, margin_start=16, margin_end=16, margin_top=8, margin_bottom=8)
        k.add(y)

    def sure_sec(self, k, ad, alt, v, is_, yok=None):
        v = int(sayi(v, 0))
        l = [(x, (yok or _("Hiçbir zaman")) if not x else _("{0} dakika").format(x)) for x in sorted({*SURE, v})]
        return self.secim(k, ad, alt, l, v, lambda x: is_(int(x)))

    # --- Ekran
    def sayfa_ekran(self):
        g = self.taze("ekran")
        l = ekran.oku()
        acik = [e for e in l if e["acik"]]
        if not acik:
            self.satir(self.kart(g), _("Ekran bilgisi okunamadı."))
            return
        if len(acik) > 1:
            self.kart(g).add(EkranResmi(l))

        def dene(degis):
            """Uygula, 15 saniye içinde onay gelmezse geri al."""
            eski, yeni = json.loads(json.dumps(l)), json.loads(json.dumps(l))
            degis(yeni)
            if not any(e["acik"] for e in yeni):
                return
            if not ekran.uygula(yeni):
                ekran.uygula(eski)
                self.mesaj(_("Ekran bu ayarı kabul etmedi."))
            elif self.onay_say():
                ekran.sakla(ekran.oku())
            else:
                ekran.uygula(eski)
            GLib.timeout_add(500, lambda: self.sayfa_ekran() and False)
        for e in l:
            k = self.kart(g, ekran_adi(e))
            if not e["dahili"] or len(l) > 1:
                if len(l) > 1 and not (e["ana"] and e["acik"]):
                    yon = [("kapali", _("Kapalı")), ("ayni", _("Aynı görüntü")), ("sag", _("Sağında")), ("sol", _("Solunda")), ("ust", _("Üstünde")), ("alt", _("Altında"))]

                    def yer(v, ad=e["ad"]):
                        def degis(y):
                            b = next(x for x in y if x["ad"] == ad)
                            b["acik"] = v != "kapali"
                            if not b["acik"]:
                                b["ana"] = False
                                return
                            if not b["mod"]:
                                b["mod"] = b["oneri"] or next(iter(b["modlar"]), "")
                                b["hz"] = (b["modlar"].get(b["mod"]) or [60.0])[0]
                            if v == "ayni":  # İki ekranın da gösterebildiği en büyük çözünürlük
                                ana = next(x for x in y if x["ana"] and x["acik"])
                                ortak = [m for m in b["modlar"] if m in ana["modlar"]]
                                if ortak:
                                    m = max(ortak, key=lambda m: int(m.split("x")[0]) * int(m.split("x")[1]))
                                    for x in (ana, b):
                                        x["mod"], x["hz"] = m, x["modlar"][m][0]
                            ekran.diz(y, ad, v)
                        dene(degis)
                    self.secim(k, _("Yeri"), _("Ana ekrana göre"), yon, ekran.yon(l, e["ad"]), yer)
            if not e["acik"]:
                continue

            def degistir(ad=e["ad"], **d):
                def degis(y):
                    next(x for x in y if x["ad"] == ad).update(d)
                dene(degis)
            modlar = sorted(e["modlar"], key=lambda m: [-int(x) for x in m.split("x")])
            self.secim(k, _("Çözünürlük"), "", [(m, m.replace("x", " × ") + (f" ({_('önerilen')})" if m == e["oneri"] else "")) for m in modlar], e["mod"],
                       lambda m, e=e, d=degistir: d(mod=m, hz=min(e["modlar"][m], key=lambda h: (abs(h - e["hz"]) > 1, -h))))
            hz = e["modlar"].get(e["mod"], [])
            self.secim(k, _("Yenileme hızı"), _("Yüksek Hz daha akıcı görünür, daha çok pil harcar.") if e["dahili"] and max(hz or [0]) > 62 else "", [(f"{h:.2f}", f"{h:.0f} Hz" if abs(h - round(h)) < .1 else f"{h:.2f} Hz") for h in hz],
                       f"{e['hz']:.2f}", lambda v, d=degistir: d(hz=float(v)))
            self.secim(k, _("Yön"), "", [("normal", _("Yatay")), ("left", _("Dikey, sola dönük")), ("right", _("Dikey, sağa dönük")), ("inverted", _("Ters"))], e["don"], lambda v, d=degistir: d(don=v))
            if len(acik) > 1 and not e["ana"]:
                def ana_yap(ad=e["ad"]):
                    def degis(y):
                        for x in y:
                            x["ana"] = x["ad"] == ad
                    dene(degis)
                self.satir(k, _("Ana ekran"), _("Görev çubuğu burada durur"), self.dugme(_("Ana ekran yap"), ana_yap))
        k = self.kart(g, _("Görüntü"))
        i = pil.isik()
        if i:
            self.oran(k, _("Parlaklık"), "", round(i["oran"] * 100), 2, 100, 1, lambda v: pil.isik_yaz(i, v / 100), lambda v: f"%{v:.0f}", "yalin-ekran")
        if pil.pil() and any(e["dahili"] and max(e["modlar"].get(e["mod"], [0])) > 62 and ekran.tasarruf_hz(e) for e in acik):
            self.anahtar(k, _("Pildeyken 60 Hz'e in"), _("Fişi takınca seçtiğin hıza döner."), pil.secenek("hz60"), lambda v: pil.secenek("hz60", v))
        self.satir(k, _("Yazı ve simge boyutu"), _("Her şey küçük görünüyorsa"), None, None, lambda: self.sec("gorunum"))
        if shutil.which("ekran-yansit"):
            self.satir(k, _("Kablosuz ekran"), _("Görüntüyü TV'ye gönder"), None, None, lambda: subprocess.Popen(["ekran-yansit"], start_new_session=True))

    def onay_say(self):
        d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION, text=_("Görüntü düzgün mü?"))
        d.add_buttons(_("Geri al"), Gtk.ResponseType.CANCEL, _("Böyle kalsın"), Gtk.ResponseType.OK)
        d.set_default_response(Gtk.ResponseType.CANCEL)
        n = [15]

        def say():
            d.format_secondary_text(_("{0} saniye içinde onaylamazsan eskisine döner.").format(n[0]))
            n[0] -= 1
            if n[0] < 0:
                s[0] = 0
                d.response(Gtk.ResponseType.CANCEL)
                return False
            return True
        say()
        s = [GLib.timeout_add_seconds(1, say)]
        r = d.run()
        if s[0]:
            GLib.source_remove(s[0])
        d.destroy()
        return r == Gtk.ResponseType.OK

    # --- Pil
    def sayfa_guc(self):
        g = self.taze("guc")
        a = pil.Asistan()
        s = a.olc(False)
        v = {k.removeprefix("/xfce4-power-manager/"): x for k, x in kanal(PM).items()}
        yaz = lambda o, t, d: xf_yaz(PM, "/xfce4-power-manager/" + o, t, d)  # noqa: E731
        if s:
            k = self.kart(g)
            ust = self.satir(k, "", " ", None, "yalin-guc")
            ust.ad.set_attributes(Pango.AttrList.from_string("0 -1 font-desc \"Inter Semi-Bold 17\""))
            if len(a.d["gecmis"]) > 2:
                k.add(Grafik(a.d["gecmis"]))
            self.pil_kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            g.pack_start(self.pil_kutu, False, False, 0)
            self.pil_son = None

            def bak():
                if not ust.get_toplevel().is_toplevel() or not self.simdi("guc"):
                    return False  # Sayfa kapandı, ölçüm durur
                s = a.olc(False)
                if s:
                    yuz = "%" + str(s["yuzde"])
                    if s["pilde"] and a.watt:
                        ust.ad.set_text(f"{yuz}   {_('yaklaşık {0} kaldı').format(pil.sure_yaz(a.kalan()))}")
                        ust.alt.set_text(_("Şu an {0} W harcıyor").format(f"{a.watt:.1f}"))
                    else:
                        ust.ad.set_text(yuz)
                        ust.alt.set_text({"Charging": _("Şarj oluyor"), "Full": _("Dolu"), "Not charging": _("Fişte, şarj olmuyor")}.get(s["durum"], _("Fişte") if s["fis"] else "") + (f", {s['watt']:.1f} W" if s["durum"] == "Charging" and s["watt"] else ""))
                    self.pil_ciz(a, s)
                return True
            GLib.idle_add(bak)
            GLib.timeout_add_seconds(5, bak)
            k = self.kart(g, _("Tasarruf"))
            self.anahtar(k, _("Pildeyken otomatik tasarruf"), _("Fişi çekince işlemci sakinleşir, kullanılmayan parçalar uyur. Fişi takınca geri döner."), pil.secenek("oto"), lambda d: (pil.secenek("oto", d), yaz("profile-on-battery", "string", "power-saver" if d else "balanced")))
            self.anahtar(k, _("En uzun pil modu"), _("Turbo hız kapanır, ekran biraz daha kararır. Ağır işler yavaşlar."), pil.secenek("uzun"), lambda d: self.arka(lambda: pil.uzun(d)))
            if s["isik"]:
                self.anahtar(k, _("Pildeyken parlaklığı kıs"), "", pil.secenek("isik"), lambda d: pil.secenek("isik", d))
            if s["ekran"] and pil.ekran.tasarruf_hz(s["ekran"]) and max(s["ekran"]["modlar"].get(s["ekran"]["mod"], [0])) > 62:
                self.anahtar(k, _("Pildeyken 60 Hz'e in"), "", pil.secenek("hz60"), lambda d: pil.secenek("hz60", d))
            self.anahtar(k, _("Pil asistanı öneri göndersin"), _("Kullanımını bu bilgisayarda öğrenir, internete bir şey göndermez. Günde en çok üç öneri."), pil.secenek("oneri"), lambda d: pil.secenek("oneri", d))
            if pil.sinir_var():
                n = pil.sinir() or 100
                self.secim(k, _("Şarj sınırı"), _("Hep fişteysen %80 pilin ömrünü uzatır."), [(x, f"%{x}") for x in sorted({60, 80, 100, n})], n, lambda x: self.arka(lambda: pil.yardimci("sinir", x)))
            if s["saglik"]:
                self.satir(k, _("Pil sağlığı"), _("İlk günkü kapasitesinin %{0} kadarı").format(s["saglik"]) + (", " + _("{0} şarj döngüsü").format(s["cevrim"]) if s["cevrim"] else ""))
        else:
            self.satir(self.kart(g), _("Bu bilgisayarda pil yok"), _("Uyku ve ekran ayarları aşağıda."), None, "yalin-guc")
        try:
            l = self.sistem().guc()
        except GLib.Error:  # Sistem servislerine ulaşılamıyorsa sayfanın kalanı yine çalışsın
            l = {"var": [], "secili": ""}
        if l["var"]:
            self.secim(self.kart(g, _("Güç modu")), _("Şimdiki mod"), "", [(x, {"power-saver": _("Güç tasarrufu"), "balanced": _("Dengeli"), "performance": _("Performans")}.get(x, x)) for x in l["var"]], l["secili"], lambda x: pil.profil(x))

        def ekran_sure(ek, varsayilan):
            def is_(x):
                yaz("dpms-enabled", "bool", True)
                yaz(f"dpms-on-{ek}-sleep", "uint", x)
                yaz(f"dpms-on-{ek}-off", "uint", x + 1 if x else 0)
                yaz(f"blank-on-{ek}", "int", x)
            return v.get(f"blank-on-{ek}", v.get(f"dpms-on-{ek}-sleep", varsayilan)), is_
        for ek, baslik, kar, uyu in ((("battery", _("Pildeyken"), 5, 0),) if s else ()) + (("ac", _("Fişteyken") if s else _("Ekran ve uyku"), 10, 0),):
            k = self.kart(g, baslik)
            self.sure_sec(k, _("Ekran kapansın"), "", *ekran_sure(ek, kar))
            self.sure_sec(k, _("Uykuya geçsin"), _("Kullanmadığın süre"), v.get(f"inactivity-on-{ek}", uyu), lambda x, ek=ek: (yaz(f"inactivity-sleep-mode-on-{ek}", "uint", 1), yaz(f"inactivity-on-{ek}", "uint", x)))
            if s:
                self.secim(k, _("Kapak kapanınca"), "", [(1, _("Uyu")), (3, _("Kilitle")), (0, _("Ekranı kapat")), (4, _("Hiçbir şey yapma"))], int(sayi(v.get(f"lid-action-on-{ek}"), 1)), lambda x, ek=ek: yaz(f"lid-action-on-{ek}", "uint", x))
        k = self.kart(g, _("Düğmeler"))
        isler = [(3, _("Sor")), (1, _("Uyu")), (4, _("Bilgisayarı kapat")), (0, _("Hiçbir şey yapma"))]
        for o, ad, y in (("power-button-action", _("Güç düğmesi"), 3), ("sleep-button-action", _("Uyku tuşu"), 1)):
            self.secim(k, ad, "", isler, int(sayi(v.get(o), y)), lambda x, o=o: yaz(o, "uint", x))
        if s:
            self.secim(k, _("Pil bitmek üzereyken"), _("%5 kalınca"), [(1, _("Uyu")), (4, _("Bilgisayarı kapat")), (3, _("Sor")), (0, _("Hiçbir şey yapma"))], int(sayi(v.get("critical-power-action"), 1)), lambda x: (yaz("critical-power-level", "uint", 5), yaz("critical-power-action", "uint", x)))

    def pil_ciz(self, a, s):
        """Neyin harcadığı ve öneriler. Yalnız değişince yeniden çizilir ki düğme elden kaçmasın."""
        o = a.oneriler()
        pay = [round(x, 0) for x in a.paylar()] if s["pilde"] else []
        im = ([(x["kod"], x["dk"] // 5) for x in o], pay, s["pilde"])
        if im == self.pil_son:
            return
        self.pil_son = im
        self.bosalt(self.pil_kutu)
        if s["pilde"]:
            k = self.kart(self.pil_kutu, _("Neye gidiyor"))
            top = sum(a.paylar()) or 1
            for (_kod, ad), w in sorted(zip(pil.ETKEN, a.paylar()), key=lambda x: -x[1]):
                if w < .15:
                    continue
                c = Gtk.ProgressBar(fraction=min(1, w / top), width_request=170, valign=Gtk.Align.CENTER)
                y = Gtk.Box(spacing=12)
                y.add(c)
                y.add(yazi(f"{w:.1f} W", 10, width_chars=7, xalign=1))
                self.satir(k, ad, "", y)
            self.not_(k, _("Bu bilgisayarda {0} ölçümle öğrenilen tahmin.").format(a.m.n) if a.m.n >= 30 else _("Şimdilik genel tahmin. Pilde kullandıkça bu bilgisayarın gerçek değerlerini öğrenir."))
        if o:
            k = self.kart(self.pil_kutu, _("Öneriler"))
            for x in o:
                d = self.dugme(x["dugme"], lambda x=x: self.arka(lambda: pil.uygula(x["kod"]), lambda _s: setattr(self, "pil_son", None))) if x["dugme"] else None
                self.satir(k, x["ad"] + (f"  (+{pil.sure_yaz(x['dk'])})" if x["dk"] >= 3 else ""), x["alt"], d)
        self.pil_kutu.show_all()

    # --- Fare ve dokunmatik yüzey
    def sayfa_fare(self):
        g = self.taze("fare")
        v = kanal(FK)
        aygit = []
        for y in sorted(glob.glob("/sys/class/input/event*/device")):
            ad = pil.oku(y + "/name")
            yet = pil.oku(y + "/capabilities/rel"), pil.oku(y + "/capabilities/abs"), pil.oku(y + "/capabilities/key"), pil.oku(y + "/properties")
            dok = bool(int(yet[3] or "0", 16) & 1) and yet[1] not in ("", "0")  # INPUT_PROP_POINTER
            fare = int((yet[0] or "0").split()[-1], 16) & 3 == 3
            if ad and (dok or fare) and ad not in [a[0] for a in aygit]:
                aygit.append((ad, dok))
        kod = lambda ad: "".join("_" if c == " " else c for c in ad if re.match(r"[A-Za-z0-9_\- ]", c))  # noqa: E731

        def hepsine(l, oz, tur, d):
            for ad, _d in l:
                xf_yaz(FK, f"/{kod(ad)}/{oz}", tur, d)

        def deger(l, oz, yok):
            return next((v[f"/{kod(ad)}/{oz}"] for ad, _d in l if f"/{kod(ad)}/{oz}" in v), yok)
        for l, baslik, ikon in (([a for a in aygit if not a[1]], _("Fare"), "yalin-fare"), ([a for a in aygit if a[1]], _("Dokunmatik yüzey"), "yalin-fare")):
            if not l:
                continue
            dok = l[0][1]
            k = self.kart(g, baslik)
            # libinput hızı 0-10 arası tutulur, 5 ortadır
            self.oran(k, _("İmleç hızı"), ", ".join(a[0] for a in l)[:70], sayi(deger(l, "Acceleration", 5), 5), 0, 10, .5, lambda d, l=l: hepsine(l, "Acceleration", "double", f"{d:.6f}"), lambda d: f"{d:.1f}", ikon)
            self.anahtar(k, _("Doğal kaydırma"), _("Sayfa parmağını izler, telefondaki gibi") if dok else _("Tekerlek ters yönde kaydırır"), deger(l, "ReverseScrolling", "true" if dok else "false") == "true", lambda d, l=l: hepsine(l, "ReverseScrolling", "bool", d))
            self.anahtar(k, _("Sol elle kullanıyorum"), _("Sağ ve sol tuş yer değişir"), deger(l, "RightHanded", "true") == "false", lambda d, l=l: hepsine(l, "RightHanded", "bool", not d))
            if dok:
                self.anahtar(k, _("Dokununca tıkla"), "", deger(l, "Properties/libinput_Tapping_Enabled", "1") == "1", lambda d, l=l: hepsine(l, "Properties/libinput_Tapping_Enabled", "int", int(d)))
                self.anahtar(k, _("Yazarken kapat"), _("Avucun değince imleç kaçmasın"), deger(l, "Properties/libinput_Disable_While_Typing_Enabled", "1") == "1", lambda d, l=l: hepsine(l, "Properties/libinput_Disable_While_Typing_Enabled", "int", int(d)))
                self.anahtar(k, _("Dokunmatik yüzey açık"), _("Kapatırsan açmak için fare ya da klavye gerekir"), deger(l, "Properties/Device_Enabled", "1") == "1", lambda d, l=l: hepsine(l, "Properties/Device_Enabled", "int", int(d)))
        x = kanal("xsettings")
        k = self.kart(g, _("İmleç ve tıklama"))
        self.secim(k, _("İmleç boyutu"), "", [(24, _("Normal")), (32, _("Büyük")), (48, _("Çok büyük")), (64, _("En büyük"))], min((24, 32, 48, 64), key=lambda b: abs(b - sayi(x.get("/Gtk/CursorThemeSize"), 24))), lambda b: xf_yaz("xsettings", "/Gtk/CursorThemeSize", "int", b))
        self.oran(k, _("Çift tıklama süresi"), _("Yetişemiyorsan uzat"), sayi(x.get("/Net/DoubleClickTime"), 400), 200, 900, 50, lambda d: xf_yaz("xsettings", "/Net/DoubleClickTime", "int", int(d)), lambda d: f"{d / 1000:.2f} " + _("sn"))

    # --- Klavye
    def sayfa_klavye(self):
        g = self.taze("klavye")
        v = kanal("keyboards")
        k = self.kart(g, _("Yazma"))
        self.satir(k, _("Klavye düzeni"), _("Türkçe Q, F, İngilizce ve diğerleri"), None, "yalin-klavye", lambda: self.sec("dil"))
        self.anahtar(k, _("Basılı tutunca tekrarla"), "", v.get("/Default/KeyRepeat", "true") == "true", lambda d: xf_yaz("keyboards", "/Default/KeyRepeat", "bool", d))
        self.oran(k, _("Tekrar başlamadan önce"), "", sayi(v.get("/Default/KeyRepeat/Delay"), 500), 150, 1000, 50, lambda d: xf_yaz("keyboards", "/Default/KeyRepeat/Delay", "int", int(d)), lambda d: f"{d / 1000:.2f} " + _("sn"))
        self.oran(k, _("Tekrar hızı"), _("Saniyede kaç harf"), sayi(v.get("/Default/KeyRepeat/Rate"), 20), 5, 60, 1, lambda d: xf_yaz("keyboards", "/Default/KeyRepeat/Rate", "int", int(d)))
        self.anahtar(k, _("Sayı tuşları açılışta açık olsun"), "Num Lock", v.get("/Default/Numlock", "false") == "true", lambda d: (xf_yaz("keyboards", "/Default/RestoreNumlock", "bool", True), xf_yaz("keyboards", "/Default/Numlock", "bool", d)))
        kl = pil.isik("leds", "*kbd_backlight")
        if kl:
            self.oran(k, _("Klavye ışığı"), "", kl["v"], 0, kl["en"], 1, lambda d: pil.isik_yaz(kl, d / kl["en"]))

        t = kanal(TUSLAR)
        yer = {b: "custom" if any(x.startswith(f"/{b}/custom/") and not x.endswith("/override") for x in t) else "default" for b in ("commands", "xfwm4")}
        k = self.kart(g, _("Kısayollar"))
        self.satir(k, _("Yeni kısayol"), _("Bir uygulamayı ya da komutu tuşa bağla"), self.dugme(_("Ekle"), lambda: self.kisayol_ekle(t, yer)), "list-add-symbolic")
        l = []
        for o, ne in t.items():
            p = o.split("/", 3)
            if len(p) < 4 or p[2] != yer.get(p[1]) or p[3] == "override" or "/" in p[3] or not ne or ne in ("true", "false"):
                continue
            ad = PENCERE_IS.get(ne) if p[1] == "xfwm4" else next((a for b, a in KOMUT_AD if b in ne), None) or self.komut_adi(ne)
            if ad and not p[3].startswith(("XF86", "Super_L")):  # Ses, parlaklık gibi donanım tuşları herkeste aynı
                l.append((ad, tus_adi(p[3]), o, p[1], ne))
        gor = {}
        for ad, tus, o, b, ne in sorted(l, key=lambda x: (locale.strxfrm(x[0].lower()), len(x[1]))):
            gor.setdefault((ad, b, ne), []).append((tus, o))
        for (ad, b, ne), tt in gor.items():
            s = Gtk.Box(spacing=8)
            for tus, o in {t: (t, o) for t, o in reversed(tt)}.values():
                s.add(self.dugme(tus, lambda o=o, ad=ad, ne=ne: self.kisayol_degis(ad, o, ne, t, yer)))
            self.satir(k, ad, "", s)

    @staticmethod
    def komut_adi(ne):
        ilk = os.path.basename(ne.split()[0]) if ne.split() else ""
        for a in Gio.AppInfo.get_all():
            if a.get_executable() and os.path.basename(a.get_executable()) == ilk and a.should_show():
                return a.get_display_name()
        return ne if not ne.startswith("XF86") else None

    def tus_al(self, baslik, sil=False):
        """Basılan kısayolu yakalar. "" silmek, None vazgeçmek demek."""
        d = Gtk.Dialog(title=baslik, transient_for=self, modal=True, resizable=False)
        if sil:
            d.add_button(_("Kısayolu kaldır"), 1)
        d.add_button(_("Vazgeç"), Gtk.ResponseType.CANCEL)
        d.get_content_area().add(yazi(_("Yeni tuşlara birlikte bas, örneğin Ctrl+Alt+T"), 11, 500, margin=28))
        sonuc = [None]

        def bas(_w, e):
            if e.is_modifier:
                return True
            m = e.state & Gtk.accelerator_get_default_mod_mask()
            if e.keyval == Gdk.KEY_Escape and not m:
                d.response(Gtk.ResponseType.CANCEL)
                return True
            islev = Gdk.keyval_name(e.keyval) or ""
            if not m & ~Gdk.ModifierType.SHIFT_MASK and not re.match(r"(F\d+|XF86.*|Print|Pause)$", islev):
                return True  # Yalın harf kısayol olamaz: yazı yazılamaz hale gelir
            sonuc[0] = Gtk.accelerator_name(Gdk.keyval_to_lower(e.keyval), m).replace("<Control>", "<Primary>").replace("<Mod4>", "")
            d.response(Gtk.ResponseType.OK)
            return True
        d.connect("key-press-event", bas)
        d.show_all()
        z = Gdk.Display.get_default().get_default_seat()
        z.grab(d.get_window(), Gdk.SeatCapabilities.KEYBOARD, True, None, None, None)
        r = d.run()
        z.ungrab()
        d.destroy()
        return "" if r == 1 else sonuc[0] if r == Gtk.ResponseType.OK else None

    def kisayol_yaz(self, tus, b, ne, t, yer):
        """Tuş başka işe bağlıysa sorar."""
        for x in ("commands", "xfwm4"):
            o = f"/{x}/{yer[x]}/{tus}"
            if o in t and t[o] and t[o] != ne:
                d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION, buttons=Gtk.ButtonsType.OK_CANCEL, text=_("{0} zaten kullanılıyor. Yerine bu gelsin mi?").format(tus_adi(tus)))
                r = d.run()
                d.destroy()
                if r != Gtk.ResponseType.OK:
                    return False
                xf_sil(TUSLAR, o)
        xf_yaz(TUSLAR, f"/{b}/{yer[b]}/{tus}", "string", ne)
        return True

    def kisayol_degis(self, ad, o, ne, t, yer):
        tus = self.tus_al(ad, True)
        if tus is None or o.endswith("/" + tus) and tus:
            return
        if not tus or self.kisayol_yaz(tus, o.split("/")[1], ne, t, yer):
            xf_sil(TUSLAR, o)
        self.sayfa_klavye()

    def kisayol_ekle(self, t, yer):
        v = self.sor(_("Yeni kısayol"), (("ne", _("Uygulama ya da komut"), False, ""),), _("Devam"), lambda v: "" if v["ne"].strip() else _("Bir ad yaz."))
        if not v:
            return
        ne = v["ne"].strip()
        u = next((a for a in Gio.AppInfo.get_all() if a.should_show() and a.get_display_name().lower() == ne.lower()), None)
        if u:
            ne = "gtk-launch " + u.get_id()
        elif not shutil.which(ne.split()[0]):
            self.mesaj(_("Böyle bir uygulama ya da komut bulunamadı."))
            return
        tus = self.tus_al(v["ne"].strip())
        if tus and self.kisayol_yaz(tus, "commands", ne, t, yer):
            self.sayfa_klavye()

    # --- Erişilebilirlik
    def sayfa_erisim(self):
        g = self.taze("erisim")
        v = kanal("accessibility")

        def anahtar(k, o, ad, alt):
            self.anahtar(k, ad, alt, v.get(o) == "true", lambda d: xf_yaz("accessibility", o, "bool", d))
        k = self.kart(g, _("Görme"))
        self.satir(k, _("Yazı boyutu ve karşıtlık"), _("Görünüm sayfasında"), None, "yalin-gorunum", lambda: self.sec("gorunum"))
        self.satir(k, _("İmleç boyutu"), _("Fare sayfasında"), None, "yalin-fare", lambda: self.sec("fare"))
        if shutil.which("orca"):
            self.satir(k, _("Ekran okuyucu"), _("Ekrandakileri sesli okur"), self.dugme(_("Başlat"), lambda: subprocess.Popen(["orca"], start_new_session=True)))
        k = self.kart(g, _("Klavye"))
        anahtar(k, "/StickyKeys", _("Yapışkan tuşlar"), _("Ctrl, Alt ve Shift'e tek tek basılabilir, birlikte tutmak gerekmez"))
        anahtar(k, "/SlowKeys", _("Yavaş tuşlar"), _("Tuş ancak biraz basılı tutulunca sayılır"))
        self.oran(k, _("Basılı tutma süresi"), "", sayi(v.get("/SlowKeys/Delay"), 100), 50, 1000, 50, lambda d: xf_yaz("accessibility", "/SlowKeys/Delay", "int", int(d)), lambda d: f"{d / 1000:.2f} " + _("sn"))
        anahtar(k, "/BounceKeys", _("Titreme önleme"), _("Aynı tuşa istemeden üst üste basınca tek sayılır"))
        self.oran(k, _("Yok sayma süresi"), "", sayi(v.get("/BounceKeys/Delay"), 100), 50, 1000, 50, lambda d: xf_yaz("accessibility", "/BounceKeys/Delay", "int", int(d)), lambda d: f"{d / 1000:.2f} " + _("sn"))
        k = self.kart(g, _("Fare"))
        anahtar(k, "/MouseKeys", _("İmleci klavyeyle oynat"), _("Sağdaki sayı tuşları fare olur, 5 tıklar"))

    # --- Pencereler
    def sayfa_pencere(self):
        g = self.taze("pencere")
        v = {a.removeprefix("/general/"): b for a, b in kanal("xfwm4").items()}
        yaz = lambda o, t, d: xf_yaz("xfwm4", "/general/" + o, t, d)  # noqa: E731
        k = self.kart(g, _("Düğmeler"))
        d = v.get("button_layout", "O|HMC")
        self.secim(k, _("Düğmelerin yeri"), _("Küçült, büyüt, kapat"), [("sag", _("Sağda")), ("sol", _("Solda"))], "sol" if "C" in d.split("|")[0] else "sag", lambda x: yaz("button_layout", "string", "CHM|O" if x == "sol" else "O|HMC"))
        self.secim(k, _("Başlığa çift tıklayınca"), "", [("maximize", _("Büyüt")), ("hide", _("Küçült")), ("shade", _("Yalnız başlık kalsın")), ("none", _("Hiçbir şey yapma"))], v.get("double_click_action", "maximize"), lambda x: yaz("double_click_action", "string", x))
        k = self.kart(g, _("Davranış"))
        self.secim(k, _("Pencere seçmek için"), "", [("true", _("Tıkla")), ("false", _("Fareyi üstüne getir"))], v.get("click_to_focus", "true"), lambda x: yaz("click_to_focus", "bool", x == "true"))
        self.anahtar(k, _("Kenara sürükleyince yanaştır"), _("Sola ya da sağa değince yarım ekran olur"), v.get("tile_on_move", "true") == "true", lambda x: yaz("tile_on_move", "bool", x))
        self.anahtar(k, _("Birbirine yapış"), _("Taşırken öbür pencerelerin kenarına oturur"), v.get("snap_to_windows", "false") == "true", lambda x: yaz("snap_to_windows", "bool", x))
        self.anahtar(k, _("Yeni pencere öne gelsin"), "", v.get("focus_new", "true") == "true", lambda x: yaz("focus_new", "bool", x))
        k = self.kart(g, _("Çalışma alanları"))
        self.secim(k, _("Kaç tane"), _("Ctrl+Alt+← ve → ile geçilir"), [(n, str(n)) for n in range(1, 9)], int(sayi(v.get("workspace_count"), 1)), lambda x: yaz("workspace_count", "int", x))
        self.anahtar(k, _("Alt+Tab bütün alanları göstersin"), "", v.get("cycle_workspaces", "false") == "true", lambda x: yaz("cycle_workspaces", "bool", x))

    # --- Açılışta çalışanlar
    def sayfa_acilis(self):
        g = self.taze("acilis")
        ev = os.path.join(GLib.get_user_config_dir(), "autostart")

        def oku(y):
            f = GLib.KeyFile()
            f.load_from_file(y, GLib.KeyFileFlags.KEEP_TRANSLATIONS)
            return f

        def al(f, a, yok=""):
            try:
                return f.get_locale_string("Desktop Entry", a, None) if a == "Name" else f.get_string("Desktop Entry", a)
            except GLib.Error:
                return yok
        l = {}
        for d in ("/etc/xdg/autostart", ev):
            for y in sorted(glob.glob(f"{d}/*.desktop")):
                try:
                    l[os.path.basename(y)] = (y, oku(y))
                except GLib.Error:
                    pass
        benim, sistem = [], []
        for kod, (y, f) in l.items():
            yal, degil = al(f, "OnlyShowIn").split(";"), al(f, "NotShowIn").split(";")
            if yal != [""] and "XFCE" not in yal or "XFCE" in degil:
                continue
            (benim if y.startswith(ev) and not os.path.exists(f"/etc/xdg/autostart/{kod}") else sistem).append((al(f, "Name", kod), kod, y, f))

        def cevir(kod, y, acik):
            """Sistem kaydına dokunmaz: kullanıcının klasöründe Hidden=true olan bir eş durur."""
            hedef = os.path.join(ev, kod)
            f = oku(y)
            f.set_boolean("Desktop Entry", "Hidden", not acik)
            os.makedirs(ev, exist_ok=True)
            f.save_to_file(hedef)

        def sil(y):
            os.unlink(y)
            self.sayfa_acilis()
        k = self.kart(g, _("Eklediklerin"))
        for ad, kod, y, f in sorted(benim, key=lambda x: locale.strxfrm(x[0].lower())):
            s = Gtk.Box(spacing=10)
            a = Gtk.Switch(active=al(f, "Hidden") != "true", valign=Gtk.Align.CENTER)
            a.connect("notify::active", lambda w, _p, kod=kod, y=y: cevir(kod, y, w.get_active()))
            s.add(a)
            s.add(self.dugme(_("Sil"), lambda y=y: sil(y)))
            self.satir(k, ad, "", s, al(f, "Icon") or None)
        self.satir(k, _("Uygulama ekle"), _("Oturum açılınca kendiliğinden başlasın"), None, "list-add-symbolic", self.acilis_ekle)
        gor = [x for x in sistem if al(x[3], "NoDisplay") != "true" and not re.match(r"dagitim-|yalin-|xfce|xfsettingsd|xfce4|polkit|picom|at-spi|gnome-keyring|snap-userd", x[1])]  # Masaüstünün kendi parçaları kapatılmasın
        if gor:
            k = self.kart(g, _("Sistemle gelenler"))
            self.not_(k, _("Ne olduğunu bilmiyorsan açık bırak."))
            for ad, kod, y, f in sorted(gor, key=lambda x: locale.strxfrm(x[0].lower())):
                self.anahtar(k, ad, "", al(f, "Hidden") != "true", lambda v, kod=kod, y=y: cevir(kod, y, v))

    def uygulama_sec(self, baslik, l=None):
        """Aranabilir uygulama listesi. Seçileni döner."""
        d = Gtk.Dialog(title=baslik, transient_for=self, modal=True)
        d.add_buttons(_("Vazgeç"), Gtk.ResponseType.CANCEL, _("Seç"), Gtk.ResponseType.OK)
        d.set_default_size(420, 480)
        ara, lb = Gtk.SearchEntry(margin=10), Gtk.ListBox()
        for a in sorted(l or [x for x in Gio.AppInfo.get_all() if x.should_show()], key=lambda a: locale.strxfrm(a.get_display_name().lower())):
            r = Gtk.ListBoxRow()
            r.uyg = a
            k = Gtk.Box(spacing=12, margin=7)
            i = Gtk.Image.new_from_gicon(a.get_icon() or Gio.ThemedIcon.new("application-x-executable"), Gtk.IconSize.DND)
            i.set_pixel_size(24)
            k.add(i)
            k.add(yazi(a.get_display_name(), 10.5))
            r.add(k)
            lb.add(r)
        lb.set_filter_func(lambda r: ara.get_text().lower() in r.uyg.get_display_name().lower())
        ara.connect("search-changed", lambda *_x: lb.invalidate_filter())
        lb.connect("row-activated", lambda *_x: d.response(Gtk.ResponseType.OK))
        lb.set_activate_on_single_click(False)
        k = Gtk.ScrolledWindow(vexpand=True)
        k.add(lb)
        d.get_content_area().add(ara)
        d.get_content_area().add(k)
        d.show_all()
        r = lb.get_selected_row() if d.run() == Gtk.ResponseType.OK else None
        d.destroy()
        return r.uyg if r else None

    def acilis_ekle(self):
        a = self.uygulama_sec(_("Açılışta çalışacak uygulama"))
        if a and a.get_filename():
            ev = os.path.join(GLib.get_user_config_dir(), "autostart")
            os.makedirs(ev, exist_ok=True)
            shutil.copyfile(a.get_filename(), os.path.join(ev, a.get_id()))
            self.sayfa_acilis()

    # --- Dosya türleri
    def sayfa_tur(self):
        g = self.taze("tur")
        k = self.kart(g)
        ara = Gtk.SearchEntry(placeholder_text=_("Uzantı ya da tür ara: pdf, zip, resim"), width_chars=30)
        self.satir(k, _("Dosya türü"), _("Hangi uygulamayla açılacağını değiştir"), ara, "yalin-uygulama")
        k = self.kart(g)
        sik = ("application/pdf", "text/plain", "text/html", "image/jpeg", "image/png", "image/svg+xml", "video/mp4", "video/x-matroska", "audio/mpeg", "application/zip", "application/vnd.rar", "application/x-7z-compressed",
               "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/vnd.openxmlformats-officedocument.presentationml.presentation",
               "application/vnd.debian.binary-package", "application/x-ms-dos-executable", "text/csv", "application/json", "text/x-python", "inode/directory")
        uz = {}
        try:
            with open("/usr/share/mime/globs2", encoding="utf-8") as f:
                for x in f:
                    p = x.strip().split(":")
                    if len(p) >= 3 and p[2].startswith("*."):
                        uz.setdefault(p[1], []).append(p[2][2:])
        except OSError:
            pass

        def ciz(*_x):
            self.bosalt(k)
            a = ara.get_text().strip().lower().lstrip(".*")
            l = [t for t in Gio.content_types_get_registered() if a in " ".join(uz.get(t, [])).split() or len(a) > 2 and a in (Gio.content_type_get_description(t) or "").lower()] if a else sik
            for t in sorted(l, key=lambda t: a not in uz.get(t, []))[:25] if a else l:
                v = Gio.AppInfo.get_default_for_type(t, False)
                self.satir(k, tur_adi(t), " ".join("." + x for x in uz.get(t, [])[:5]), self.dugme(v.get_display_name() if v else _("Seç"), lambda t=t: sec(t)))
            if not l:
                self.satir(k, _("Bulunamadı."))
            k.show_all()

        def sec(t):
            l = Gio.AppInfo.get_recommended_for_type(t)
            a = self.uygulama_sec(tur_adi(t), l if len(l) > 1 else None)
            if a:
                try:
                    a.set_as_default_for_type(t)
                except GLib.Error as h:
                    self.mesaj(h.message)
                ciz()
        ara.connect("search-changed", ciz)
        ciz()
