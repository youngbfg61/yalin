#!/usr/bin/python3
"""Pencere ve uygulama temalarını, açılış ekranı görsellerini üretir.
Kullanım: tema.py <paket-kökü> <logo.svg>"""
import os
import subprocess
import sys

from renkler import AILELER

KOK, LOGO = sys.argv[1], sys.argv[2]


def yaz(yol, metin):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


def png(yol, g, y, icerik):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{g}" height="{y}">{icerik}</svg>'
    subprocess.run(["rsvg-convert", "-o", yol], input=svg.encode(), check=True)


def karistir(a, b, o):
    """a rengine b renginden o oranında kat."""
    x, z = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(p + (q - p) * o):02x}" for p, q in zip(x, z))


def zemin_rengi(koyu, v, panel):
    return karistir("#23272a", panel, .35) if koyu else karistir("#f4f4f2", v, .035)


def okunur(v, en_az=4.5):
    """Üstüne beyaz yazı gelecek vurgu rengi: karşıtlık yetene kadar koyulaştır."""
    def isik(c):
        x = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(k * (y / 12.92 if y <= .03928 else ((y + .055) / 1.055) ** 2.4) for k, y in zip((.2126, .7152, .0722), x))
    while 1.05 / (isik(v) + .05) < en_az:
        v = karistir(v, "#000000", .04)
    return v


