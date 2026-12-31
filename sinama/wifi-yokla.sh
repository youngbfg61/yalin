#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
echo "deb http://deb.debian.org/debian trixie-backports main contrib non-free-firmware non-free" > /etc/apt/sources.list.d/b.list
echo "deb http://deb.debian.org/debian trixie contrib non-free non-free-firmware" >> /etc/apt/sources.list.d/b.list
apt-get update -qq
for p in linux-image-amd64 linux-headers-amd64 firmware-iwlwifi firmware-realtek firmware-mediatek firmware-atheros firmware-qcom-soc firmware-brcm80211 firmware-misc-nonfree firmware-amd-graphics firmware-intel-graphics firmware-nvidia-graphics firmware-sof-signed broadcom-sta-dkms nvidia-driver wireless-regdb firmware-b43-installer; do echo "@@ $p"; apt-cache madison $p; done
apt-get -s install linux-image-amd64/trixie-backports firmware-realtek/trixie-backports | grep ^Inst
apt-get install -y -qq --no-install-recommends linux-headers-amd64/trixie-backports $(apt-cache depends linux-headers-amd64/trixie-backports 2>/dev/null | sed -n 's/.*Depends: \(linux-headers-[0-9].*\)/\1\/trixie-backports/p') dkms broadcom-sta-dkms >/tmp/b.log 2>&1; tail -15 /tmp/b.log
k=$(ls /usr/src | sed -n 's/^linux-headers-\([0-9].*amd64\)$/\1/p' | tail -1); echo "K=$k"
dkms install broadcom-sta/$(ls /var/lib/dkms/broadcom-sta 2>/dev/null | grep '^[0-9]' | head -1) -k $k 2>&1 | tail -8; dkms status
apt-get install -y -qq --no-install-recommends nvidia-kernel-dkms/trixie-backports >/tmp/n.log 2>&1 || apt-get install -y -qq --no-install-recommends nvidia-kernel-dkms >/tmp/n.log 2>&1; tail -4 /tmp/n.log
v=$(ls /var/lib/dkms | grep nvidia); dkms install $v/$(ls /var/lib/dkms/$v | grep '^[0-9]' | head -1) -k $k 2>&1 | tail -6; dkms status
