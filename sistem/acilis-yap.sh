#!/bin/bash
# Kullanım: acilis-yap.sh <kök> <iso-klasörü> <iş-klasörü>
# ISO'nun açılış kısmı: çekirdek, menü, BIOS ve UEFI yükleyicileri (Secure Boot için Debian'ın imzalı dosyaları).
set -euo pipefail
S=$(dirname "$(readlink -f "$0")"); P=$(dirname "$S")
# shellcheck source=/dev/null
. "$P/ayarlar.conf"
kok=$1; iso=$2; is=$3
mkdir -p "$iso"/{live,.disk,EFI/BOOT,boot/grub/i386-pc}
cekirdek=$(find "$kok/boot" -name 'vmlinuz-*' | sort -V | tail -1)
[ -n "$cekirdek" ] || { echo "Çekirdek bulunamadı" >&2; exit 1; }
cp -L "$cekirdek" "$iso/live/vmlinuz"
cp -L "$kok/boot/initrd.img-${cekirdek##*/vmlinuz-}" "$iso/live/initrd.img"
cp -L "$kok/boot/vmlinuz-6.8.0-163-generic" "$iso/live/vmlinuz-mint"
cp -L "$kok/boot/initrd.img-6.8.0-163-generic" "$iso/live/initrd-mint.img"
# İmzalı GRUB, ISO'yu bu dosyadan tanır
echo "$AD $SURUM amd64" > "$iso/.disk/info"

# Menü ve tema
mkdir -p "$is/tema"
(cd "$S/tema" && PYTHONDONTWRITEBYTECODE=1 python3 tema.py "$is/tema" "$P/gorsel/logo.svg")
mkdir -p "$iso/boot/grub/tema"
cp "$is/tema/usr/share/grub/themes/dagitim/"* "$iso/boot/grub/tema/"
cp "$S/acilis-menusu.cfg" "$iso/boot/grub/grub.cfg"
bash "$S/ad-yaz.sh" "$P/ayarlar.conf" "$iso/boot/grub"

# Eski BIOS
cp "$kok"/usr/lib/grub/i386-pc/*.{mod,lst} "$iso/boot/grub/i386-pc/"
mkdir -p "$kok/tmp/g"
printf 'search --no-floppy --set=root --file /.disk/info\nset prefix=($root)/boot/grub\n' > "$kok/tmp/g/on.cfg"
chroot "$kok" grub-mkimage -O i386-pc-eltorito -o /tmp/g/eltorito.img -p /boot/grub -c /tmp/g/on.cfg \
    biosdisk iso9660 search search_fs_file normal configfile part_gpt part_msdos fat ext2
mv "$kok/tmp/g/eltorito.img" "$iso/boot/grub/i386-pc/"
rm -r "$kok/tmp/g"

# UEFI: shim (Microsoft imzalı) > GRUB (dağıtım imzalı) > çekirdek (dağıtım imzalı)
# Yollar sistemin içinden çözülür: bazı dosyalar mutlak kısayoldur
bul() {
    local y
    y=$(chroot "$kok" sh -c 'for f in /usr/lib/shim/$1 /usr/lib/grub/x86_64-efi-signed/$1; do [ -e "$f" ] && { readlink -f "$f"; exit; }; done; exit 0' sh "$1")
    [ -z "$y" ] || echo "$kok$y"
}
shim=$(bul shimx64.efi.signed); grub=$(bul gcdx64.efi.signed); mm=$(bul mmx64.efi.signed); [ -n "$mm" ] || mm=$(bul mmx64.efi)
[ -n "$shim" ] && [ -n "$grub" ] || { echo "İmzalı UEFI dosyaları bulunamadı" >&2; exit 1; }
cp -L "$shim" "$iso/EFI/BOOT/BOOTX64.EFI"
cp -L "$grub" "$iso/EFI/BOOT/grubx64.efi"
[ -z "$mm" ] || cp -L "$mm" "$iso/EFI/BOOT/mmx64.efi"
boy=$(( $(du -sk "$iso/EFI" | cut -f1) + 1024 ))
rm -f "$is/efi.img"
mkfs.vfat -C -n YALINEFI "$is/efi.img" $(( (boy + 1023) / 1024 * 1024 )) >/dev/null
mcopy -s -i "$is/efi.img" "$iso/EFI" ::/
