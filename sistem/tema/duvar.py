#!/usr/bin/python3
"""Duvar kağıtlarını SVG olarak çizer. Kullanım: duvar.py <hedef-klasör>"""
import math
import random
import sys

G, Y = 2560, 1440


def tepe(taban, genlik, r, adim=40, dalga=(1.0, 2.3)):
    """Yumuşak tepe çizgisi: (x, y) noktaları."""
    f = [r.uniform(0, 6.28) for _ in range(2)]
    return [(x, taban + genlik * (0.65 * math.sin(x / G * 6.28 * dalga[0] + f[0])
                                  + 0.35 * math.sin(x / G * 6.28 * dalga[1] + f[1])))
            for x in range(-adim, G + 2 * adim, adim)]


def alan(noktalar, renk):
    d = "M" + " ".join(f"{x:.0f},{y:.1f}" for x, y in noktalar)
    return f'<path d="{d} L{G + 80},{Y} L-80,{Y}Z" fill="{renk}"/>'


def zemin(renkler):
    n = len(renkler) - 1
    d = "".join(f'<stop offset="{i / n:.2f}" stop-color="{r}"/>' for i, r in enumerate(renkler))
    return (f'<defs><linearGradient id="z" x1="0" y1="0" x2="0" y2="1">{d}</linearGradient></defs>'
            f'<rect width="{G}" height="{Y}" fill="url(#z)"/>')


def yildizlar(r, n, renk, alt):
    return "".join(f'<circle cx="{r.uniform(0, G):.0f}" cy="{r.uniform(0, alt):.0f}" r="{r.uniform(1, 2.8):.1f}" '
                   f'fill="{renk}" opacity="{r.uniform(.35, .95):.2f}"/>' for _ in range(n))


def orman(gece):
    r = random.Random(7)
    if gece:
        s = zemin(["#0a1f22", "#14383a", "#2a5a54"]) + yildizlar(r, 130, "#e6f2ea", 700)
        s += '<circle cx="1880" cy="360" r="92" fill="#eef0dc"/>'
        k = ["#275650", "#1b433f", "#12322f", "#0a2321", "#051514"]
    else:
        s = zemin(["#dfe9e0", "#efe9d5", "#f3dfc0"])
        s += '<circle cx="1880" cy="470" r="130" fill="#fbf4e2"/>'
        k = ["#b4cabb", "#86aa9b", "#558577", "#2e6256", "#173f37"]
    r = random.Random(7)
    for i, renk in enumerate(k):
        t = tepe(760 + i * 135, 70 - i * 6, r)
        s += alan(t, renk)
        boy, agac, x = 50 + i * 42, [], -20.0
        while x < G + 40:
            y = t[min(len(t) - 1, max(0, round((x + 40) / 40)))][1] + 10
            b = boy * r.uniform(.65, 1.25)
            w = b * .23
            # üç katlı sade çam
            agac.append(f"M{x:.0f} {y - b:.0f}l{w * .55:.1f} {b * .38:.1f}h{-w * .22:.1f}l{w * .5:.1f} {b * .32:.1f}"
                        f"h{-w * .25:.1f}l{w * .55:.1f} {b * .34:.1f}h{-w * 2.26:.1f}l{w * .55:.1f} {-b * .34:.1f}"
                        f"h{-w * .25:.1f}l{w * .5:.1f} {-b * .32:.1f}h{-w * .22:.1f}z")
            x += boy * r.choice([.3, .38, .5, .7, 1.7])
        s += f'<path d="{"".join(agac)}" fill="{renk}"/>'
    return s


