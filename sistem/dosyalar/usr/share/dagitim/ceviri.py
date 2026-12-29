"""Uygulama metinlerinin çevirisi. Türkçe asıldır; diğer dillerde ceviri-<dil>.json, yoksa İngilizce."""
import json
import os

DIL = next((os.environ[d] for d in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(d)), "tr")[:2].lower()
SOZLUK = {}
if DIL != "tr":
    for ad in ("en", DIL):
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"ceviri-{ad}.json"), encoding="utf-8") as f:
                SOZLUK.update(json.load(f))
        except OSError:
            pass


def _(metin):
    return SOZLUK.get(metin, metin)
