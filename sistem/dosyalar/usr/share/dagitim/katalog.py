#!/usr/bin/python3
"""Yazılım Merkezi'nin kataloğu: Ubuntu ve Flathub uygulamaları tek SQLite dosyasında.
Ayrı süreçte üretilir (python3 katalog.py DİL), böylece büyük listeler pencerenin belleğinde durmaz."""
import glob
import gzip
import json
import os
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET

BICIM = "2"  # Tablo değişirse artır, eski dosya yeniden üretilir
FLATHUB = "/var/lib/flatpak/appstream/flathub/x86_64/active"
DEP11 = "/var/lib/swcatalog/yaml"
KLASOR = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "dagitim")
DOSYA = os.environ.get("DAGITIM_KATALOG") or os.path.join(KLASOR, "katalog.db")
XL = "{http://www.w3.org/XML/1998/namespace}lang"
KATLA = str.maketrans("ıİşŞğĞüÜöÖçÇâÂîÎûÛéÉ", "iissgguuooccaaiiuuee")


def sade(s):
    """Arama için: küçük harf, aksansız."""
    return re.sub(r"[^\w+#]+", " ", (s or "").translate(KATLA).lower()).strip()


def kimlik(s):
    return re.sub(r"\.desktop$", "", s or "").lower()


def imza(dil):
    """Kaynaklar değişti mi? Değişmediyse katalog yeniden üretilmez."""
    p = [BICIM, dil]
    for f in sorted(glob.glob(f"{DEP11}/*.yml.gz")) + [f"{FLATHUB}/appstream.xml.gz"]:
        try:
            s = os.stat(f)
            p.append(f"{os.path.basename(f)}:{int(s.st_mtime)}:{s.st_size}:{os.path.realpath(f)}")
        except OSError:
            pass
    return "|".join(p)


def guncel(dil):
    try:
        b = sqlite3.connect(f"file:{DOSYA}?mode=ro", uri=True)
        try:
            return b.execute("select deger from bilgi where ad='imza'").fetchone()[0] == imza(dil)
        finally:
            b.close()
    except (sqlite3.Error, TypeError):
        return False


def bicimsiz(isaretli):
    """AppStream açıklamasını (<p>, <ul>) düz metne çevirir."""
    if not isaretli:
        return ""
    s = re.sub(r"\s+", " ", isaretli)
    s = re.sub(r"\s*<li[^>]*>\s*", "\n• ", s)
    s = re.sub(r"\s*</?(p|ul|ol)[^>]*>\s*", "\n\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&")):
        s = s.replace(a, b)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


SNAP = {"firefox", "thunderbird", "chromium-browser"}  # Ubuntu'da Snap kuran boş paketler, uygulamaları Flathub'dan gelir


def debian(dil, uyg):
    import gi
    gi.require_version("AppStream", "1.0")
    from gi.repository import AppStream


    def oku(d):
        h = AppStream.Pool()
        h.set_flags(AppStream.PoolFlags.LOAD_OS_CATALOG)
        h.set_locale(d)
        h.load(None)
        b = h.get_components()
        return h, b.as_array() if hasattr(b, "as_array") else b
    _h, asil = oku("C")
    # Türkçe arayüzde İngilizce adla da bulunsun
    ing = {c.get_id(): f"{c.get_name()} {c.get_summary()}" for c in asil if c.get_kind() == AppStream.ComponentKind.DESKTOP_APP}
    del asil
    _h, liste = oku(dil)
    for c in liste:
        p = c.get_pkgname()
        if c.get_kind() != AppStream.ComponentKind.DESKTOP_APP or not p or not c.get_name() or p in SNAP:
            continue
        simge = max((i for i in c.get_icons() or [] if i.get_filename()), key=lambda i: i.get_width(), default=None)
        resim = []
        for s in c.get_screenshots_all() or []:
            g = s.get_image(1000, 600, 1)
            if g and g.get_url():
                resim.append(g.get_url())
        uzak = next((i.get_url() for i in sorted(c.get_icons() or [], key=lambda i: -i.get_width()) if i.get_kind() == AppStream.IconKind.REMOTE and i.get_url()), "")
        ge = c.get_developer()
        lisans = c.get_project_license() or ""
        uyg.setdefault(kimlik(c.get_id()), {
            "ad": c.get_name(), "ozet": c.get_summary() or "", "kategori": list(c.get_categories() or []),
            "aciklama": bicimsiz(c.get_description()), "gelistirici": (ge.get_name() if ge else "") or "", "lisans": lisans,
            "site": c.get_url(AppStream.UrlKind.HOMEPAGE) or "", "dogrulanmis": 0, "resimler": resim[:6],
            "simge": (simge.get_filename() or "") if simge else "", "simge_url": uzak or "", "deb": p, "flat": "", "flat_surum": "", "tarih": 0,
            "ara": " ".join([ing.get(c.get_id(), ""), p, *(c.get_keywords() or [])])})


def yerel(e, ad, diller):
    """Çevrilmiş alan: önce istenen dil, yoksa asıl metin."""
    bul = {}
    for x in e.findall(ad):
        bul.setdefault(x.get(XL) or "", x)
    for d in (*diller, ""):
        if d in bul:
            return bul[d], [x.text or "" for x in bul.values()]
    return None, []


def aciklama_xml(e):
    if e is None:
        return ""
    ic = ET.tostring(e, encoding="unicode")
    return bicimsiz(re.sub(r"^<description[^>]*>|</description>\s*$", "", ic))