def deniz(gece):
    r = random.Random(3)
    ufuk, x0 = 760, 1640
    if gece:
        s = zemin(["#081627", "#12304d", "#2b5b80", "#2b5b80"]) + yildizlar(r, 150, "#e8f1fa", 640)
        gok, isik, cap, cy = "#f1efdf", "#d9e4e6", 84, 400
        k = ["#1d486b", "#173c5b", "#11304b", "#0c243a", "#07192a"]
    else:
        s = zemin(["#9cc7dc", "#d5e4e2", "#f8e3c4", "#f8e3c4"])
        gok, isik, cap, cy = "#fff4dc", "#fdeccb", 140, 640
        k = ["#6fa9c4", "#4c8fb2", "#30759d", "#1d5c85", "#124468"]
    s += f'<circle cx="{x0}" cy="{cy}" r="{cap}" fill="{gok}"/>'
    s += f'<rect y="{ufuk}" width="{G}" height="{Y - ufuk}" fill="{k[0]}"/>'
    for i in range(15):
        y = ufuk + 12 + i * 17 + i * i * .9
        w = cap * (1.9 - i * .06) * r.uniform(.5, 1.05)
        s += (f'<rect x="{x0 - w + r.uniform(-24, 24):.0f}" y="{y:.0f}" width="{2 * w:.0f}" height="{5 + i * .5:.1f}" '
              f'rx="4" fill="{isik}" opacity="{.85 - i * .045:.2f}"/>')
    for i in range(1, 5):
        taban, g, per = ufuk + 75 + i * 115, 9 + i * 6, 150 + i * 70
        faz = r.uniform(0, per)
        d = f"M{-per - faz:.0f} {taban}"
        for n in range(int((G + 3 * per) / per)):
            x = -faz + n * per
            d += f"Q{x - per / 2:.0f} {taban + g * 2} {x:.0f} {taban}"
        s += f'<path d="{d}V{Y}H-400Z" fill="{k[i]}"/>'
    tk, yel = ("#050f1a", "#9fb9cb") if gece else ("#173d57", "#fffaf0")
    return s + (f'<g transform="translate(760 {ufuk + 30})"><path d="M-74 0H74L48 30H-50Z" fill="{tk}"/>'
                f'<path d="M4-8V-190L82-8Z" fill="{yel}"/><path d="M-6-8V-160L-60-8Z" fill="{yel}" opacity=".82"/></g>')


def baca(x, y, b, w, renk, sapka):
    """Peri bacası."""
    return (f'<path d="M{x - w:.0f} {y}C{x - w * .55:.0f} {y - b * .35:.0f} {x - w * .42:.0f} {y - b * .7:.0f} {x - w * .3:.0f} {y - b * .86:.0f}'
            f'H{x + w * .3:.0f}C{x + w * .42:.0f} {y - b * .7:.0f} {x + w * .55:.0f} {y - b * .35:.0f} {x + w:.0f} {y}Z" fill="{renk}"/>'
            f'<path d="M{x - w * .5:.0f} {y - b * .8:.0f}Q{x - w * .28:.0f} {y - b * 1.02:.0f} {x:.0f} {y - b * 1.1:.0f}'
            f'Q{x + w * .28:.0f} {y - b * 1.02:.0f} {x + w * .5:.0f} {y - b * .8:.0f}Q{x:.0f} {y - b * .87:.0f} {x - w * .5:.0f} {y - b * .8:.0f}Z" fill="{sapka}"/>')


def balon(x, y, o, a, b, sepet):
    return (f'<g transform="translate({x} {y}) scale({o})"><path d="M0 100C-22 72-70 40-70-14A70 70 0 0 1 70-14C70 40 22 72 0 100Z" fill="{a}"/>'
            f'<path d="M0 100C-10 72-28 40-28-14C-28-56-14-84 0-84S28-56 28-14C28 40 10 72 0 100Z" fill="{b}"/>'
            f'<path d="M-9 98L-8 122M9 98L8 122" stroke="{sepet}" stroke-width="2"/><rect x="-11" y="120" width="22" height="16" rx="3" fill="{sepet}"/></g>')


def kiremit(gece):
    r = random.Random(12)
    if gece:
        s = zemin(["#1b1026", "#4a2032", "#8f412f", "#c9683a"]) + yildizlar(r, 90, "#ffe9d2", 480)
        k = ["#7a3a30", "#5d2a27", "#421d1f", "#291215"]
        renk, sepet = [("#e9a25f", "#f6d6a0"), ("#d8784f", "#f0b48a"), ("#c9574a", "#eda48c")], "#1d0d10"
    else:
        s = zemin(["#f6d9b4", "#f8e4c9", "#fbeedb"]) + '<circle cx="560" cy="520" r="120" fill="#fff8ea"/>'
        k = ["#e6b88d", "#d2935f", "#b36a3f", "#8a4526"]
        renk, sepet = [("#b9492a", "#f3d6ab"), ("#2f6f73", "#f3e3c1"), ("#d58a3a", "#fbeccb")], "#5a2c1a"
    r = random.Random(12)
    s += alan(tepe(860, 40, r), k[0])
    for i, n in ((1, 7), (2, 6)):
        taban = 900 + i * 110
        for j in range(n):
            x = (j + r.uniform(.15, .85)) * G / n
            s += baca(x, taban + 60, r.uniform(200, 330) + i * 50, r.uniform(48, 74) + i * 14, k[i], k[i + 1])
        s += alan(tepe(taban, 26, r), k[i])
    s += alan(tepe(1290, 34, r), k[3])
    for x, y, o, c in ((1500, 330, 1.75, 0), (2060, 520, 1.05, 1), (1120, 520, .8, 2), (1800, 210, .62, 2), (2330, 300, .55, 0), (840, 300, .5, 1)):
        s += balon(x, y, o, *renk[c], sepet)
    return s


