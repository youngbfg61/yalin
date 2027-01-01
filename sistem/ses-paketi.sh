#!/bin/bash
# Kullanım: ses-paketi.sh <çıktı klasörü>   Yalın AI'nın kulağı: çevrimdışı Türkçe tanıma (Vosk, Apache-2.0).
# Ayrı paket: 35 MB, isteyen ilk mikrofon basışında kurar. Dosyalar sabitlenmiş özetleriyle doğrulanır.
set -euo pipefail
. "$(dirname "$(readlink -f "$0")")/../ayarlar.conf"
CIKTI=$(readlink -f "$1"); SES_SURUM=1.0
[ ! -e "$CIKTI/yalin-ses_${SES_SURUM}_amd64.deb" ] || exit 0
G=$(mktemp -d); trap 'rm -rf "$G"' EXIT; cd "$G"
pip download -q --no-deps --python-version 3.12 --platform manylinux2010_x86_64 --only-binary=:all: vosk==0.3.45 -d .
mv vosk-*.whl vosk.whl
curl -sSfL --retry 6 --retry-all-errors --connect-timeout 20 --speed-limit 5000 --speed-time 30 -o tr.zip https://alphacephei.com/vosk/models/vosk-model-small-tr-0.3.zip
sha256sum -c - <<S
25e025093c4399d7278f543568ed8cc5460ac3a4bf48c23673ace1e25d26619f  vosk.whl
8c8d07cec1bce31add14967c16891c84152cdf76d391e33c08278119b9ea96e5  tr.zip
S
mkdir -p p/DEBIAN p/usr/lib/yalin-ses p/usr/share/doc/yalin-ses
unzip -q vosk.whl vosk/libvosk.so; unzip -q tr.zip
install -m644 vosk/libvosk.so p/usr/lib/yalin-ses/libvosk.so
strip --strip-unneeded p/usr/lib/yalin-ses/libvosk.so || true
mv vosk-model-small-tr-0.3 p/usr/lib/yalin-ses/tr
printf 'Vosk 0.3.45 ve vosk-model-small-tr-0.3, Alpha Cephei Inc., https://alphacephei.com/vosk\nLisans: Apache-2.0, /usr/share/common-licenses/Apache-2.0\n' > p/usr/share/doc/yalin-ses/copyright
chmod -R u=rwX,go=rX p
cat > p/DEBIAN/control <<C
Package: yalin-ses
Version: $SES_SURUM
Architecture: amd64
Maintainer: $AD <$SITE>
Depends: libc6, libstdc++6, libgcc-s1, pulseaudio-utils
Installed-Size: $(du -sk p/usr | cut -f1)
Section: sound
Priority: optional
Description: $AD AI için çevrimdışı Türkçe konuşma tanıma
 Mikrofondan söyleneni bilgisayarın içinde yazıya çevirir. İnternet kullanmaz.
C
dpkg-deb --root-owner-group -Zxz -b p "$CIKTI/yalin-ses_${SES_SURUM}_amd64.deb" >/dev/null
ls -la "$CIKTI"/yalin-ses*
