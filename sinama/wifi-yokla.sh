#!/bin/bash
# wifi-yokla.sh PAKET...: paketleri yedek depodan, yeni çekirdeğe derleyerek kurar
export DEBIAN_FRONTEND=noninteractive
printf 'deb http://deb.debian.org/debian trixie-backports main contrib non-free-firmware non-free\ndeb http://deb.debian.org/debian trixie contrib non-free non-free-firmware\n' > /etc/apt/sources.list.d/b.list
apt-get update -qq
apt-get install -y -qq --no-install-recommends -t trixie-backports linux-headers-amd64 dkms openssl gcc make >/tmp/h 2>&1 || tail /tmp/h
apt-get install -y -qq --no-install-recommends -t trixie-backports "$@" >/tmp/n.log 2>&1; k=$?
dpkg -l "$@" | tail -n +6; dkms status; grep -E "^Setting up|rror" /tmp/n.log | tail -8
[ $k = 0 ] && dkms status | grep -q installed && echo "@@DERLENDI $*" || { echo "@@OLMADI $*"; grep -h "error:" /var/lib/dkms/*/*/build/make.log | head -8; }