def gtk(koyu, v, panel):
    v = okunur(v)
    taban = "gtk-contained-dark.css" if koyu else "gtk-contained.css"
    zemin = zemin_rengi(koyu, v, panel)
    kutu = karistir("#1b1e20", panel, .3) if koyu else "#ffffff"
    yazi = "#eceeed" if koyu else "#23282a"
    cizgi = karistir(zemin, yazi, .2)
    soluk = karistir(zemin, yazi, .62)
    dugme = karistir(zemin, "#ffffff", .07 if koyu else .75)
    ustu = karistir(v, "#ffffff", .12)
    baglanti = karistir(v, "#ffffff", .4) if koyu else v
    return f'''@import url("resource:///org/gtk/libgtk/theme/Adwaita/{taban}");
@define-color theme_bg_color {zemin};
@define-color theme_fg_color {yazi};
@define-color theme_base_color {kutu};
@define-color theme_text_color {yazi};
@define-color theme_selected_bg_color {v};
@define-color theme_selected_fg_color #ffffff;
@define-color borders {cizgi};
@define-color insensitive_fg_color {karistir(zemin, yazi, .45)};

window.background, .background, dialog, messagedialog {{ background-color: {zemin}; color: {yazi}; }}
.view, textview text, iconview, treeview.view {{ background-color: {kutu}; color: {yazi}; }}
menu, .menu, popover.background {{ background-color: {karistir(kutu, zemin, .3)}; border-radius: 10px; border: 1px solid {cizgi}; padding: 5px; }}
menu menuitem, .menu menuitem {{ border-radius: 6px; padding: 5px 8px; }}
.sidebar, placessidebar list, stacksidebar list {{ background-color: {karistir(zemin, yazi, .04)}; }}

*:selected, selection, .view:selected, .view:selected:focus, treeview.view:selected,
textview text selection, entry selection, label selection, iconview:selected, flowboxchild:selected,
row:selected, row.activatable:selected, row.activatable:selected:hover, row.activatable:selected:active, menuitem:hover, menu menuitem:hover {{ background-color: {v}; color: #ffffff; }}
treeview.view:selected:backdrop, .view:selected:backdrop {{ background-color: {karistir(v, zemin, .35)}; }}

button:not(.titlebutton):not(.flat) {{ background-image: none; background-color: {dugme}; border: 1px solid {cizgi};
  border-radius: 8px; box-shadow: none; text-shadow: none; color: {yazi}; padding: 5px 12px; }}
button.image-button:not(.titlebutton):not(.flat) {{ padding: 5px 7px; }}
.linked > button:not(:first-child) {{ border-top-left-radius: 0; border-bottom-left-radius: 0; }}
.linked > button:not(:last-child) {{ border-top-right-radius: 0; border-bottom-right-radius: 0; border-right-width: 0; }}
button:not(.titlebutton):hover {{ background-image: none; background-color: {karistir(dugme, v, .14)}; }}
button:not(.titlebutton):active, button:not(.titlebutton):checked {{ background-image: none; background-color: {karistir(dugme, v, .3)}; }}
button:not(.titlebutton):disabled {{ color: {karistir(zemin, yazi, .45)}; background-color: {zemin}; }}
button.suggested-action:not(.flat) {{ background-color: {v}; border-color: {v}; color: #ffffff; }}
button.suggested-action:not(.flat):hover {{ background-color: {ustu}; }}
button.suggested-action:not(.flat):disabled {{ background-color: {karistir(v, zemin, .6)}; border-color: transparent; color: {karistir(zemin, yazi, .5)}; }}
button:focus {{ outline-color: {v}; }}

entry, spinbutton {{ background-image: none; background-color: {kutu}; border-color: {cizgi}; border-radius: 8px; color: {yazi}; box-shadow: none; }}
entry:focus, spinbutton:focus {{ border-color: {v}; box-shadow: inset 0 0 0 1px {v}; }}
check:checked, radio:checked, check:indeterminate {{ background-image: none; background-color: {v}; border-color: {v}; color: #ffffff; }}
switch:checked {{ background-image: none; background-color: {v}; border-color: {v}; }}
scale highlight, progressbar progress, levelbar block.filled {{ background-image: none; background-color: {v}; border-color: {v}; }}
scale value {{ color: {soluk}; }}
link, *:link, button.link, button.link label {{ color: {baglanti}; }}
notebook > header {{ background-color: {karistir(zemin, yazi, .06)}; border-color: {cizgi}; }}
notebook > header tab:checked, notebook > header.top > tabs > tab:checked {{ box-shadow: inset 0 -3px {v}; }}
stackswitcher button:not(.titlebutton):not(.flat):checked, buttonbox.linked button.radio:not(.titlebutton):not(.flat):checked,
stackswitcher button:not(.titlebutton):not(.flat):checked:backdrop {{ background-color: {v}; border-color: {v}; color: #ffffff; }}
/* Seçili kart: dolu blok yerine hafif renk ve çerçeve */
flowbox flowboxchild {{ border-radius: 12px; border: 2px solid transparent; }}
flowbox flowboxchild:selected, flowbox flowboxchild:selected:backdrop {{ background-color: {karistir(zemin, v, .16)}; border-color: {v}; color: {yazi}; }}
/* Arka plandaki pencereler Adwaita renklerine dönmesin */
window.background:backdrop, .background:backdrop, dialog:backdrop {{ background-color: {zemin}; color: {yazi}; }}
.view:backdrop, textview text:backdrop, iconview:backdrop, treeview.view:backdrop, entry:backdrop {{ background-color: {kutu}; color: {yazi}; }}
.sidebar:backdrop, placessidebar list:backdrop {{ background-color: {karistir(zemin, yazi, .04)}; }}
button:not(.titlebutton):not(.flat):backdrop {{ background-image: none; background-color: {dugme}; border-color: {cizgi}; color: {soluk}; }}
button.suggested-action:not(.flat):backdrop {{ background-color: {v}; color: #ffffff; }}
check:checked:backdrop, radio:checked:backdrop, switch:checked:backdrop {{ background-image: none; background-color: {v}; border-color: {v}; }}
.view:selected:backdrop, treeview.view:selected:backdrop, row:selected:backdrop {{ background-color: {karistir(v, zemin, .3)}; color: #ffffff; }}
headerbar:backdrop {{ background-image: none; background-color: {zemin}; }}
headerbar {{ background-image: none; background-color: {zemin}; color: {yazi}; border-color: {karistir(zemin, yazi, .1)}; box-shadow: none; }}
headerbar .title, headerbar .subtitle, headerbar button.titlebutton {{ color: {yazi}; text-shadow: none; -gtk-icon-shadow: none; }}
tooltip.background {{ background-color: {panel}; border-radius: 8px; }}
tooltip * {{ color: #f2f4f3; }}

.xfce4-panel.background {{ background-color: alpha({panel}, .9); color: #f2f4f3; border: none; }}
.xfce4-panel button:not(.titlebutton) {{ background-color: transparent; border: none; border-radius: 9px; margin: 3px 1px; padding: 0 5px; color: #f2f4f3; }}
.xfce4-panel #clock-button:not(.titlebutton), .xfce4-panel .clock button:not(.titlebutton) {{ padding: 0 12px; }}
.xfce4-panel .tasklist button:not(.titlebutton) box {{ padding: 0 6px; }}
.xfce4-panel button:not(.titlebutton):hover {{ background-color: alpha(#ffffff, .12); }}
.xfce4-panel button:not(.titlebutton):checked, .xfce4-panel button:not(.titlebutton):active {{ background-color: alpha(#ffffff, .16); }}
.xfce4-panel .tasklist button:not(.titlebutton):checked {{ background-color: alpha({karistir(v, "#ffffff", .3)}, .32); box-shadow: none; }}
.xfce4-panel .tasklist button:not(.titlebutton) {{ padding: 0 10px; }}
XfdesktopIconView.view {{ background: transparent; color: #ffffff; text-shadow: 0 1px 3px rgba(0,0,0,.85); }}
/* Xfce 4.20: simge yazısı ayrı bir hücredir, temanın beyaz zeminini almasın */
XfdesktopIconView.view.cell, XfdesktopIconView.view.label {{ background: transparent; color: #ffffff; text-shadow: 0 1px 3px rgba(0,0,0,.85); }}
XfdesktopIconView.view.cell:selected, XfdesktopIconView.view.label:selected {{ background: alpha({v}, .85); }}
XfdesktopIconView.view:active {{ background: alpha({v}, .7); }}
#XfceNotifyWindow {{ background-color: alpha({panel}, .96); border-radius: 14px; border: none; box-shadow: none; }}
#XfceNotifyWindow label {{ color: #f2f4f3; }}
#XfceNotifyWindow button:not(.titlebutton) {{ background-color: alpha(#ffffff, .14); border: none; color: #ffffff; }}

#login_window, #panel_window {{ background-color: alpha({panel}, .94); color: #f2f4f3; border: none; }}
#login_window {{ border-radius: 22px; border: 1px solid rgba(255,255,255,.16); box-shadow: 0 8px 30px rgba(0,0,0,.35); }}
#login_window infobar, #login_window infobar > revealer > box, #login_window infobar:backdrop, #login_window infobar:backdrop > revealer > box {{ background-image: none; background-color: transparent; border: none; box-shadow: none; }}
#login_window entry {{ border-radius: 20px; min-height: 40px; padding: 0 14px; }}
#login_window button:not(.titlebutton):not(.flat), #login_window button:not(.titlebutton):not(.flat):backdrop {{ border-radius: 20px; padding: 8px 18px; }}
#login_window label, #panel_window label, #panel_window menuitem {{ color: #f2f4f3; }}
#login_window infobar, #login_window infobar > revealer > box, #login_window infobar:backdrop, #login_window infobar:backdrop > revealer > box {{ background-image: none; background-color: transparent; border: none; box-shadow: none; }}
#login_window entry {{ background-color: alpha(#ffffff, .12); color: #ffffff; border-color: alpha(#ffffff, .25); }}
/* Kilit ekranı: koyu kutudaki düğmeler */
.lightdm-gtk-greeter button:not(.titlebutton):not(.flat), .lightdm-gtk-greeter button:not(.titlebutton):not(.flat):backdrop {{ background-color: alpha(#ffffff, .14); border-color: alpha(#ffffff, .28); color: #ffffff; }}
.lightdm-gtk-greeter button:not(.titlebutton):not(.flat):hover {{ background-color: alpha(#ffffff, .24); }}
.lightdm-gtk-greeter button:not(.titlebutton):not(.flat):disabled {{ background-color: alpha(#ffffff, .06); color: alpha(#ffffff, .55); }}
.lightdm-gtk-greeter button:not(.titlebutton) label {{ color: inherit; }}
#buttonbox_frame, #content_frame {{ background: transparent; border: none; padding-bottom: 16px; }}
'''


