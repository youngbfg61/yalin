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


if __name__ == "__main__":
    for sahne in (orman, deniz, kiremit, erik, komur):
        for gece in (False, True):
            ad = sahne.__name__ + ("-koyu" if gece else "")
            with open(f"{sys.argv[1]}/{ad}.svg", "w", encoding="utf-8") as f:
                f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y}" viewBox="0 0 {G} {Y}">{sahne(gece)}</svg>')