def flathub(dil, uyg, xml=None):
    yol = xml or f"{FLATHUB}/appstream.xml.gz"
    diller = [dil.split(".")[0].replace("_", "-"), dil.split(".")[0], dil[:2]]
    with (gzip.open if yol.endswith(".gz") else open)(yol, "rb") as f:
        for _o, e in ET.iterparse(f):
            if e.tag != "component":
                continue
            paket = e.find("bundle[@type='flatpak']")
            ad, adlar = yerel(e, "name", diller)
            if e.get("type") not in ("desktop", "desktop-application") or paket is None or ad is None or not (paket.text or "").startswith("app/"):
                e.clear()
                continue
            oz, _oz = yerel(e, "summary", diller)
            ac, _ac = yerel(e, "description", diller)
            ref = paket.text.strip()
            simge = ""
            for x in e.findall("icon[@type='cached']"):
                g = f"{os.path.dirname(yol)}/icons/{x.get('width')}x{x.get('height')}/{x.text}"
                if (x.get("width") == "128" or not simge) and x.get("scale", "1") == "1":
                    simge = g
            resim = []
            for s in e.findall("screenshots/screenshot"):
                g = [(int(i.get("width") or 0), i.text) for i in s.findall("image") if (i.text or "").startswith("https://") and not i.get(XL)]
                uygun = sorted(x for x in g if 600 <= x[0] <= 1300) or sorted(g, reverse=True)
                if uygun:
                    resim.append(uygun[-1][1])
            sr = e.find("releases/release")
            deger = {v.get("key"): v.text for v in (*e.findall("custom/value"), *e.findall("metadata/value"))}
            gel, _g = yerel(e, "developer/name", diller)
            if gel is None:
                gel, _g = yerel(e, "developer_name", diller)
            k = kimlik(e.findtext("id"))
            y = {
                "ad": ad.text or "", "ozet": (oz.text if oz is not None else "") or "", "kategori": [x.text for x in e.findall("categories/category") if x.text],
                "aciklama": aciklama_xml(ac), "gelistirici": (gel.text if gel is not None else "") or "", "lisans": e.findtext("project_license") or "",
                "site": next((u.text for u in e.findall("url") if u.get("type") == "homepage"), "") or "",
                "dogrulanmis": int(deger.get("flathub::verification::verified") == "true"), "resimler": resim[:6], "simge": simge, "simge_url": next((x.text for x in e.findall("icon[@type='remote']") if (x.text or "").startswith("https://")), ""), "deb": "", "flat": ref,
                "flat_surum": (sr.get("version") if sr is not None else "") or "", "tarih": int((sr.get("timestamp") if sr is not None else 0) or 0),
                "ara": " ".join([*adlar, ref.split("/")[1], *(x.text or "" for x in e.findall("keywords/keyword")
                                                              if (x.get(XL) or "en")[:2] in ("en", dil[:2]))])}
            eski = uyg.get(k) or next((uyg[kimlik(p.text)] for p in e.findall("provides/id") if kimlik(p.text) in uyg), None)
            if eski:  # İki kaynakta da var: tek kart, Ubuntu paketi seçenek olarak durur
                y["deb"] = eski["deb"]
                y["simge"] = y["simge"] if os.path.exists(y["simge"]) else eski["simge"]
                y["simge_url"] = y["simge_url"] or eski["simge_url"]
                y["ara"] += " " + eski["ara"]
                _degistir(uyg, eski, k, y)
            else:
                uyg[k] = y
            e.clear()


def _degistir(uyg, eski, k, y):
    for a in [a for a, v in uyg.items() if v is eski]:
        del uyg[a]
    uyg[k] = y
    return uyg


def uret(dil, xml=None):
    uyg = {}
    hatalar = []
    for ad, is_ in (("debian", lambda: debian(dil, uyg)), ("flathub", lambda: flathub(dil, uyg, xml))):
        try:
            is_()
        except Exception as h:  # Bir kaynak okunamazsa öteki yine listelensin
            hatalar.append(f"{ad}: {h}")
    os.makedirs(os.path.dirname(DOSYA), exist_ok=True)
    gecici = f"{DOSYA}.{os.getpid()}"
    b = sqlite3.connect(gecici)
    b.executescript("""create table bilgi(ad text primary key, deger text);
        create table uyg(kimlik text primary key, ad text, ozet text, kategori text, aciklama text, gelistirici text, lisans text, site text,
                         dogrulanmis int, resimler text, simge text, deb text, flat text, flat_surum text, tarih int, sad text, ara text, simge_url text);
        create index i_deb on uyg(deb); create index i_flat on uyg(flat);""")
    b.executemany("insert into uyg values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
        (k, v["ad"], v["ozet"], "," + ",".join(v["kategori"]) + ",", v["aciklama"], v["gelistirici"], v["lisans"], v["site"], v["dogrulanmis"],
         json.dumps(v["resimler"]), v["simge"], v["deb"], v["flat"], v["flat_surum"], v["tarih"], sade(v["ad"]),
         " " + sade(f"{v['ad']} {v['ozet']} {v['ara']} {v['gelistirici']}"), v["simge_url"]) for k, v in uyg.items()])
    b.executemany("insert into bilgi values(?,?)", [("imza", imza(dil)), ("hata", "; ".join(hatalar))])
    b.commit()
    b.close()
    os.replace(gecici, DOSYA)
    return len(uyg), hatalar


if __name__ == "__main__":
    n, h = uret(sys.argv[1] if len(sys.argv) > 1 else "tr", sys.argv[2] if len(sys.argv) > 2 else None)
    print(n, "uygulama", *h)
