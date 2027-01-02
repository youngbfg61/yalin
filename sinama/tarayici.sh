#!/bin/bash
# Yalın Tarayıcı'yı Mozilla'nın firefox-esr'siyle dener: görüntü ve korumalı yayın (Widevine). docker ubuntu:26.04 içinde root çalışır.
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq; apt-get install -y -qq --no-install-recommends curl ca-certificates >/dev/null
curl -fsSL --retry 4 -o /usr/share/keyrings/packages.mozilla.org.asc https://packages.mozilla.org/apt/repo-signing-key.gpg
printf 'Types: deb\nURIs: https://packages.mozilla.org/apt\nSuites: mozilla\nComponents: main\nSigned-By: /usr/share/keyrings/packages.mozilla.org.asc\n' > /etc/apt/sources.list.d/yalin-mozilla.sources; apt-get update -qq
apt-get install -y -qq --no-install-recommends firefox-esr firefox-esr-l10n-tr xvfb xfwm4 dbus-x11 imagemagick xdotool python3 python3-gi gir1.2-gtk-3.0 fonts-inter curl libavcodec62 ca-certificates locales xfconf fonts-noto-core >/dev/null
locale-gen tr_TR.UTF-8 >/dev/null 2>&1 || { echo "tr_TR.UTF-8 UTF-8" > /etc/locale.gen; locale-gen >/dev/null; }
firefox-esr --version; ls -d /usr/lib/firefox-esr/defaults/pref
cp -r /k/sistem/dosyalar/usr/share/yalin-tarayici /usr/share/; mkdir -p /usr/share/dagitim; cp /k/sistem/dosyalar/usr/share/dagitim/* /usr/share/dagitim/ 2>/dev/null || true; cp /k/sistem/dosyalar/usr/bin/yalin-tarayici /usr/bin/; cp -r /k/sistem/dosyalar/usr/lib/firefox-esr/. /usr/lib/firefox-esr/; cp /k/sistem/tema/renkler.py /usr/share/dagitim/; mkdir -p /usr/share/backgrounds/dagitim; cp /k/gorsel/duvar/*.jpg /usr/share/backgrounds/dagitim/
useradd -m dene; mkdir -p /s; cat > /s/eme.html <<'H'
<title>eme</title><script>
const y=async()=>{try{const a=await navigator.requestMediaKeySystemAccess("com.widevine.alpha",[{initDataTypes:["cenc"],videoCapabilities:[{contentType:'video/mp4; codecs="avc1.42E01E"'}],audioCapabilities:[{contentType:'audio/mp4; codecs="mp4a.40.2"'}]}]);await a.createMediaKeys();fetch("/SONUC-TAMAM")}catch(e){fetch("/SONUC-"+encodeURIComponent(e.name+" "+e.message));setTimeout(y,10000)}};y()</script>eme
H
cd /s; python3 -m http.server 9000 >/tmp/s.log 2>&1 &
cat > /tmp/ic.sh <<'I'
export LANG=tr_TR.UTF-8 DISPLAY=:7 XDG_CURRENT_DESKTOP=XFCE YALIN_IZ=/tmp/iz.txt; Xvfb :7 -screen 0 1280x800x24 & sleep 1; xfwm4 --compositor=on >/dev/null 2>&1 & sleep 1
P=~/.local/share/yalin-tarayici; cek() { import -window root /tmp/t$1.png; }
mkdir -p ~/.config; echo /usr/share/backgrounds/dagitim/dag-evi.jpg > ~/.config/dagitim-duvar
yalin-tarayici --sorma >/tmp/ff.log 2>&1 & sleep 20; cek 1; xdotool getactivewindow getwindowname
yalin-tarayici https://ubuntu.com/ ; sleep 9; yalin-tarayici https://tr.wikipedia.org/ ; sleep 10; cek 2; xdotool getactivewindow getwindowname
xdotool key ctrl+t; sleep 4; cek 3; xdotool key ctrl+w; sleep 1; xdotool key alt+f; sleep 1; xdotool key Escape; xdotool key ctrl+l; xdotool type --delay 60 ubuntu; sleep 3; cek 4; xdotool key Escape Escape
yalin-tarayici http://localhost:9000/eme.html; for i in $(seq 24); do sleep 10; grep -q SONUC-TAMAM /tmp/s.log && break; done
for i in 1 2 3; do for u in https://ubuntu.com/ https://tr.wikipedia.org/ https://www.debian.org/ https://github.com/; do yalin-tarayici $u; sleep 3; done; done; sleep 5
xdotool key ctrl+q; sleep 6; pkill firefox; sleep 3; rm -f $P/lock
# Koyu kip, erik teması, sık girilenler
(xfconf-query -c xsettings -p /Net/ThemeName -n -t string -s Yalin-erik-koyu) 2>&1; echo /usr/share/backgrounds/dagitim/col.jpg > ~/.config/dagitim-duvar
echo 'user_pref("ui.systemUsesDarkTheme", 1); user_pref("layout.css.prefers-color-scheme.content-override", 0);' > $P/kendi.js
yalin-tarayici >>/tmp/ff.log 2>&1 & sleep 14; cek 5; yalin-tarayici https://github.com/ ; sleep 9; cek 6; xdotool getactivewindow getwindowname; xdotool key ctrl+t; sleep 4; cek 8
yalin-tarayici --private-window https://www.debian.org/; sleep 9; cek 7
echo "== iz"; cat /tmp/iz.txt; echo; xdotool getactivewindow getwindowname; grep -o "nav-bar[^]]*" $P/prefs.js | head -2; grep -o 'SIK=.\{200\}' $P/yeni/index.html; ls $P/gmp-widevinecdm 2>&1; xdotool search --class yalin-tarayici | wc -l; ps aux | grep -c "[f]irefox-esr"
I
chmod 755 /tmp/ic.sh; su dene -c "dbus-run-session bash /tmp/ic.sh" || true
grep -o "SONUC-[^ ]*" /tmp/s.log | sort | uniq -c
for i in 1 2 3 4 5 6 7 8; do echo "@@RESIM t$i"; convert /tmp/t$i.png -quality 78 jpg:- | base64 -w 180; echo "@@SON"; done