def erik(gece):
    r = random.Random(5)
    ufuk = 960
    if gece:
        s = zemin(["#120c20", "#2c1c42", "#5b3a6b", "#9a5f86"]) + yildizlar(r, 170, "#f3e6f5", 620)
        s += '<circle cx="700" cy="330" r="70" fill="#f5ead9"/>'
        dag, kar, on, su, arka = "#35234a", "#cdb9d6", "#1a1128", "#3d2850", "#52366a"
    else:
        s = zemin(["#c9b6da", "#ecc9d3", "#fbe2d0", "#fdeedd"]) + '<circle cx="700" cy="560" r="110" fill="#fff6e6"/>'
        dag, kar, on, su, arka = "#7d5a8c", "#fbf3f4", "#46294f", "#dcb3c4", "#b793b8"
    r = random.Random(5)
    s += alan(tepe(ufuk - 130, 36, r, dalga=(1.5, 3.1)), arka)
    m = (f'<g><path d="M640 {ufuk}C1000 860 1190 640 1360 460Q1430 400 1500 450C1610 560 1700 690 1800 742'
         f'Q1900 690 1980 610Q2030 575 2080 622C2220 780 2380 900 2700 {ufuk}Z" fill="{dag}"/>'
         f'<path d="M1200 632Q1290 540 1360 460Q1430 400 1500 450Q1560 510 1622 590L1570 572 1540 640 1488 580 1452 690 1400 590 1350 668 1310 600 1262 660Z" fill="{kar}"/>'
         f'<path d="M1926 664Q1960 630 1980 610Q2030 575 2080 622L2122 672 2084 660 2058 706 2024 656 1990 696 1968 650Z" fill="{kar}"/></g>')
    s += m + f'<rect y="{ufuk}" width="{G}" height="{Y - ufuk}" fill="{su}"/>'
    s += f'<g transform="translate(0 {ufuk * 1.75:.0f}) scale(1 -.75)" opacity=".38">{m}</g>'
    for i in range(16):
        s += (f'<rect x="{r.uniform(200, 2100):.0f}" y="{ufuk + 14 + i * 21}" width="{r.uniform(120, 620):.0f}" height="3" rx="1.5" '
              f'fill="{kar}" opacity="{r.uniform(.12, .32):.2f}"/>')
    s += alan(tepe(1370, 34, r), on)
    for _ in range(60):
        x, b, e = r.choice([r.uniform(0, 720), r.uniform(1960, G)]), r.uniform(60, 190), r.uniform(-24, 24)
        s += f'<path d="M{x:.0f} 1420Q{x:.0f} {1400 - b * .6:.0f} {x + e:.0f} {1400 - b:.0f}" stroke="{on}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    return s


def komur(gece):
    if gece:
        s = zemin(["#15191d", "#1e242a"])
        cizgi, vurgu, uzak, yakin = "#8fa0b0", "#e0a458", .10, .55
    else:
        s = zemin(["#eceff0", "#dde2e5"])
        cizgi, vurgu, uzak, yakin = "#46525e", "#c4732c", .14, .6
    n = 24
    for i in range(n):
        R, d = 60 + i * 62, []
        for a in range(0, 360, 5):
            t = math.radians(a)
            w = R * (1 + .13 * math.sin(2 * t + .5 + i * .07) + .07 * math.sin(3 * t + 1.7 - i * .05) + .03 * math.sin(5 * t + i * .11))
            d.append(f"{1720 + w * 1.15 * math.cos(t):.1f},{640 + w * math.sin(t):.1f}")
        o = yakin + (uzak - yakin) * i / n
        ek = f'stroke="{vurgu}" stroke-width="6"' if i == 5 else f'stroke="{cizgi}" stroke-width="2.5" opacity="{o:.2f}"'
        s += f'<path d="M{" ".join(d)}Z" fill="none" {ek}/>'
    return s


