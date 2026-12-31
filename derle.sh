#!/bin/bash
# Tek ISO üretir: USB'den dene ya da kur, UEFI (Secure Boot dahil) ve eski BIOS.
# Debian 13 üzerinde root olarak: sudo ./derle.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
PROJE=$PWD
# shellcheck source=/dev/null
. ./ayarlar.conf

[ "$(id -u)" = 0 ] || { echo "Root gerekli: sudo ./derle.sh" >&2; exit 1; }
[[ $KOD =~ ^[a-z][a-z0-9-]*$ ]] || { echo "KOD sadece küçük harf, rakam ve - içerebilir" >&2; exit 1; }
[[ $ISO_ETIKET =~ ^[A-Z0-9_]{1,32}$ ]] || { echo "ISO_ETIKET geçersiz" >&2; exit 1; }

# DENEME=noble: Debian deposuna erişilemeyen yerde aynı adımları Ubuntu paketleriyle sınar. Dağıtılacak ISO için kullanma.
DENEME=${DENEME:-}
if [ -z "$DENEME" ]; then
    # shellcheck source=/dev/null
    [ "$(. /etc/os-release; echo "${VERSION_CODENAME:-}")" = "$TEMEL" ] ||
        { echo "Derleme Debian $TEMEL üzerinde yapılmalı. README.md'ye bak." >&2; exit 1; }
    ANAHTAR=$(find /usr/share/keyrings -name 'debian-archive-keyring.*' 2>/dev/null | sort | head -1)
    B="main contrib non-free-firmware"
    KAYNAK="deb [signed-by=$ANAHTAR] http://deb.debian.org/debian $TEMEL $B
deb [signed-by=$ANAHTAR] http://deb.debian.org/debian $TEMEL-updates $B
deb [signed-by=$ANAHTAR] http://security.debian.org/debian-security $TEMEL-security $B"
    SURUM_ADI=$TEMEL
else
    B="main universe restricted"
    KAYNAK="deb http://archive.ubuntu.com/ubuntu $DENEME $B
deb http://archive.ubuntu.com/ubuntu $DENEME-updates $B"
    SURUM_ADI=$DENEME
fi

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
        librsvg2-bin python3 grub-common fonts-dejavu-core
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
[ -z "$DENEME" ] || echo grub-gfxpayload-lists > "$IS/liste/deneme.chroot"

echo "== 3/7 Sistem kuruluyor"
mmdebstrap --variant=important --aptopt='APT::Install-Recommends "false"' \
    --include="$(sort -u "$IS"/liste/*.chroot | paste -sd,)" \
    "$SURUM_ADI" "$KOK" "$A/sources.list"

echo "== 4/7 Yalın katmanı"
cp -r sistem/iso-dosyalari/. "$KOK/"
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
for k in "$KOK"/root/kanca/*; do
    echo "-- $(basename "$k")"
    chroot "$KOK" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LC_ALL=C.UTF-8 \
        DEBIAN_FRONTEND=noninteractive sh "/root/kanca/$(basename "$k")"
done
chroot "$KOK" update-initramfs -u -k all

echo "== 5/7 Temizlik"
cp "$KOK/usr/share/dagitim/sources.list" "$KOK/etc/apt/sources.list"
rm -f "$KOK"/etc/apt/sources.list.d/0000sources.list "$KOK/usr/sbin/policy-rc.d" "$KOK/var/lib/dbus/machine-id"
rm -rf "$KOK/root/kanca" "$KOK"/var/lib/apt/lists/* "$KOK"/var/cache/apt/*.bin "$KOK"/var/cache/apt/archives/*.deb "$KOK"/tmp/* "$KOK"/var/log/*.log
: > "$KOK/etc/machine-id"
echo "$KOD" > "$KOK/etc/hostname"
printf '127.0.0.1\tlocalhost\n127.0.1.1\t%s\n::1\tlocalhost ip6-localhost ip6-loopback\n' "$KOD" > "$KOK/etc/hosts"

echo "== 6/7 Açılış dosyaları"
bash sistem/acilis-yap.sh "$KOK" "$ISO" "$IS"
coz
rm -f "$KOK/etc/resolv.conf"; ln -s ../run/NetworkManager/resolv.conf "$KOK/etc/resolv.conf"
echo "Sıkıştırılıyor (en uzun adım)"
mksquashfs "$KOK" "$ISO/live/filesystem.squashfs" -noappend -no-progress -b 1M \
    -comp "${SIKISTIRMA:-xz}" -e boot/lost+found
du -sx --block-size=1 "$KOK" | cut -f1 > "$ISO/live/filesystem.size"
(cd "$ISO" && find . -type f ! -name md5sum.txt ! -path './boot/grub/i386-pc/eltorito.img' -print0 | sort -z | xargs -0 md5sum > md5sum.txt)

echo "== 7/7 ISO yazılıyor"
CIKTI=${CIKTI:-$PROJE/cikti}; mkdir -p "$CIKTI"
AD_ISO=$KOD-$SURUM-wifi-deneme-amd64.iso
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
