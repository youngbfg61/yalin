#!/usr/bin/python3
"""Yalın simge takımı: canlı renkli, yuvarlak köşeli karolar. Kullanım: simgeler.py PAKET_KÖKÜ LOGO.svg
Sadece sistemin kendi uygulamaları çizilir. Firefox gibi uygulamalar kendi logosunu, klasörler elementary-xfce'yi kullanır."""
import colorsys
import os
import re
import sys

from renkler import AILELER

B = "#ffffff"


def karo(a, b, ic, id_="g"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><defs>
<linearGradient id="{id_}" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity=".06"/></linearGradient></defs>
<rect x="6" y="6" width="116" height="116" rx="30" fill="url(#{id_})"/><rect x="6" y="6" width="116" height="116" rx="30" fill="url(#p)"/>
<rect x="7" y="7" width="114" height="114" rx="29" fill="none" stroke="url(#k)" stroke-width="2"/>
{ic}</svg>'''


def cz(d, w=8, r=B, ek=""):
    return f'<path d="{d}" fill="none" stroke="{r}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{ek}/>'


def golge(ic):
    return f'<g transform="translate(0 3)" opacity=".18" style="filter:none">{ic.replace(B, "#06201c")}</g>{ic}'


disli = "M64 34l5 0 3 9 8 4 9-4 7 7-4 9 4 8 9 3 0 10-9 3-4 8 4 9-7 7-9-4-8 4-3 9-10 0-3-9-8-4-9 4-7-7 4-9-4-8-9-3 0-10 9-3 4-8-4-9 7-7 9 4 8-4 3-9z"
SIMGE = {
    "yalin-tarayici": ("#39d0b4", "#1a4fc4", '<path d="M98 72a36 36 0 1 1-6-29c-9-8-24-9-34-1-8 7-9 18-3 24 5 5 12 5 17 2-1 10-12 17-24 14 10 12 34 10 50-10z" fill="#fff"/><circle cx="66" cy="60" r="9" fill="#2aa6bd"/>'),
    "yalin-gelistirici": ("#ff9f5a", "#b0247e", cz("M46 42L26 64l20 22M82 42l20 22-20 22M71 34L57 94", 9)),
    "yalin-ai": ("#3fe0b0", "#14506e", cz("M34 57v14M49 47v34M64 34v60M79 47v34M94 57v14", 9)),
    "yalin-hakkinda": ("#4bc9a5", "#17594f", cz("M46 40l20 36M82 40L56 94H44", 15)),
    "yalin-baslat": ("#2fc79c", "#0c5f6b", "".join(f'<rect x="{x}" y="{y}" width="25" height="25" rx="8" fill="#fff" fill-opacity="{o}"/>' for x, y, o in ((36, 36, 1), (67, 36, .82), (36, 67, .82), (67, 67, 1)))),
    "yalin-bilgisayar": ("#7c9cff", "#2b3fc4", '<rect x="24" y="30" width="80" height="54" rx="9" fill="#fff"/><rect x="31" y="37" width="66" height="40" rx="4" fill="#3a55d9"/><path d="M31 66l18-14 14 10 16-16 18 15v12a4 4 0 0 1-4 4H35a4 4 0 0 1-4-4z" fill="#8fb0ff"/>' + cz("M48 98h32M64 86v10", 7)),
    "yalin-dosyalar": ("#5cc8ff", "#1573d8", '<path d="M28 42a8 8 0 0 1 8-8h17l9 10h30a8 8 0 0 1 8 8v6H28z" fill="#d7efff"/><rect x="26" y="50" width="76" height="46" rx="9" fill="#fff"/><path d="M52 80h24" stroke="#2b86e2" stroke-width="7" stroke-linecap="round"/>'),
    "yalin-ucbirim": ("#4a5a66", "#121a20", cz("M34 46l18 17-18 17", 9, "#7ff0c4") + cz("M62 84h30", 9)),
    "yalin-merkez": ("#ff9d5c", "#e8365f", golge('<path d="M34 50h60l-5 42a8 8 0 0 1-8 7H47a8 8 0 0 1-8-7z" fill="#ffffff"/>' + cz("M48 56V46a16 16 0 0 1 32 0v10", 7)) + cz("M64 64v20m-9-8l9 9 9-9", 6, "#e8365f")),
    "yalin-gorunum": ("#ffcf4a", "#f0457d", '<path d="M64 28c22 0 38 14 38 33 0 13-10 19-20 19h-8c-6 0-8 5-5 10 3 6 0 10-6 10-20 0-37-15-37-36s17-36 38-36z" fill="#fff"/><circle cx="46" cy="58" r="7" fill="#2f9df4"/><circle cx="60" cy="44" r="7" fill="#35c08a"/><circle cx="79" cy="47" r="7" fill="#ffb224"/><circle cx="88" cy="63" r="6.500" fill="#f0457d"/>'),
    "yalin-ayarlar": ("#a9b7c6", "#4b5c70", f'<path d="{disli}" fill="#fff" stroke="#fff" stroke-width="6" stroke-linejoin="round" transform="translate(0 -8)"/><circle cx="64" cy="60" r="13" fill="#5f7084"/>'),
    "yalin-guncelleme": ("#4be39b", "#0a8f72", cz("M92 52A31 31 0 0 0 36 53", 9) + cz("M36 76a31 31 0 0 0 56-1", 9) + '<path d="M97 36v22H75z" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><path d="M31 92V70h22z" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'),
    "yalin-donanim": ("#8f7bff", "#4a2fd0", '<rect x="40" y="40" width="48" height="48" rx="9" fill="#fff"/>' + "".join(cz(f"M{50 + i * 14} 29v8M{50 + i * 14} 91v8M29 {50 + i * 14}h8M91 {50 + i * 14}h8", 6) for i in range(3)) + cz("M54 65l7 7 14-15", 7, "#5b40e0")),
    "yalin-telefon": ("#45d5e8", "#0c7fb8", '<rect x="43" y="25" width="42" height="78" rx="10" fill="#fff"/><rect x="49" y="34" width="30" height="54" rx="3" fill="#0f8cc2"/><circle cx="64" cy="95" r="3.500" fill="#0f8cc2"/>' + cz("M64 48v24m-8-8l8 9 8-9", 5)),
    "yalin-tasin": ("#6fa8ff", "#3a48d8", '<rect x="26" y="40" width="34" height="48" rx="8" fill="#cfdcff"/><rect x="68" y="40" width="34" height="48" rx="8" fill="#fff"/>' + cz("M44 64h38m-10-10l11 10-11 10", 7, "#3a48d8")),
    "yalin-guc": ("#ffe14d", "#f08a1c", '<path d="M70 24L38 70h22l-4 34 34-48H67z" fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>'),
    "yalin-dil": ("#62d6b1", "#1a83a8", '<circle cx="64" cy="64" r="36" fill="#fff"/>' + cz("M28 64h72M64 28c-24 20-24 52 0 72M64 28c24 20 24 52 0 72M35 45c18 8 40 8 58 0M35 83c18-8 40-8 58 0", 4.5, "#2391a6")),
    "yalin-baslarken": ("#ff8a7a", "#c838a8", '<path d="M64 24c14 10 20 24 18 42l10 13-3 14-14-8H53l-14 8-3-14 10-13c-2-18 4-32 18-42z" fill="#fff" stroke="#fff" stroke-width="3" stroke-linejoin="round"/><circle cx="64" cy="55" r="8" fill="#d9489a"/><path d="M57 92h14l-7 14z" fill="#ffd84d"/>'),
    "yalin-paket": ("#e8b071", "#a8622a", '<path d="M64 28l34 17v38L64 101 30 83V45z" fill="#fff"/>' + cz("M30 45l34 17 34-17M64 62v39M47 36l34 18", 5, "#b97036")),
    "yalin-hesap": ("#6b7785", "#262e38", '<rect x="36" y="28" width="56" height="18" rx="6" fill="#d9fbe9"/>' + "".join(f'<rect x="{36 + i * 20}" y="{54 + j * 17}" width="16" height="13" rx="5" fill="{"#ff9a3d" if i == 2 else "#ffffff"}"/>' for i in range(3) for j in range(3))),
    "yalin-not": ("#ffe680", "#f3ac1f", '<path d="M36 30h42l16 16v48a6 6 0 0 1-6 6H36a6 6 0 0 1-6-6V36a6 6 0 0 1 6-6z" fill="#fff"/>' + cz("M43 55h34M43 69h40M43 83h24", 5.5, "#e09a17")),
    "yalin-gorev": ("#3fe0a0", "#0b6b7c", cz("M26 68h16l9-26 15 48 11-32 6 10h19", 8)),
    "yalin-goruntu": ("#ff8fb8", "#d42a5c", cz("M32 48V38a6 6 0 0 1 6-6h10M80 32h10a6 6 0 0 1 6 6v10M96 80v10a6 6 0 0 1-6 6H80M48 96H38a6 6 0 0 1-6-6V80", 7) + '<circle cx="64" cy="64" r="16" fill="#fff"/><circle cx="64" cy="64" r="7" fill="#e0447a"/>'),
    "yalin-resim": ("#7be0ff", "#2a62e0", '<rect x="27" y="34" width="74" height="60" rx="10" fill="#fff"/><circle cx="46" cy="52" r="7" fill="#ffc02e"/><path d="M33 86l20-22 13 13 11-12 18 21z" fill="#2aa879" stroke="#2aa879" stroke-width="3" stroke-linejoin="round"/>'),
    "yalin-video": ("#ff7a6b", "#c4203a", '<circle cx="64" cy="64" r="36" fill="#fff"/><path d="M56 48l25 16-25 16z" fill="#d8303f" stroke="#d8303f" stroke-width="5" stroke-linejoin="round"/>'),
    "yalin-pdf": ("#ff8a5c", "#c92a2a", '<path d="M38 26h34l20 20v50a6 6 0 0 1-6 6H38a6 6 0 0 1-6-6V32a6 6 0 0 1 6-6z" fill="#fff"/><path d="M72 26l20 20H78a6 6 0 0 1-6-6z" fill="#ffc9b5"/>' + cz("M44 62h36M44 76h36M44 90h20", 5.5, "#d6402f")),
    "yalin-arsiv": ("#ffc36b", "#d8761b", '<rect x="28" y="32" width="72" height="64" rx="10" fill="#fff"/>' + cz("M64 34v6M64 48v6M64 62v4", 8, "#e08a2c") + '<rect x="54" y="68" width="20" height="20" rx="6" fill="#e08a2c"/>'),
    "yalin-ses": ("#c08cff", "#6c2bd9", '<path d="M32 54h14l20-17v54L46 74H32z" fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>' + cz("M78 52c6 7 6 17 0 24M88 42c12 13 12 31 0 44", 7)),
    "yalin-ag": ("#58c4ff", "#1b5fd6", cz("M28 54c21-19 51-19 72 0M41 68c14-12 32-12 46 0", 8) + '<circle cx="64" cy="84" r="8" fill="#fff"/>'),
    "yalin-bluetooth": ("#5aa9ff", "#1246c9", cz("M46 46l36 34-18 17V31l18 17-36 34", 8)),
    "yalin-yazici": ("#8fa3b5", "#3c4d60", '<rect x="42" y="26" width="44" height="22" rx="5" fill="#dfe8f0"/><rect x="26" y="46" width="76" height="36" rx="9" fill="#fff"/><rect x="42" y="68" width="44" height="32" rx="5" fill="#dfe8f0"/><circle cx="90" cy="57" r="4" fill="#33c28b"/>' + cz("M50 80h28M50 90h18", 4, "#62768a")),
    "yalin-ekran": ("#66e0d0", "#167a9c", '<rect x="25" y="32" width="78" height="52" rx="9" fill="#fff"/><rect x="32" y="39" width="64" height="38" rx="4" fill="#1a86a6"/>' + cz("M50 98h28M64 86v10", 7)),
    "yalin-gece": ("#4e5bd8", "#1a1a52", '<path d="M80 86A34 34 0 0 1 56 32a35 35 0 1 0 42 44 33 33 0 0 1-18 10z" fill="#ffe08a"/><circle cx="84" cy="44" r="3.500" fill="#fff"/><circle cx="96" cy="58" r="2.500" fill="#fff"/>'),
    "yalin-kalkan": ("#5fe08a", "#0f8a5a", '<path d="M64 26l32 11v24c0 20-13 34-32 42-19-8-32-22-32-42V37z" fill="#fff"/>' + cz("M50 64l10 10 19-20", 8, "#159a62")),
    "yalin-geri": ("#ffb86b", "#d9483b", cz("M36 46a34 34 0 1 1-5 28", 8) + '<path d="M29 32v22h22z" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>' + cz("M64 48v18l12 8", 7)),
    "yalin-disk": ("#9fb4c9", "#46607c", '<rect x="28" y="34" width="72" height="60" rx="11" fill="#fff"/><circle cx="64" cy="60" r="17" fill="#c9d6e3"/><circle cx="64" cy="60" r="6" fill="#4f6a87"/><rect x="38" y="82" width="52" height="5" rx="2.500" fill="#33c28b"/>'),
    "yalin-ara": ("#7ad7ff", "#4a63e6", cz("M78 78l18 18", 11) + '<circle cx="58" cy="58" r="24" fill="none" stroke="#fff" stroke-width="10"/>'),
    "yalin-windows": ("#7fb2ff", "#6a35d6", '<rect x="26" y="34" width="76" height="60" rx="10" fill="#fff"/><path d="M26 50v-6a10 10 0 0 1 10-10h56a10 10 0 0 1 10 10v6z" fill="#c9d4ff"/><circle cx="37" cy="42" r="3" fill="#6a35d6"/><circle cx="47" cy="42" r="3" fill="#6a35d6"/>' + cz("M52 62l-9 9 9 9M76 62l9 9-9 9", 6, "#6a4be0")),
    "yalin-fare": ("#9be15d", "#1f9a6b", '<rect x="42" y="26" width="44" height="76" rx="22" fill="#fff"/>' + cz("M64 42v14", 7, "#23a070")),
    "yalin-klavye": ("#8a96ff", "#3b3fae", '<rect x="24" y="40" width="80" height="50" rx="10" fill="#fff"/>' + "".join(f'<rect x="{33 + i * 13}" y="{49 + j * 12}" width="9" height="8" rx="2.500" fill="#5660d2"/>' for i in range(5) for j in range(2)) + '<rect x="46" y="74" width="36" height="8" rx="3" fill="#5660d2"/>'),
    "yalin-zil": ("#ffb05c", "#e0457b", '<path d="M38 82V60a26 26 0 0 1 52 0v22l7 8H31z" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>' + cz("M56 100a9 9 0 0 0 16 0", 7)),
    "yalin-kilit": ("#6f8cff", "#2b2f9e", cz("M48 58V46a16 16 0 0 1 32 0v12", 8) + '<rect x="36" y="56" width="56" height="42" rx="11" fill="#fff"/>' + cz("M64 72v10", 8, "#3d48bd")),
    "yalin-erisim": ("#5cc8ff", "#2554d8", '<circle cx="64" cy="36" r="9" fill="#fff"/>' + cz("M36 52c18 6 38 6 56 0M64 56v18M64 74l-13 26M64 74l13 26", 8)),
    "yalin-kisi": ("#ffa36b", "#c2379c", '<circle cx="64" cy="50" r="17" fill="#fff"/><path d="M30 98c2-20 16-28 34-28s32 8 34 28z" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'),
    "yalin-uygulama": ("#58e0c0", "#1a6fd0", "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" fill-opacity="{o}"/>' for x, y, o in ((45, 45, 1), (83, 45, .85), (45, 83, .85), (83, 83, 1)))),
    "yalin-arac": ("#b7a58f", "#6a5440", cz("M40 88l32-32", 13) + cz("M93 47a18 18 0 1 1-14-14l-9 9 1 12 12 1z", 7)),
}
# Uygulamaların istediği simge adı → bizimki
ADLAR = {
    "yalin-dosyalar": "org.xfce.thunar Thunar system-file-manager org.xfce.filemanager file-manager",
    "yalin-ucbirim": "org.xfce.terminal org.xfce.terminalemulator utilities-terminal xfce-terminal terminal",
    "yalin-merkez": "system-software-install org.gnome.Software",
    "yalin-gorunum": "preferences-desktop-theme",
    "yalin-ayarlar": "org.xfce.settings.manager preferences-system preferences-desktop systemsettings",
    "yalin-guncelleme": "system-software-update",
    "yalin-telefon": "phone",
    "yalin-kisi": "system-users",
    "yalin-zil": "org.xfce.notification",
    "yalin-kilit": "org.xfce.ScreenSaver",
    "yalin-fare": "org.xfce.settings.mouse",
    "yalin-klavye": "org.xfce.settings.keyboard",
    "yalin-erisim": "org.xfce.settings.accessibility",
    "yalin-guc": "preferences-system-power org.xfce.powermanager xfce4-power-manager-settings",
    "yalin-dil": "preferences-desktop-locale",
    "yalin-hesap": "accessories-calculator galculator org.gnome.Calculator",
    "yalin-not": "org.xfce.mousepad accessories-text-editor mousepad",
    "yalin-gorev": "org.xfce.taskmanager utilities-system-monitor xfce4-taskmanager",
    "yalin-goruntu": "org.xfce.screenshooter applets-screenshooter",
    "yalin-resim": "org.xfce.ristretto ristretto eog",
    "yalin-video": "org.xfce.parole parole multimedia-video-player",
    "yalin-pdf": "atril evince org.gnome.Evince",
    "yalin-arsiv": "engrampa file-roller xarchiver org.gnome.FileRoller utilities-file-archiver",
    "yalin-ses": "multimedia-volume-control",
    "yalin-ag": "preferences-system-network",
    "yalin-bluetooth": "blueman",
    "yalin-yazici": "printer",
    "yalin-ekran": "org.gnome.NetworkDisplays",
    "yalin-gece": "redshift",
    "yalin-kalkan": "gufw",
    "yalin-geri": "timeshift",
    "yalin-disk": "gparted org.xfce.gigolo org.gnome.DiskUtility gnome-disks",
    "yalin-ara": "org.xfce.catfish catfish org.xfce.appfinder",
    "yalin-windows": "exe-ac wine",
}


# Klasörler: gövdesi tema renginde, üstünde ne olduğunu anlatan işaret. Ad → işaret (beyaz çizgi, 64x64)
KLASOR = {
    "folder gtk-directory inode-directory folder-open folder-drag-accept folder-recent folder-visiting folder-saved-search folder-templates folder-publicshare folder-remote": "",
    "folder-documents folder-documents-open": "M25 32h14M25 38h14M25 44h9",
    "folder-download folder-downloads folder-download-open": "M32 29v15m-6-6l6 6 6-6",
    "folder-pictures folder-pictures-open": "M22 46l8-9 5 5 4-4 5 8zM38 32h.01",
    "folder-music folder-music-open library-music": "M28 45V32l11-2v12M28 45a2.500 2.500 0 1 1-2.500-2.500M39 42a2.500 2.500 0 1 1-2.500-2.500",
    "folder-videos folder-videos-open": "M28 31l10 7-10 7z",
    "user-home user-home-open": "M23 39l9-8 9 8M26 38v8h12v-8",
    "user-desktop": "M24 31h16v10H24zM29 46h6",
}


def hls(c):
    return colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def boya(h, l, d):
    return "#" + "".join(f"{round(x * 255):02x}" for x in colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, d))))


def aile_rengi(c, v):
    """Rengin koyuluğunu korur, tonunu ailenin vurgu renginden alır."""
    if len(c) == 4:
        c = "#" + "".join(x * 2 for x in c[1:])
    h, _l, d = hls(v)
    return boya(h, hls(c)[1], min(1, d * (1.15 if d > .2 else 1)))


def aile_simgesi(a, b, ic, v):
    h, l, d = hls(v)
    _h, la, _d = hls(a)
    # Simgeler birbirinden az da olsa ayrılsın: açık uç asıl simgenin açıklığından pay alır
    ust, alt = boya(h, min(.66, l + .17 + (la - .6) * .22), d * .92), boya(h, max(.17, l - .09), d)
    return karo(ust, alt, re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", lambda m: m[0] if m[0].lower() in ("#fff", "#ffffff") else aile_rengi(m[0], v), ic))


def klasor(isaret, v):
    h, l, d = hls(v)
    arka, on1, on2 = boya(h, l - .05, d), boya(h, min(.72, l + .24), d * .9), boya(h, min(.58, l + .08), d * .95)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{on1}"/><stop offset="1" stop-color="{on2}"/></linearGradient></defs>
<path d="M6 16a5 5 0 0 1 5-5h12a5 5 0 0 1 3.600 1.500L30 16h23a5 5 0 0 1 5 5v8H6z" fill="{arka}"/><path d="M6 27a5 5 0 0 1 5-5h42a5 5 0 0 1 5 5v22a5 5 0 0 1-5 5H11a5 5 0 0 1-5-5z" fill="url(#g)"/>
<path d="M7 27.500a4.500 4.500 0 0 1 4.500-4.500h41a4.500 4.500 0 0 1 4.500 4.500" fill="none" stroke="#fff" stroke-opacity=".4"/>{cz(isaret, 3.2, B, ' opacity=".92"') if isaret else ""}</svg>'''


def tema(kok, ad, ata, simgeler, v=None):
    k = f"{kok}/usr/share/icons/{ad}"
    os.makedirs(k + "/apps/scalable", exist_ok=True)
    yer = ("\n[places/scalable]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=Places\n", ",places/scalable") if v else ("", "")
    with open(k + "/index.theme", "w", encoding="utf-8") as f:
        f.write(f"[Icon Theme]\nName={ad.replace('-', ' ')}\nComment=Yalın\nInherits={ata},Adwaita,hicolor\nDirectories=apps/scalable{yer[1]}\n\n[apps/scalable]\nSize=64\nMinSize=22\nMaxSize=512\nType=Scalable\nContext=Applications\n{yer[0]}")
    for s, ic in simgeler.items():
        y = f"{k}/apps/scalable/{s}.svg"
        if ic is None:
            os.symlink(f"../../../Yalin/apps/scalable/{s}.svg", y)
        else:
            with open(y, "w", encoding="utf-8") as f:
                f.write(ic)
        for d in ADLAR.get(s, "").split():
            os.symlink(f"{s}.svg", f"{k}/apps/scalable/{d}.svg")
    if v:
        os.makedirs(k + "/places/scalable", exist_ok=True)
        for adlar, isaret in KLASOR.items():
            ilk, *es = adlar.split()
            with open(f"{k}/places/scalable/{ilk}.svg", "w", encoding="utf-8") as f:
                f.write(klasor(isaret, v))
            for d in es:
                os.symlink(f"{ilk}.svg", f"{k}/places/scalable/{d}.svg")


def main(kok, logo):
    tema(kok, "Yalin", "elementary-xfce", {ad: karo(*x) for ad, x in SIMGE.items()})
    tema(kok, "Yalin-koyu", "elementary-xfce-dark", dict.fromkeys(SIMGE))
    for kod, (_ad, acik, koyu, _panel, _g) in AILELER.items():  # Simgeler de temayla değişsin
        tema(kok, f"Yalin-{kod}", "elementary-xfce", {ad: aile_simgesi(*x, acik) for ad, x in SIMGE.items()}, acik)
        tema(kok, f"Yalin-{kod}-koyu", "elementary-xfce-dark", {ad: aile_simgesi(*x, koyu) for ad, x in SIMGE.items()}, koyu)


if __name__ == "__main__":
    main(*sys.argv[1:3])