def yaprak(x, y, o, aci, renk, damar):
    """Beş loplu çınar yaprağı."""
    d = []
    uc = ((-90, 1), (-38, .92), (22, .66), (158, .66), (218, .92))
    sira = sorted(uc)
    n = len(sira)
    for i, (a, b) in enumerate(sira):
        def nk(aa, r):
            t = math.radians(aa)
            return f"{r * math.cos(t):.1f} {r * math.sin(t):.1f}"
        d.append(("M" if not i else "L") + nk(a - 15, b * 66))
        d.append("L" + nk(a - 9, b * 70) + "L" + nk(a, b * 100) + "L" + nk(a + 9, b * 70) + "L" + nk(a + 15, b * 66))
        s = sira[(i + 1) % n][0] + (360 if i == n - 1 else 0)
        d.append("L" + nk((a + s) / 2, 40 if i != 1 else 16))
    cizgi = "".join(f"M0 14L{b * 74 * math.cos(math.radians(a)):.1f} {b * 74 * math.sin(math.radians(a)):.1f}" for a, b in uc)
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({aci:.0f}) scale({o:.2f})"><path d="{"".join(d)}Z" fill="{renk}" stroke="{renk}" '
            f'stroke-width="8" stroke-linejoin="round"/><path d="{cizgi}M0 14L4 92" stroke="{damar}" stroke-width="4" stroke-linecap="round" fill="none"/></g>')


def cinar(gece):
    """Tepede tek başına ulu bir çınar, rüzgârda birkaç yaprak."""
    r = random.Random(21)
    if gece:
        s = zemin(["#10151f", "#20303a", "#4b5644", "#8a7440"]) + yildizlar(r, 150, "#f6efd9", 620)
        s += '<circle cx="1960" cy="330" r="80" fill="#f4ebcf"/>'
        k = ["#4a5340", "#353f33", "#232c26", "#131a18"]
        govde, tac = "#0d1312", ["#1b2620", "#26342a", "#364531", "#4d5836"]
        dusen, damar = ["#c39a3a", "#a87a2c", "#d8b45a"], "#5a4418"
    else:
        s = zemin(["#cfe0dc", "#ecebd6", "#f8e7bd"]) + '<circle cx="1960" cy="560" r="135" fill="#fff7de"/>'
        k = ["#c3c89c", "#9dab74", "#728653", "#465f3c"]
        govde, tac = "#4d3a29", ["#5d6f34", "#82893a", "#b0a042", "#d5b650"]
        dusen, damar = ["#c98a24", "#b5661f", "#d9ab3d"], "#7a4a17"
    r = random.Random(21)
    s += alan(tepe(900, 60, r), k[0]) + alan(tepe(1000, 50, r), k[1])
    x0, y0 = 800, 1130
    s += f'<path d="M-80 1230C260 1200 520 1130 {x0} {y0 - 8}C1120 1128 1500 1230 2640 1240V{Y}H-80Z" fill="{k[2]}"/>'
    # gövde ve ana dallar
    s += (f'<path d="M{x0 - 120} {y0 + 22}C{x0 - 58} {y0 - 30} {x0 - 52} {y0 - 150} {x0 - 60} {y0 - 290}L{x0 + 58} {y0 - 290}'
          f'C{x0 + 48} {y0 - 150} {x0 + 62} {y0 - 36} {x0 + 136} {y0 + 24}Q{x0} {y0 - 14} {x0 - 120} {y0 + 22}Z" fill="{govde}"/>')
    for dx, dy, w in ((-330, -470, 46), (-150, -610, 52), (90, -640, 50), (320, -490, 44), (-420, -350, 30), (420, -370, 30)):
        s += f'<path d="M{x0} {y0 - 230}Q{x0 + dx * .3:.0f} {y0 + dy * .62:.0f} {x0 + dx} {y0 + dy}" stroke="{govde}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'
    s += f'<ellipse cx="{x0 + 20}" cy="{y0 - 590}" rx="330" ry="180" fill="{tac[0]}"/>'
    # taç: arkadan öne, gölgeden ışığa dört kat
    for kat, renk in enumerate(tac):
        n = (46, 40, 30, 20)[kat]
        for _ in range(n):
            a, u = r.uniform(0, 6.28), math.sqrt(r.random())
            px = x0 + math.cos(a) * u * (520 - kat * 34) + kat * 40
            py = y0 - 560 + math.sin(a) * u * (285 - kat * 22) - kat * 42
            if py > y0 - 350 and abs(px - x0) < 150:
                continue
            b = r.uniform(56, 100) - kat * 9
            s += f'<path d="{oval(px, py, b, r)}" fill="{renk}"/>'
    s += alan(tepe(1335, 30, r), k[3])
    for x, y, o, a, c in ((1420, 760, .62, 25, 0), (1640, 930, .42, -40, 2), (1290, 1010, .36, 80, 1), (1980, 1010, .7, 150, 0),
                          (2250, 800, .46, -15, 2), (1810, 700, .32, 60, 1), (2120, 1180, .4, 35, 2), (1500, 1190, .5, 200, 1)):
        s += yaprak(x, y, o, a, dusen[c], damar)
    return s


