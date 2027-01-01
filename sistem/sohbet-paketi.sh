#!/bin/bash
# Kullanım: sohbet-paketi.sh <çıktı klasörü>   Yalın AI'nın sohbet motoru (llama.cpp, MIT). Dil modeli bu pakette yok,
# kullanıcı isteyince uygulama indirir. Sürüm ve özet sabit.
set -euo pipefail
. "$(dirname "$(readlink -f "$0")")/../ayarlar.conf"
CIKTI=$(readlink -f "$1"); V=1.0; L=b13841
[ ! -e "$CIKTI/yalin-sohbet_${V}_amd64.deb" ] || exit 0
G=$(mktemp -d); trap 'rm -rf "$G"' EXIT; cd "$G"
curl -sSfL --retry 6 --retry-all-errors --connect-timeout 20 --speed-limit 5000 --speed-time 30 -o l.tgz "https://github.com/ggml-org/llama.cpp/releases/download/$L/llama-$L-bin-ubuntu-x64.tar.gz"
echo "419cbe56d2c1f145ba39eeb185a40e32e719c7bb8159e1b236663f7836d0ad15  l.tgz" | sha256sum -c -
tar xf l.tgz; K=llama-$L; H=p/usr/lib/yalin-sohbet; mkdir -p p/DEBIAN $H p/usr/share/doc/yalin-sohbet
cp -a $K/llama-server $K/libllama-server-impl.so $K/libllama-common.so.1* $K/libmtmd.so.1* $K/libllama.so.1* $K/libggml.so.1* $K/libggml-base.so.1* $K/libggml-cpu-*.so $H/
cp $K/LICENSE* p/usr/share/doc/yalin-sohbet/copyright 2>/dev/null || printf 'llama.cpp, https://github.com/ggml-org/llama.cpp\nLisans: MIT. Copyright (c) 2023-2026 The ggml authors\n' > p/usr/share/doc/yalin-sohbet/copyright
chmod -R u=rwX,go=rX p; chmod 755 $H/llama-server
cat > p/DEBIAN/control <<C
Package: yalin-sohbet
Version: $V
Architecture: amd64
Maintainer: $AD <$SITE>
Depends: libc6 (>= 2.38), libstdc++6, libgcc-s1, libgomp1, libssl3t64
Installed-Size: $(du -sk p/usr | cut -f1)
Section: misc
Priority: optional
Description: $AD AI sohbet motoru
 Dil modelini bilgisayarın içinde çalıştırır (llama.cpp). Yazdıkların dışarı çıkmaz.
C
dpkg-deb --root-owner-group -Zxz -b p "$CIKTI/yalin-sohbet_${V}_amd64.deb" >/dev/null
ls -la "$CIKTI"/yalin-sohbet*
