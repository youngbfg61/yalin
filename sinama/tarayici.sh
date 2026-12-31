#!/bin/bash
# Yalın Tarayıcı'yı Mozilla'nın firefox-esr'siyle dener: görüntü ve korumalı yayın (Widevine). docker ubuntu:26.04 içinde root çalışır.
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq; apt-get install -y -qq --no-install-recommends curl ca-certificates >/dev/null
curl -fsSL --retry 4 -o /usr/share/keyrings/packages.mozilla.org.asc https://packages.mozilla.org/apt/repo-signing-key.gpg
printf 'Types: deb\nURIs: https://packages.mozilla.org/apt\nSuites: mozilla\nComponents: main\nSigned-By: /usr/share/keyrings/packages.mozilla.org.asc\n' > /etc/apt/sources.list.d/yalin-mozilla.sources; apt-get update -qq
apt-get install -y -qq --no-install-recommends firefox-esr firefox-esr-l10n-tr xvfb xfwm4 dbus-x11 imagemagick xdotool python3 python3-gi gir1.2-gtk-3.0 fonts-inter curl libavcodec62 ca-certificates >/dev/null
firefox-esr --version
cp -r /k/sistem/dosyalar/usr/share/yalin-tarayici /usr/share/; mkdir -p /usr/share/dagitim; cp /k/sistem/dosyalar/usr/share/dagitim/* /usr/share/dagitim/ 2>/dev/null || true; cp /k/sistem/dosyalar/usr/bin/yalin-tarayici /usr/bin/
useradd -m dene; mkdir -p /s; cat > /s/eme.html <<'H'
<title>eme</title><script>
const y=async()=>{try{const a=await navigator.requestMediaKeySystemAccess("com.widevine.alpha",[{initDataTypes:["cenc"],videoCapabilities:[{contentType:'video/mp4; codecs="avc1.42E01E"'}],audioCapabilities:[{contentType:'audio/mp4; codecs="mp4a.40.2"'}]}]);await a.createMediaKeys();fetch("/SONUC-TAMAM")}catch(e){fetch("/SONUC-"+encodeURIComponent(e.name+" "+e.message));setTimeout(y,10000)}};y()</script>eme
H
cd /s; python3 -m http.server 9000 >/tmp/s.log 2>&1 &
cat > /tmp/ic.sh <<'I'
export LANG=C.UTF-8 DISPLAY=:7; Xvfb :7 -screen 0 1280x800x24 & sleep 1; xfwm4 --compositor=on >/dev/null 2>&1 & sleep 1
yalin-tarayici --sorma >/tmp/ff.log 2>&1 & sleep 22; import -window root /tmp/t1.png
yalin-tarayici https://ubuntu.com/ ; sleep 12; yalin-tarayici https://tr.wikipedia.org/ ; sleep 12; import -window root /tmp/t2.png
yalin-tarayici http://localhost:9000/eme.html; for i in $(seq 24); do sleep 10; grep -q SONUC-TAMAM /tmp/s.log && break; done; import -window root /tmp/t3.png
ls ~/.local/share/yalin-tarayici | tr '\n' ' '; ls ~/.local/share/yalin-tarayici/gmp-widevinecdm 2>&1; xdotool search --class yalin-tarayici | wc -l; ps aux | grep -c "[f]irefox-esr"
I
chmod 755 /tmp/ic.sh; su dene -c "dbus-run-session bash /tmp/ic.sh" || true
grep -o "SONUC-[^ ]*" /tmp/s.log | sort | uniq -c
for i in 1 2 3; do echo "@@RESIM t$i"; convert /tmp/t$i.png -quality 75 jpg:- | base64 -w 180; echo "@@SON"; done