def oval(x, y, b, r):
    """Kenarı hafif dalgalı yaprak kümesi."""
    n = 9
    p = [(x + b * 1.18 * q * math.cos(i * 6.2832 / n), y + b * .86 * q * math.sin(i * 6.2832 / n)) for i in range(n) for q in (r.uniform(.86, 1.1),)]
    o = [((p[i][0] + p[(i + 1) % n][0]) / 2, (p[i][1] + p[(i + 1) % n][1]) / 2) for i in range(n)]
    return f"M{o[-1][0]:.0f} {o[-1][1]:.0f}" + "".join(f"Q{p[i][0]:.0f} {p[i][1]:.0f} {o[i][0]:.0f} {o[i][1]:.0f}" for i in range(n)) + "Z"


def bogaz(gece):
    """Boğaz: köprü, karşı kıyı, vapur, martılar."""
    r = random.Random(34)
    ufuk = 900
    if gece:
        s = zemin(["#0c1430", "#27305c", "#6b4a74", "#c9786a"]) + yildizlar(r, 120, "#f1ecff", 480)
        uzak, yakin, su, su2, kopru, isik, on = "#4a3f68", "#2c2a4e", "#3a3a66", "#2b2d56", "#1a1c3c", "#ffd58a", "#0f1230"
        govde, ust, mart = "#0f1230", "#cfc6d8", None
    else:
        s = zemin(["#a9cfe0", "#dbe6e2", "#f9e4cb"]) + '<circle cx="620" cy="610" r="115" fill="#fff6e2"/>'
        uzak, yakin, su, su2, kopru, isik, on = "#a9bfc0", "#6f9690", "#7fb2c4", "#5d9ab2", "#8d4a3c", None, "#1f5670"
        govde, ust, mart = "#21394a", "#fffaf0", "#ffffff"
    r = random.Random(34)
    s += alan(tepe(ufuk - 95, 46, r, dalga=(1.3, 2.9)), uzak)
    t = tepe(ufuk - 28, 34, r, dalga=(1.0, 3.3))
    s += alan(t, yakin)
    # kıyıdaki evler
    x = 20.0
    while x < G:
        w, h = r.uniform(26, 58), r.uniform(26, 62)
        s += f'<path d="M{x:.0f} {ufuk}v{-h:.0f}l{w / 2:.0f} -14l{w / 2:.0f} 14V{ufuk}Z" fill="{yakin}"/>'
        if isik:
            for j in range(2):
                if r.random() < .6:
                    s += f'<rect x="{x + 7 + j * w * .42:.0f}" y="{ufuk - h + 12:.0f}" width="6" height="9" fill="{isik}" opacity=".85"/>'
        x += w + r.choice([4, 8, 60, 150])
    s += f'<rect y="{ufuk}" width="{G}" height="{Y - ufuk}" fill="{su}"/>'
    # asma köprü
    a, b, tepeler, tab = 820, 1980, ufuk - 400, ufuk - 130
    s += f'<path d="M-20 {tab + 26}Q1400 {tab - 26} {G + 20} {tab + 26}" stroke="{kopru}" stroke-width="16" fill="none"/>'
    for kx in (a, b):
        s += (f'<path d="M{kx - 24} {ufuk + 14}L{kx - 15} {tepeler}h10L{kx - 8} {ufuk + 14}ZM{kx + 24} {ufuk + 14}L{kx + 15} {tepeler}h-10L{kx + 8} {ufuk + 14}Z" fill="{kopru}"/>'
              + "".join(f'<rect x="{kx - 17}" y="{tepeler + q}" width="34" height="9" fill="{kopru}"/>' for q in (0, 90, 180)))
    orta = (a + b) / 2
    s += (f'<path d="M-20 {tab + 10}Q{a - 260} {tab - 40} {a} {tepeler + 4}Q{orta} {2 * (tab - 22) - tepeler} {b} {tepeler + 4}Q{b + 200} {tab - 40} {G + 20} {tab + 10}" '
          f'stroke="{kopru}" stroke-width="6" fill="none"/>')
    n = 30
    for i in range(1, n):
        u = i / n
        kx = a + (b - a) * u
        ky = (1 - u) ** 2 * (tepeler + 4) + 2 * u * (1 - u) * (2 * (tab - 22) - tepeler) + u * u * (tepeler + 4)
        s += f'<path d="M{kx:.0f} {ky:.0f}V{tab}" stroke="{kopru}" stroke-width="2"/>'
        if isik and i % 2:
            s += f'<circle cx="{kx:.0f}" cy="{ky:.0f}" r="4" fill="{isik}"/>'
    for i in range(26):
        y = ufuk + 24 + i * 17
        s += f'<rect x="{r.uniform(-100, G):.0f}" y="{y}" width="{r.uniform(90, 460):.0f}" height="4" rx="2" fill="{isik or "#ffffff"}" opacity="{r.uniform(.08, .28):.2f}"/>'
    s += alan(tepe(1150, 10, r, dalga=(3.2, 7.1)), su2)
    # vapur
    s += (f'<g transform="translate(1180 1120)"><path d="M-250 0H262L226 58H-214Z" fill="{govde}"/><rect x="-196" y="-46" width="380" height="46" fill="{ust}"/>'
          f'<rect x="-150" y="-86" width="280" height="40" fill="{ust}"/><rect x="70" y="-112" width="46" height="26" fill="{ust}"/>'
          f'<path d="M-58-86L-50-158H-4L-8-86Z" fill="{"#c9574a" if gece else "#c4532f"}"/><path d="M-55-112L-53-128H-6L-7-112Z" fill="#f6d9a0"/>'
          + "".join(f'<rect x="{-180 + i * 36}" y="-34" width="20" height="18" rx="3" fill="{isik or "#5d9ab2"}"/>' for i in range(10))
          + "".join(f'<rect x="{-134 + i * 36}" y="-75" width="20" height="16" rx="3" fill="{isik or "#5d9ab2"}"/>' for i in range(7)) + '</g>')
    s += f'<path d="M930 1182Q1180 1168 1440 1182T1900 1190" stroke="{ust}" stroke-width="6" fill="none" opacity=".5" stroke-linecap="round"/>'
    s += alan(tepe(1300, 12, r, dalga=(2.4, 6.3)), on)
    if mart:
        for x, y, o in ((1560, 560, 1), (1690, 470, .7), (1430, 660, .6), (1800, 620, .5), (980, 690, .55)):
            s += f'<path d="M{x - 62 * o:.0f} {y - 14 * o:.0f}Q{x - 26 * o:.0f} {y - 36 * o:.0f} {x} {y}Q{x + 26 * o:.0f} {y - 36 * o:.0f} {x + 62 * o:.0f} {y - 14 * o:.0f}" stroke="{mart}" stroke-width="{9 * o:.1f}" fill="none" stroke-linecap="round"/>'
    return s


