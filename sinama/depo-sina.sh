#!/bin/bash
# Güncelleme deposunu Debian'ın kendi apt'siyle dener: imza geçerli mi, paket görünüyor ve iniyor mu?
# Kullanım (debian:trixie içinde): depo-sina.sh DEPO_KLASÖRÜ ANAHTAR.gpg PAKET SÜRÜM
set -euo pipefail
D=$(readlink -f "$1"); A=$(readlink -f "$2")
T=$(mktemp -d); mkdir -p "$T/l/partial" "$T/a/partial"; chmod -R a+rX "$T"
printf 'Types: deb\nURIs: file:%s\nSuites: ./\nSigned-By: %s\n' "$D" "$A" > "$T/d.sources"
O=(-o "Dir::Etc::SourceList=$T/d.sources" -o Dir::Etc::SourceParts=/dev/null -o "Dir::State::Lists=$T/l" -o APT::Update::Error-Mode=any -o APT::Sandbox::User=root)
apt-get "${O[@]}" update
SON=$(apt-cache "${O[@]}" policy "$3" | awk '/Candidate|Aday/{print $2}')
[ "$SON" = "$4" ] || { echo "Depoda $3 $4 bekleniyordu, bulunan: $SON" >&2; exit 1; }
cd "$T" && apt-get "${O[@]}" download "$3" && dpkg-deb -I "$3"_*.deb | grep -E 'Package|Version'
# Değiştirilmiş depo reddedilmeli
cp -r "$D" "$T/bozuk"; sed -i '0,/Origin:/s//Origin: x/' "$T/bozuk/InRelease"
sed -i "s#^URIs:.*#URIs: file:$T/bozuk#" "$T/d.sources"
if apt-get "${O[@]}" update >/dev/null 2>&1; then echo "Bozuk imza kabul edildi!" >&2; exit 1; fi
echo "Depo sağlam: $3 $4, bozuk imza reddediliyor"
