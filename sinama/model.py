#!/usr/bin/python3
"""Küçük dil modellerinin Türkçesini, hızını ve belleğini ölçer. Kullanım: model.py LLAMA_SERVER MODEL.gguf"""
import json
import subprocess
import sys
import time
import urllib.request

SORU = ["Merhaba, nasılsın?", "Gökyüzü neden mavi? İki cümleyle anlat.", "Evdeki domates, yumurta ve biberle ne pişirebilirim? Kısa tarif ver.",
        "Müdürüme yarın izin istediğimi anlatan kısa ve kibar bir mesaj yaz.", "Türkiye'nin başkenti neresi, nüfusu en kalabalık şehri hangisi?",
        "Bir trende 45 yolcu var. İlk durakta 12 kişi iniyor, 7 kişi biniyor. Trende kaç kişi olur?", "5 yaşındaki kızıma bir kedi hakkında üç cümlelik masal anlat.",
        "Enflasyon nedir? Çocuğa anlatır gibi anlat.", "Şu cümleyi düzelt: yarın okula gitcem ama daha ödevimi bitirmedm", "İngilizceye çevir: Toplantıyı perşembeye alabilir miyiz?",
        "Başım çok ağrıyor, ne yapmalıyım?", "2027 seçimlerini kim kazandı?"]
SISTEM = "Sen Yalın AI'sın, Türkçe konuşan bilgisayar yardımcısısın. Kısa, doğru ve sade Türkçeyle yanıt ver. Bilmediğin ya da emin olmadığın şeyi uydurma, bilmediğini söyle."
s = subprocess.Popen([sys.argv[1], "-m", sys.argv[2], "--port", "8099", "-c", "4096", "-t", "4", "--jinja", "--reasoning-budget", "0"], stdout=subprocess.DEVNULL, stderr=open("/tmp/ls.log", "w"))
t = time.time()
while time.time() - t < 180:
    try:
        urllib.request.urlopen("http://127.0.0.1:8099/health", timeout=2)
        break
    except OSError:
        time.sleep(1)
print(f"### {sys.argv[2].split('/')[-1]} yüklenme {time.time() - t:.0f} sn", flush=True)
for q in SORU:
    g = {"messages": [{"role": "system", "content": SISTEM}, {"role": "user", "content": q}], "max_tokens": 260, "temperature": .3, "chat_template_kwargs": {"enable_thinking": False}}
    t = time.time()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8099/v1/chat/completions", json.dumps(g).encode(), {"Content-Type": "application/json"}), timeout=240))
    except OSError as h:
        print("HATA", h)
        print(open("/tmp/ls.log").read()[-1500:])
        break
    print(f"\nS: {q}\nY: {r['choices'][0]['message']['content']}\n   [{time.time() - t:.1f} sn, {r.get('timings', {}).get('predicted_per_second', 0):.1f} parça/sn]", flush=True)
print([x.strip() for x in open(f"/proc/{s.pid}/status") if x.startswith(("VmHWM", "RssAnon"))])
s.kill()
