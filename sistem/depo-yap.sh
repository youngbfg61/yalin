#!/bin/bash
# Kullanım: depo-yap.sh <klasör>   İçindeki .deb dosyalarından imzalı APT deposu yapar.
# İmza anahtarı gpg'de yüklü olmalı.
set -euo pipefail
. "$(dirname "$(readlink -f "$0")")/../ayarlar.conf"
cd "$1"
apt-ftparchive packages . > Packages
gzip -9kf Packages
apt-ftparchive -o "APT::FTPArchive::Release::Origin=$KOD" -o "APT::FTPArchive::Release::Label=$KOD" release . > /tmp/Release.$$
mv /tmp/Release.$$ Release
gpg --batch --yes --clearsign -o InRelease Release
