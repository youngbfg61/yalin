#!/bin/bash
# Sohbeti gerçek motor ve gerçek modelle dener: paket, indirme (yarıda kesip sürdürerek), sunucu, pencere, tarayıcı sayfası.
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq; apt-get install -y -qq --no-install-recommends curl ca-certificates >/dev/null
curl -fsSL --retry 4 -o /usr/share/keyrings/packages.mozilla.org.asc https://packages.mozilla.org/apt/repo-signing-key.gpg
printf 'Types: deb\nURIs: https://packages.mozilla.org/apt\nSuites: mozilla\nComponents: main\nSigned-By: /usr/share/keyrings/packages.mozilla.org.asc\n' > /etc/apt/sources.list.d/yalin-mozilla.sources; apt-get update -qq
apt-get install -y -qq --no-install-recommends firefox-esr xvfb xfwm4 dbus-x11 imagemagick xdotool python3 python3-gi gir1.2-gtk-3.0 gir1.2-wnck-3.0 fonts-inter curl ca-certificates librsvg2-common adwaita-icon-theme procps >/dev/null
mkdir /tmp/d; bash /k/sistem/sohbet-paketi.sh /tmp/d; apt-get install -y -qq /tmp/d/yalin-sohbet*.deb >/dev/null; dpkg -s yalin-sohbet | grep -E "Status|Version"
cp -r /k/sistem/dosyalar/usr/share/yalin-tarayici /k/sistem/dosyalar/usr/share/dagitim /usr/share/; cp -r /k/sistem/dosyalar/usr/bin/* /usr/bin/; cp -r /k/sistem/dosyalar/usr/lib/dagitim /usr/lib/
useradd -m dene
cat > /tmp/in.py <<'P'
import sys, time
sys.path.insert(0, "/usr/share/dagitim")
import sohbet
n = [0]
def il(a, b): n[0] = a
print("yarıda kesildi:", sohbet.indir(il, lambda: n[0] > 300_000_000), n[0])
t = time.time(); print("sürdü:", sohbet.indir(il, lambda: False), n[0], f"{time.time() - t:.0f} sn", sohbet.kurulu())
P
su dene -c "python3 /tmp/in.py"
cat > /tmp/ic.sh <<'I'
export LANG=C.UTF-8 DISPLAY=:7 XDG_RUNTIME_DIR=/tmp/r; mkdir -p -m700 /tmp/r; Xvfb :7 -screen 0 1280x800x24 & sleep 1; xfwm4 --compositor=on >/dev/null 2>&1 & sleep 1
YALIN_BOSTA=40 /usr/lib/dagitim/sohbet-sunucu & sleep 1
cat > /tmp/k.py <<'P'
import sys, time
sys.path.insert(0, "/usr/share/dagitim")
import sohbet
g = []
for q in ("Merhaba, sen kimsin?", "Bana domatesli makarna tarifi ver, kısa olsun.", "Peki bunu 6 kişiye çıkarırsam ne kadar makarna gerekir?", "Bugün dolar kaç lira?", "Bugün günlerden ne?", "Excel'de A1'den A10'a kadar toplamak için formül nedir?"):
    g.append({"role": "user", "content": q}); p = []; t = time.time(); ilk = []
    sohbet.konus(g, lambda m: (ilk or ilk.append(time.time() - t), p.append(m)))
    y = "".join(p); g.append({"role": "assistant", "content": y})
    print(f"\nS: {q}\nY: {y}\n  [ilk söz {ilk[0]:.1f} sn, {len(p) / max(.1, time.time() - t - ilk[0]):.1f} parça/sn]", flush=True)
P
python3 /tmp/k.py; ps -eo rss,comm | grep llama
ss -ltnp 2>/dev/null | head; ls -la /tmp/r
export XDG_CURRENT_DESKTOP=XFCE; yalin-ai >/tmp/ai.log 2>&1 & sleep 5; xdotool type --delay 30 "gökyüzü neden mavi, iki maddeyle anlat"; xdotool key Return; sleep 25; import -window root /tmp/t1.png; pkill -f bin/yalin-ai
yalin-tarayici --sorma "http://localhost:8767/" >/tmp/ff.log 2>&1 & sleep 20; xdotool type --delay 30 "Python'da listeyi ters çeviren kısa kod yaz"; xdotool key Return; sleep 25; import -window root /tmp/t2.png; cat /tmp/ai.log
pkill -f firefox; sleep 60; pgrep -a llama && echo "KAPANMADI" || echo "boşta kapandı"
I
chmod 755 /tmp/ic.sh; su dene -c "dbus-run-session bash /tmp/ic.sh" 2>/dev/null || true; sleep 2
for i in 1 2; do echo "@@RESIM t$i"; convert /tmp/t$i.png -quality 75 jpg:- | base64 -w 180; echo "@@SON"; done
