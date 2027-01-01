#!/bin/bash
# Tek ISO üretir: USB'den dene ya da kur, UEFI (Secure Boot dahil) ve eski BIOS.
# Ubuntu 26.04 LTS üzerinde root olarak: sudo ./derle.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
PROJE=$PWD
# shellcheck source=/dev/null
. ./ayarlar.conf

[ "$(id -u)" = 0 ] || { echo "Root gerekli: sudo ./derle.sh" >&2; exit 1; }
[[ $KOD =~ ^[a-z][a-z0-9-]*$ ]] || { echo "KOD sadece küçük harf, rakam ve - içerebilir" >&2; exit 1; }
[[ $ISO_ETIKET =~ ^[A-Z0-9_]{1,32}$ ]] || { echo "ISO_ETIKET geçersiz" >&2; exit 1; }

# DENEME=1: Mozilla deposuna erişilemeyen yerde tarayıcı motoru olmadan sınar. Dağıtılacak ISO için kullanma.
DENEME=${DENEME:-}
if [ -z "$DENEME" ]; then
    # shellcheck source=/dev/null
    [ "$(. /etc/os-release; echo "${VERSION_CODENAME:-}")" = "$TEMEL" ] ||
        { echo "Derleme Ubuntu $TEMEL_NO ($TEMEL) üzerinde yapılmalı. README.md'ye bak." >&2; exit 1; }
fi
ANAHTAR=/usr/share/keyrings/ubuntu-archive-keyring.gpg
MOZILLA=/usr/share/keyrings/packages.mozilla.org.asc
MOZILLA_IZ=35BAA0B33E9EB396F59CA838C0BA5CE6DC6315A3
B="main restricted universe multiverse"
KAYNAK="deb [signed-by=$ANAHTAR] http://archive.ubuntu.com/ubuntu $TEMEL $B
deb [signed-by=$ANAHTAR] http://archive.ubuntu.com/ubuntu $TEMEL-updates $B
deb [signed-by=$ANAHTAR] http://security.ubuntu.com/ubuntu $TEMEL-security $B"
[ -n "$DENEME" ] || KAYNAK="$KAYNAK
deb [signed-by=$MOZILLA] https://packages.mozilla.org/apt mozilla main"

IS=${IS:-$PROJE/derleme}
KOK=$IS/kok
ISO=$IS/iso
mkdir -p "$IS"
exec > >(tee "$IS/derleme.log") 2>&1

coz() { for m in run sys proc dev/pts dev; do if mountpoint -q "$KOK/$m"; then umount -l "$KOK/$m"; fi; done; }
trap coz EXIT
trap 'echo "HATA: derle.sh satır $LINENO"' ERR
coz
rm -rf "$KOK" "$ISO" "$IS"/{apt,liste,paket,tema,sayfa}

echo "== 1/7 Araçlar"
export DEBIAN_FRONTEND=noninteractive
if [ -z "$DENEME" ]; then
    apt-get update
    apt-get install -y --no-install-recommends mmdebstrap ca-certificates squashfs-tools xorriso mtools dosfstools \
        librsvg2-bin python3 grub-common fonts-dejavu-core ubuntu-keyring curl gpg
    # Mozilla'nın imza anahtarı: parmak izi tutmazsa derleme durur
    curl -fsSL --retry 4 -o "$MOZILLA" https://packages.mozilla.org/apt/repo-signing-key.gpg
    gpg --show-keys --with-colons "$MOZILLA" | awk -F: '/^fpr:/{print $10; exit}' | grep -qx "$MOZILLA_IZ" ||
        { echo "Mozilla anahtarının parmak izi tutmuyor" >&2; exit 1; }
fi

echo "== 2/7 Paket adları denetleniyor"
A=$IS/apt; mkdir -p "$A"/{lists/partial,cache/archives/partial} "$IS/liste" "$IS/paket"
echo "$KAYNAK" > "$A/sources.list"
APT=(-o "Dir::Etc::sourcelist=$A/sources.list" -o Dir::Etc::sourceparts=/dev/null
     -o "Dir::State::lists=$A/lists" -o "Dir::Cache=$A/cache" -o APT::Sandbox::User=root)