def sedir_agac(x, y, o, renk, isik, r):
    """Yassı dallı Toros sediri: kat kat, tepesi düz."""
    s = f'<path d="M{x - 13 * o:.0f} {y:.0f}L{x - 5 * o:.0f} {y - 560 * o:.0f}H{x + 5 * o:.0f}L{x + 14 * o:.0f} {y:.0f}Z" fill="{renk}"/>'
    kat = 9
    for i in range(kat):
        u = i / (kat - 1)
        ky = y - (118 + 450 * u) * o
        w = (240 - 165 * u ** 1.15) * o
        for yon in (-1, 1):
            g = w * r.uniform(.78, 1.12)
            h = r.uniform(26, 36) * o * (1.1 - .45 * u)
            dus = r.uniform(4, 20) * o
            n = 5
            alt = "".join(f"Q{x + yon * g * (1 - (j + .5) / n):.0f} {ky + dus * (1 - j / n) + h * r.uniform(.5, .95):.0f} "
                          f"{x + yon * g * (1 - (j + 1) / n):.0f} {ky + dus * (1 - (j + 1) / n) + h * .22:.0f}" for j in range(n))
            s += f'<path d="M{x} {ky - h * .55:.0f}Q{x + yon * g * .55:.0f} {ky - h * .95:.0f} {x + yon * g:.0f} {ky + dus:.0f}{alt}Z" fill="{renk}"/>'
            s += (f'<path d="M{x + yon * g * .12:.0f} {ky - h * .52:.0f}Q{x + yon * g * .56:.0f} {ky - h * .84:.0f} {x + yon * g * .94:.0f} {ky + dus * .82:.0f}'
                  f'Q{x + yon * g * .54:.0f} {ky - h * .38:.0f} {x + yon * g * .12:.0f} {ky - h * .52:.0f}Z" fill="{isik}"/>')
    return s