def pencere(dizin, koyu, v, panel):
    """xfwm4 pencere çerçevesi: pencereyle aynı renkte başlık, yuvarlak köşe, ince kenar."""
    H, K = 34, 11
    zemin = zemin_rengi(koyu, v, panel)
    yazi = "#eceeed" if koyu else "#23282a"
    pasif = karistir(zemin, yazi, .5)
    for durum, cizgi in (("active", karistir(zemin, yazi, .26)), ("inactive", karistir(zemin, yazi, .17))):
        for i in range(1, 6):
            png(f"{dizin}/title-{i}-{durum}.png", 8, H, f'<rect width="8" height="{H}" fill="{zemin}"/><rect width="8" height="1" fill="{cizgi}"/>')
        # xfwm4 köşeyi tek bitlik maskeyle keser: dış hat yumuşatılmaz, iç hat onun üstünde yumuşar
        def kose(m):
            return (f'<g{m}><path shape-rendering="crispEdges" d="M0 {H}V{K}A{K} {K} 0 0 1 {K} 0H12V{H}Z" fill="{cizgi}"/>'
                    f'<path d="M1 {H}V{K}A{K - 1} {K - 1} 0 0 1 {K} 1H12V{H}Z" fill="{zemin}"/></g>')
        png(f"{dizin}/top-left-{durum}.png", 12, H, kose(""))
        png(f"{dizin}/top-right-{durum}.png", 12, H, kose(' transform="matrix(-1 0 0 1 12 0)"'))
        for yer, g, y in (("left", 1, 8), ("right", 1, 8), ("bottom", 8, 1), ("bottom-left", 8, 1), ("bottom-right", 8, 1)):
            png(f"{dizin}/{yer}-{durum}.png", g, y, f'<rect width="{g}" height="{y}" fill="{cizgi}"/>')
    sekil = {
        "close": "M11 12L19 20M19 12L11 20", "hide": "M10.5 17H19.5", "maximize": "M11 12H19V20H11Z",
        "maximize-toggled": "M10.5 14H17V20.5H10.5ZM13 14V11.5H19.5V18H17", "menu": "M10 13H20M10 16H20M10 19H20",
        "shade": "M11 18L15 14L19 18", "shade-toggled": "M11 14L15 18L19 14",
        "stick": "M15 12V20M11 16H19", "stick-toggled": "M11 16H19"}
    for ad, d in sekil.items():
        for durum in ("active", "inactive", "prelight", "pressed"):
            daire, c = "", pasif if durum == "inactive" else yazi
            if durum in ("prelight", "pressed"):
                r = "#d1453b" if ad == "close" else karistir(zemin, yazi, .14)
                daire = f'<circle cx="16" cy="17" r="12" fill="{karistir(r, "#000000", .18) if durum == "pressed" else r}"/>'
                c = "#ffffff" if ad == "close" else yazi
            png(f"{dizin}/{ad}-{durum}.png", 32, H, f'<rect width="32" height="{H}" fill="{zemin}"/><rect width="32" height="1" fill="{karistir(zemin, yazi, .17 if durum == "inactive" else .26)}"/>{daire}'
                f'<path transform="translate(1 1)" d="{d}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    yaz(f"{dizin}/themerc", f"""active_text_color={yazi}
inactive_text_color={pasif}
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=0
title_vertical_offset_inactive=0
button_layout=|HMC
button_offset=12
button_spacing=0
full_width_title=true
title_horizontal_offset=6
maximized_offset=0
show_app_icon=false
shadow_opacity=55
shadow_delta_y=-2
""")


for kod, (ad, acik, koyu_v, panel, _) in AILELER.items():
    for koyu in (False, True):
        tema = f"{KOK}/usr/share/themes/Yalin-{kod}" + ("-koyu" if koyu else "")
        v = koyu_v if koyu else acik
        p = karistir(panel, "#000000", .35) if koyu else panel
        yaz(f"{tema}/index.theme", f"[Desktop Entry]\nType=X-GNOME-Metatheme\nName={ad}{' Koyu' if koyu else ''}\n"
            f"[X-GNOME-Metatheme]\nGtkTheme={os.path.basename(tema)}\n")
        yaz(f"{tema}/gtk-3.0/gtk.css", gtk(koyu, v, p))
        z, y = ("#2a2f31", "#eceeed") if koyu else ("#f4f4f2", "#23282a")
        yaz(f"{tema}/gtk-2.0/gtkrc", f'style "d" {{\n bg[NORMAL]="{z}"\n fg[NORMAL]="{y}"\n text[NORMAL]="{y}"\n '
            f'base[NORMAL]="{"#1d2021" if koyu else "#ffffff"}"\n bg[SELECTED]="{v}"\n base[SELECTED]="{v}"\n'
            f' bg[PRELIGHT]="{karistir(z, v, .25)}"\n fg[PRELIGHT]="{y}"\n xthickness=3\n ythickness=3\n}}\nclass "GtkWidget" style "d"\n')
        pencere(f"{tema}/xfwm4", koyu, v, p)

# --- açılış menüsü (GRUB)
G = f"{KOK}/usr/share/grub/themes/dagitim"
os.makedirs(G, exist_ok=True)
subprocess.run(["rsvg-convert", "-w", "112", LOGO, "-o", f"{G}/logo.png"], check=True)
png(f"{G}/zemin.png", 1920, 1080, '<rect width="1920" height="1080" fill="#0d2420"/>')
for ek, x in (("w", 0), ("c", 8), ("e", 16)):
    kes = f'<svg width="8" height="44" viewBox="{x} 0 8 44"><rect width="24" height="44" rx="8" fill="#2b7f71"/></svg>'
    png(f"{G}/secili_{ek}.png", 8, 44, kes)
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
for boy in (16, 20):
    subprocess.run(["grub-mkfont", "-s", str(boy), "-r", "0x20-0x17F,0x2013-0x2026,0x2190-0x2193", "-n", "Yalin",
                    "-o", f"{G}/yalin{boy}.pf2", font], check=True)
yaz(f"{G}/theme.txt", '''title-text: ""
desktop-image: "zemin.png"
desktop-color: "#0d2420"
terminal-font: "Yalin Regular 16"
terminal-left: "10%"
terminal-top: "10%"
terminal-width: "80%"
terminal-height: "80%"

+ image { left = 50%-56 top = 14% width = 112 height = 112 file = "logo.png" }
+ boot_menu {
  left = 50%-280
  top = 38%
  width = 560
  height = 40%
  item_font = "Yalin Regular 20"
  item_color = "#b9c9c4"
  selected_item_color = "#ffffff"
  selected_item_pixmap_style = "secili_*.png"
  item_height = 44
  item_padding = 16
  item_spacing = 6
  item_icon_space = 0
  icon_width = 0
  icon_height = 0
  scrollbar = false
}
+ progress_bar {
  id = "__timeout__"
  left = 50%-280
  top = 84%
  width = 560
  height = 22
  font = "Yalin Regular 16"
  text = "@TIMEOUT_NOTIFICATION_SHORT@"
  text_color = "#dfe8e5"
  fg_color = "#2b7f71"
  bg_color = "#17352f"
  border_color = "#17352f"
}
''')

# --- yükleme ekranı (Plymouth)
P = f"{KOK}/usr/share/plymouth/themes/dagitim"
os.makedirs(P, exist_ok=True)
subprocess.run(["rsvg-convert", "-w", "148", LOGO, "-o", f"{P}/logo.png"], check=True)
png(f"{P}/yol.png", 240, 6, '<rect width="240" height="6" rx="3" fill="#1f463e"/>')
png(f"{P}/dolu.png", 240, 6, '<rect width="240" height="6" rx="3" fill="#56b7a4"/>')
png(f"{P}/kutu.png", 360, 48, '<rect x="1" y="1" width="358" height="46" rx="10" fill="#17352f" stroke="#2b7f71" stroke-width="2"/>')
png(f"{P}/nokta.png", 12, 12, '<circle cx="6" cy="6" r="5" fill="#f2f4f3"/>')
yaz(f"{P}/dagitim.plymouth", """[Plymouth Theme]
Name=__AD__
Description=__AD__ yükleme ekranı
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/dagitim
ScriptFile=/usr/share/plymouth/themes/dagitim/dagitim.script
""")
yaz(f"{P}/dagitim.script", r'''Window.SetBackgroundTopColor(0.051, 0.141, 0.125);
Window.SetBackgroundBottomColor(0.051, 0.141, 0.125);
ox = Window.GetX() + Window.GetWidth() / 2;
oy = Window.GetY() + Window.GetHeight() / 2;

logo = Sprite(Image("logo.png"));
logo.SetX(ox - 74);
logo.SetY(oy - 130);

yol = Sprite(Image("yol.png"));
yol.SetX(ox - 120);
yol.SetY(oy + 70);
dolu_resim = Image("dolu.png");
dolu = Sprite();
dolu.SetX(ox - 120);
dolu.SetY(oy + 70);
dolu.SetZ(5);

ilerleme = 0;
gosterilen = 0;
eski = 0;
sorgu = 0;
kare = 0;

# Ekran sürücüsü açılış ortasında değişince (UEFI'de olağan) yeni ekran boş gelir.
# Zemin rengini yeniden vermek her şeyi baştan çizdirir.
fun ciz() {
    kare++;
    if (kare >= 25) {
        kare = 0;
        Window.SetBackgroundTopColor(0.051, 0.141, 0.125);
        Window.SetBackgroundBottomColor(0.051, 0.141, 0.125);
    }
    if (sorgu) return;
    if (gosterilen < ilerleme) gosterilen += (ilerleme - gosterilen) * 0.08;
    g = Math.Int(240 * gosterilen);
    if (g < 6) g = 6;
    if (g > 240) g = 240;
    if (g != eski) {
        dolu.SetImage(dolu_resim.Scale(g, 6));
        eski = g;
    }
}
Plymouth.SetRefreshFunction(ciz);

fun ilerle(sure, oran) { if (oran > ilerleme) ilerleme = oran; }
Plymouth.SetBootProgressFunction(ilerle);

yazi = Sprite();
fun yazi_goster(metin, y) {
    r = Image.Text(metin, 0.87, 0.91, 0.90);
    yazi.SetImage(r);
    yazi.SetX(ox - r.GetWidth() / 2);
    yazi.SetY(y);
    yazi.SetOpacity(1);
}

# Şifreli diskte parola
kutu = Sprite();
fun parola(istem, adet) {
    global.sorgu = 1;
    yol.SetOpacity(0);
    dolu.SetOpacity(0);
    yazi_goster("Disk parolasını yaz", oy + 48);
    kutu.SetImage(Image("kutu.png"));
    kutu.SetX(ox - 180);
    kutu.SetY(oy + 84);
    kutu.SetOpacity(1);
    for (i = 0; i < 20; i++) {
        if (!noktalar[i]) {
            noktalar[i] = Sprite(Image("nokta.png"));
            noktalar[i].SetX(ox - 160 + i * 16);
            noktalar[i].SetY(oy + 102);
            noktalar[i].SetZ(10);
        }
        if (i < adet) noktalar[i].SetOpacity(1); else noktalar[i].SetOpacity(0);
    }
}
Plymouth.SetDisplayPasswordFunction(parola);

fun normal() {
    global.sorgu = 0;
    kutu.SetOpacity(0);
    yazi.SetOpacity(0);
    yol.SetOpacity(1);
    dolu.SetOpacity(1);
    for (i = 0; i < 20; i++) if (noktalar[i]) noktalar[i].SetOpacity(0);
}
Plymouth.SetDisplayNormalFunction(normal);

fun mesaj(metin) { yazi_goster(metin, oy + 110); }
Plymouth.SetMessageFunction(mesaj);
fun mesaj_gizle(metin) { yazi.SetOpacity(0); }
Plymouth.SetHideMessageFunction(mesaj_gizle);
''')
