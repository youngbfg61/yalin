#!/usr/bin/python3
"""Sesli komut sınaması: Türkçe konuşma üretir (piper), çevrimdışı tanıyıcı (vosk) ne anlıyor bakar.
Kullanım: ses.py MODEL PIPER_SESİ"""
import json
import subprocess
import sys
import time
import wave

import vosk

vosk.SetLogLevel(-1)
KOMUTLAR = ["yalın firefox'u aç", "yalın sesi kıs", "yalın sesi aç", "yalın sesim çıkmıyor", "yalın internet yok", "yalın ekranı kilitle", "yalın bilgisayarı kapat",
            "yalın hesap makinesini aç", "yalın ekran görüntüsü al", "yalın yazılım merkezini aç", "yalın karanlık moda geç", "yalın saat kaç", "yalın yardım et",
            "yalın dosyaları aç", "yalın güncelleme var mı"]
ALAKASIZ = ["bugün hava çok güzel dışarı çıkalım mı", "akşama ne yemek yapsak acaba", "yarın toplantı saat onda başlıyor"]
t = time.time()
model = vosk.Model(sys.argv[1])
print(f"model {time.time() - t:.1f} sn,", [x for x in open("/proc/self/status") if x.startswith("VmRSS")][0].strip())
sozluk = sorted({s for k in KOMUTLAR for s in k.replace("'", " ").split()})
print("sözlükte olmayan:", [s for s in {*sozluk, "firefoxu", "fayrfoks", "ayrfoks"} if model.vosk_model_find_word(s) < 0])


def tani(dosya, dilbilgisi=None):
    w = wave.open(dosya)
    r = vosk.KaldiRecognizer(model, w.getframerate(), *([json.dumps(dilbilgisi, ensure_ascii=False)] if dilbilgisi else []))
    while True:
        v = w.readframes(4000)
        if not v:
            return json.loads(r.FinalResult())["text"]
        r.AcceptWaveform(v)


for m in KOMUTLAR + ALAKASIZ:
    subprocess.run(["piper", "-m", sys.argv[2], "-f", "/tmp/s.wav"], input=m, text=True, check=True, capture_output=True)
    t = time.time()
    a = tani("/tmp/s.wav")
    print(f"{m!r:48} serbest: {a!r:46} sınırlı: {tani('/tmp/s.wav', KOMUTLAR + ['[unk]'])!r}  {time.time() - t:.1f} sn")