def sedir(gece):
    """Toroslar'da sabah sisi ve sedirler."""
    r = random.Random(12)
    if gece:
        s = zemin(["#0a1424", "#16304a", "#2c5a6c", "#6d9a94"]) + yildizlar(r, 170, "#eaf6f4", 640)
        s += '<circle cx="1620" cy="330" r="74" fill="#eef4ea"/>'
        dag = ["#3d6a78", "#2c5364", "#1f4050", "#15303d", "#0e222d"]
        sis, agac, isik, on = "#8fb8b4", "#07161c", "#12303a", "#050f14"
    else:
        s = zemin(["#7fb4c6", "#bcd9d6", "#f3e6cb", "#f8d3a8"])
        s += '<circle cx="1620" cy="640" r="250" fill="#fff3d6" opacity=".35"/><circle cx="1620" cy="640" r="128" fill="#fff6e0"/>'
        dag = ["#b3c6c3", "#8fb0b0", "#6a9699", "#477a7e", "#2f6064"]
        sis, agac, isik, on = "#fdf1dc", "#163f3f", "#2f6a5e", "#0f2f31"
    s += (f'<defs><linearGradient id="sis" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sis}" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="{sis}" stop-opacity="{.3 if gece else .62}"/></linearGradient></defs>')
    for i, renk in enumerate(dag):
        # Sivri sırt: rastgele zirveler arası düz yamaç
        y0, gen = 690 + i * 128, 190 - i * 26
        p, x, yuk = [], -120.0, True
        while x < G + 300:
            p.append((x, y0 - (gen * r.uniform(.55, 1.15) if yuk else -gen * r.uniform(0, .35))))
            x += r.uniform(95, 210) * (1 + i * .12)
            yuk = not yuk
        s += alan(p, renk)
        s += f'<rect x="0" y="{y0 - 30}" width="{G}" height="190" fill="url(#sis)"/>'
        s += f'<rect x="0" y="{y0 + 159}" width="{G}" height="{Y - y0 - 159}" fill="{karma(renk, sis, .3 if gece else .62)}"/>'
    s += alan(tepe(1290, 46, r, dalga=(.8, 2.1)), karma(agac, dag[-1], .45))
    for x, y, o in ((1500, 1290, .5), (1690, 1310, .42), (1350, 1320, .36), (980, 1330, .4)):
        s += sedir_agac(x, y, o, karma(agac, dag[-1], .3), karma(isik, dag[-1], .2), r)
    s += alan(tepe(1400, 36, r, dalga=(.7, 1.9)), on)
    for x, y, o in ((560, 1420, 1.42), (2180, 1430, 1.12), (2440, 1440, .8), (180, 1440, .86)):
        s += sedir_agac(x, y, o, agac, isik, r)
    return s