apt-get "${APT[@]}" update
# pkgnames kullanma: sadece adı geçen, gerçekte olmayan paketleri de sayar
apt-cache "${APT[@]}" dumpavail | sed -n 's/^Package: //p' | sort -u > "$A/adlar"
EKSIK_TAMAM=${DENEME:+1} bash sistem/paket-sec.sh "$A/adlar" "$IS/liste" sistem/paketler/*.list

echo "== 3/7 Sistem kuruluyor"
mmdebstrap --variant=important --aptopt='APT::Install-Recommends "false"' \
    --include="$(sort -u "$IS"/liste/*.chroot | paste -sd,)" \
    "$TEMEL" "$KOK" "$A/sources.list"

echo "== 4/7 Yalın katmanı"
cp -r --no-preserve=mode,ownership sistem/iso-dosyalari/. "$KOK/"
chmod 755 "$KOK"/usr/bin/yalin-kur "$KOK"/usr/lib/yalin-kurulum/*
chmod 600 "$KOK/etc/netplan/01-network-manager-all.yaml"
bash sistem/ad-yaz.sh ayarlar.conf "$KOK"/etc/{casper.conf,polkit-1/rules.d/99-yalin-canli.rules} "$KOK/usr/share/applications/yalin-kur.desktop"
if [ -z "$DENEME" ]; then
    install -m 644 "$MOZILLA" "$KOK$MOZILLA"
    printf '# Yalın Tarayıcı motoru (firefox-esr). Ubuntu paketi Snap olduğu için Mozilla deposundan gelir\nTypes: deb\nURIs: https://packages.mozilla.org/apt\nSuites: mozilla\nComponents: main\nArchitectures: amd64\nSigned-By: %s\n' "$MOZILLA" > "$KOK/etc/apt/sources.list.d/yalin-mozilla.sources"
fi
bash sistem/paket-yap.sh "$IS/paket"
mkdir -p "$KOK/usr/lib/dagitim-paket" "$KOK/root/kanca"
cp "$IS/paket/$KOD-temel_${SURUM}_all.deb" "$KOK/usr/lib/dagitim-paket/temel.deb"
cp sistem/kancalar/*.hook.chroot "$KOK/root/kanca/"
bash sistem/ad-yaz.sh ayarlar.conf "$KOK/root/kanca"
cp -L --remove-destination /etc/resolv.conf "$KOK/etc/resolv.conf"
mount --bind /dev "$KOK/dev"; mount --bind /dev/pts "$KOK/dev/pts"
mount -t proc proc "$KOK/proc"; mount -t sysfs sys "$KOK/sys"; mount -t tmpfs run "$KOK/run"
printf '#!/bin/sh\nexit 101\n' > "$KOK/usr/sbin/policy-rc.d"; chmod 755 "$KOK/usr/sbin/policy-rc.d"
chroot "$KOK" apt-get update
mv "$KOK/etc/apt/sources.list.d/yalin-mozilla.sources" "$IS/" 2>/dev/null || true  # derleme boyunca aynı depo iki kez yazılı olmasın
for k in "$KOK"/root/kanca/*; do
    echo "-- $(basename "$k")"
    chroot "$KOK" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LC_ALL=C.UTF-8 \
        DEBIAN_FRONTEND=noninteractive sh "/root/kanca/$(basename "$k")"
done
[ -n "$DENEME" ] || mv "$IS/yalin-mozilla.sources" "$KOK/etc/apt/sources.list.d/"
chroot "$KOK" update-initramfs -u -k all

echo "== 5/7 Temizlik"
install -m 644 "$KOK/usr/share/dagitim/ubuntu.sources" "$KOK/etc/apt/sources.list.d/ubuntu.sources"
rm -f "$KOK/etc/apt/sources.list" "$KOK"/etc/apt/sources.list.d/0000sources.list "$KOK/usr/sbin/policy-rc.d" "$KOK/var/lib/dbus/machine-id"
rm -rf "$KOK/root/kanca" "$KOK"/var/lib/apt/lists/* "$KOK"/var/cache/apt/*.bin "$KOK"/var/cache/apt/archives/*.deb "$KOK"/tmp/* "$KOK"/var/log/*.log
: > "$KOK/etc/machine-id"
echo "$KOD" > "$KOK/etc/hostname"
printf '127.0.0.1\tlocalhost\n127.0.1.1\t%s\n::1\tlocalhost ip6-localhost ip6-loopback\n' "$KOD" > "$KOK/etc/hosts"

echo "== 6/7 Açılış dosyaları"
bash sistem/acilis-yap.sh "$KOK" "$ISO" "$IS"
chroot "$KOK" dpkg-query -W -f='${Package} ${Version}\n' > "$ISO/casper/filesystem.manifest"
coz
rm -f "$KOK/etc/resolv.conf"; ln -s ../run/systemd/resolve/stub-resolv.conf "$KOK/etc/resolv.conf"
echo "Sıkıştırılıyor (en uzun adım)"
mksquashfs "$KOK" "$ISO/casper/filesystem.squashfs" -noappend -no-progress -b 1M \
    -comp "${SIKISTIRMA:-xz}" -e boot/lost+found
du -sx --block-size=1 "$KOK" | cut -f1 > "$ISO/casper/filesystem.size"
(cd "$ISO" && find . -type f ! -name md5sum.txt ! -path './boot/grub/i386-pc/eltorito.img' -print0 | sort -z | xargs -0 md5sum > md5sum.txt)

echo "== 7/7 ISO yazılıyor"
CIKTI=${CIKTI:-$PROJE/cikti}; mkdir -p "$CIKTI"
AD_ISO=$KOD-$SURUM-amd64.iso
xorriso -as mkisofs -quiet -iso-level 3 -J -joliet-long -R -V "$ISO_ETIKET" -o "$CIKTI/$AD_ISO" \
    --grub2-mbr "$KOK/usr/lib/grub/i386-pc/boot_hybrid.img" -partition_offset 16 --mbr-force-bootable \
    -append_partition 2 0xEF "$IS/efi.img" -appended_part_as_gpt \
    -c boot/boot.cat -b boot/grub/i386-pc/eltorito.img \
    -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
    -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot \
    "$ISO"
cd "$CIKTI"
sha256sum "$AD_ISO" > "$AD_ISO.sha256"
ls -lh "$AD_ISO"