def zeytin_agac(x, y, o, govde, koyu, isik, r):
    """Kıvrık gövdeli, bulut taçlı zeytin ağacı. x,y: kökü, o: ölçek."""
    s = f'<g transform="translate({x:.0f} {y:.0f}) scale({o:.2f})">'
    s += (f'<path d="M-26 6C-10-30-34-60-14-96C-2-120-28-150-52-176L-38-184C-14-162 4-150 8-128C14-152 34-168 60-186L70-176C40-150 26-126 24-98C22-60 40-34 34 6z" fill="{govde}"/>')
    for i in range(3):
        renk = (koyu, karma(koyu, isik, .45), isik)[i]
        for _k in range(15 - i * 2):
            a, m = r.uniform(0, 6.283), r.uniform(.15, 1) ** .6
            cx, cy = 175 * m * math.cos(a) - i * 14, -228 + 74 * m * math.sin(a) - i * 17
            s += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r.uniform(44, 66) - i * 11:.0f}" ry="{r.uniform(28, 40) - i * 8:.0f}" fill="{renk}"/>'
    return s + "</g>"


def zeytin(gece):
    """Zeytin: denize inen tepelerde zeytinlik, batan güneş."""
    r = random.Random(17)
    if gece:
        s = zemin(["#0b1230", "#1c2450", "#3a3566", "#5d4a70"]) + yildizlar(r, 170, "#ffffff", 620)
        s += '<path d="M1846 258A74 74 0 1 0 1902 346A60 60 0 0 1 1846 258z" fill="#f5ecd0"/>'
        deniz_, pul, tepeler = "#262c58", "#8d86b8", ["#2b2f56", "#232a4a", "#1c2a3c", "#152430", "#0e1a22"]
        govde, koyu, isik = "#0a1216", "#16302f", "#2c4e48"
    else:
        s = zemin(["#f6b26b", "#fbc98a", "#fde1ae", "#fff0cf"])
        s += '<circle cx="1760" cy="690" r="300" fill="#fff6da" opacity=".35"/><circle cx="1760" cy="690" r="132" fill="#fffaf0"/>'
        deniz_, pul, tepeler = "#e9a86f", "#fff3d2", ["#d99a72", "#c0905f", "#97955a", "#6d8350", "#48663f"]
        govde, koyu, isik = "#4a3a2c", "#5b7a4a", "#b4c48a"
    s += f'<rect x="0" y="800" width="{G}" height="400" fill="{deniz_}"/>'
    for i in range(26):
        g = r.uniform(60, 420)
        s += f'<rect x="{1760 - g / 2 + r.uniform(-260, 260):.0f}" y="{812 + i * 9}" width="{g:.0f}" height="3" rx="1.5" fill="{pul}" opacity="{r.uniform(.25, .75):.2f}"/>'
    for i, renk in enumerate(tepeler):
        y = 850 + i * 118
        n = tepe(y, 74 - i * 5, r, dalga=(.7 + i * .12, 1.9))
        s += alan(n, renk)
        if i < 4:  # Uzaktaki zeytin sıraları
            for j in range(2 + i):
                for k in range(34 - i * 6):
                    x = k * G / (33 - i * 6) + r.uniform(-14, 14)
                    ty = min(n, key=lambda q: abs(q[0] - x))[1] + 34 + j * (24 + i * 9)
                    b = (9 + i * 6) * r.uniform(.8, 1.2)
                    s += f'<ellipse cx="{x:.0f}" cy="{ty:.0f}" rx="{b * 1.25:.0f}" ry="{b * .8:.0f}" fill="{karma(renk, koyu, .62)}"/><ellipse cx="{x - b * .25:.0f}" cy="{ty - b * .25:.0f}" rx="{b * .75:.0f}" ry="{b * .42:.0f}" fill="{karma(renk, isik, .6)}"/>'
    for x, y, o in ((1420, 1392, .72), (980, 1420, .8), (2330, 1440, 1.45), (420, 1470, 1.75)):
        s += f'<ellipse cx="{x}" cy="{y}" rx="{200 * o:.0f}" ry="{20 * o:.0f}" fill="#000" opacity=".16"/>' + zeytin_agac(x, y, o, govde, koyu, isik, r)
    return s


def karma(a, b, o):
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(m + (n - m) * o):02x}" for m, n in zip(p, q))


if __name__ == "__main__":
    for sahne in (orman, deniz, kiremit, erik, komur, cinar, bogaz, sedir, zeytin):
        for gece in (False, True):
            ad = sahne.__name__ + ("-koyu" if gece else "")
            with open(f"{sys.argv[1]}/{ad}.svg", "w", encoding="utf-8") as f:
                f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y}" viewBox="0 0 {G} {Y}">{sahne(gece)}</svg>')
