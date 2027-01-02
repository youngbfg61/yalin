#!/bin/bash
# ISO'yu sanal makinede dener: UEFI + Secure Boot ile USB'den açar (kurulumda ağ kartı bile yok: çevrimdışı), diske kurar, kurulan sistemi açar.
# Ekran görüntülerini günlüğe base64 olarak yazar. Kullanım: sudo sinama/sina.sh DOSYA.iso [bos|cift]
#   bos : boş diske kurar, sonra uygulamaları, geri dönüş noktasını ve Windows desteğini dener
#   bios: UEFI olmadan (eski BIOS), boş diske kurar
#   ag  : internetli kurulum: son güncellemeler kurulurken yükleniyor mu, ilk açılışta bildirim geliyor mu
#   cift: Windows'a benzeyen bir diskin yanına kurar, eski dosyalar bozulmamış mı bakar
set -u
ISO=$1; TUR=${2:-bos}; D=$(mktemp -d); mkdir -p /tmp/h; C=${CIKTI:-goruntu}; mkdir -p "$C"
S=$(dirname "$(readlink -f "$0")")
KOD=/usr/share/OVMF/OVMF_CODE_4M.ms.fd; DEG=/usr/share/OVMF/OVMF_VARS_4M.ms.fd
HATA=0
kontrol() { if eval "$2"; then echo "@@GECTI $1"; else echo "@@KALDI $1"; HATA=1; fi; }
ac() { # ac usb|disk
    cp "$DEG" "$D/vars"
    U=(); [ "$1" = usb ] && U=(-drive "if=none,id=u,format=raw,readonly=on,file=$ISO" -device "usb-storage,drive=u,bootindex=1")
    AG=(-nic user); [ "$1" = usb ] && [ "$TUR" != ag ] && AG=(-nic none)  # kurulum internetsiz de bitmeli
    F=(-global driver=cfi.pflash01,property=secure,value=on -drive "if=pflash,format=raw,unit=0,readonly=on,file=$KOD" -drive "if=pflash,format=raw,unit=1,file=$D/vars")
    [ "$TUR" != bios ] || F=()
    qemu-system-x86_64 -machine q35,smm=on -accel kvm -cpu host -smp 4 -m 6000 \
        -global ICH9-LPC.disable_s3=1 "${F[@]}" \
        -vga std -device qemu-xhci -device usb-tablet "${U[@]}" -device intel-hda -device hda-duplex \
        -drive "if=none,id=d,format=raw,cache=unsafe,file=$D/disk" -device virtio-blk-pci,drive=d,bootindex=2 \
        -serial "file:$D/seri" -display none -monitor "unix:$D/mon,server,nowait" -qmp "unix:$D/qmp,server,nowait" "${AG[@]}" & PID=$!
    sleep 2
}
m() { echo "$1" | socat - "unix-connect:$D/mon" >/dev/null; }
t() { for k in "$@"; do m "sendkey $k"; sleep .15; done; }
tik() { python3 "$S/tikla.py" "$D/qmp" "$1" "$2"; }
g() { # g AD: ekran görüntüsü
    m "screendump $D/s.ppm"; sleep 1
    convert "$D/s.ppm" -resize '1000x>' -quality 60 "$C/$1.jpg"
    echo "@@RESIM $1"; base64 -w 1000 "$C/$1.jpg"; echo "@@SON"
}
kapat() { m "system_powerdown"; sleep "${1:-1}"; m quit; wait "$PID"; }
# Yazı: küçük harf, rakam, boşluk. TR klavyede i ayrı tuştur
y() { local s=$1 i c; for ((i = 0; i < ${#s}; i++)); do c=${s:i:1}; case $c in
    i) t apostrophe ;; ' ') t spc ;; -) t equal ;; .) t slash ;; /) t shift-7 ;; _) t shift-equal ;; :) t shift-slash ;; *) t "$c" ;; esac; done; }
sihirbaz() { # masaüstünden disk sayfasına kadar
    t ctrl-alt-t; sleep 4; y "lsb_release -d"; t ret; y "mokutil --sb-state"; t ret; sleep 2; g 03-ucbirim
    if [ "$TUR" = ag ]; then y "yalin-kur"; else y "yalin-kur internetsiz"; fi; t ret; sleep 25; g 04-sihirbaz
    t alt-s; sleep 4; g 05-konum; t alt-s; sleep 3; g 06-klavye; t alt-s; sleep 10
}
kur_bitir() { # disk seçildikten sonrası
    t alt-s; sleep 3; y genc; t tab tab tab; y deneme1; t tab; y deneme1; sleep 2; g 08-kullanici
    t alt-s; sleep 4; g 09-ozet; t alt-k; sleep 3; t alt-k; sleep 90; g 10-kurulum
    for i in $(seq 1 "${DAKIKA:-7}"); do sleep 60; done; g 11-bitti
}
giris() { y deneme1; t ret; sleep 30; g 13-ilk-giris; t alt-f4; sleep 2; }
ozet() { (cd "$1" && find . -type f -exec sha256sum {} +) | sort -k2; }

if [ "$TUR" = cift ]; then
    # Windows 11 kurulu bir diske benzesin: 100 MB EFI, MSR, NTFS
    truncate -s 60G "$D/disk"
    sgdisk -n1:0:+100M -t1:ef00 -c1:"EFI system partition" -n2:0:+16M -t2:0c01 -n3:0:0 -t3:0700 -c3:"Basic data partition" "$D/disk" >/dev/null
    L=$(losetup -fP --show "$D/disk"); M=$D/m; mkdir "$M"; sleep 1
    mkfs.vfat -F32 "${L}p1" >/dev/null; mkfs.ntfs -Q -L Windows "${L}p3" >/dev/null
    mount "${L}p1" "$M"; mkdir -p "$M/EFI/Microsoft/Boot" "$M/EFI/Boot"
    # Sahte önyükleyici olarak Microsoft imzalı shim: menüden zincirleme açılabildiği görülsün
    cp -L /usr/lib/shim/shimx64.efi.signed "$M/EFI/Microsoft/Boot/bootmgfw.efi"
    cp /usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed "$M/EFI/Microsoft/Boot/grubx64.efi"
    head -c 40000 /dev/urandom > "$M/EFI/Microsoft/Boot/BCD"; ozet "$M/EFI/Microsoft" > "$D/efi.once"; umount "$M"
    ntfs-3g "${L}p3" "$M"; mkdir -p "$M/Windows/System32/config" "$M/Users/ayse/Documents"
    head -c 9000000 /dev/urandom > "$M/Windows/System32/ntoskrnl.exe"; cp "$M/Windows/System32/ntoskrnl.exe" "$M/Windows/System32/winload.efi"
    for i in $(seq 40); do head -c 20000000 /dev/urandom > "$M/Users/ayse/Documents/foto$i.jpg"; done
    ozet "$M" > "$D/ntfs.once"; umount "$M"; losetup -d "$L"
    ac usb; sleep 18; t ret; sleep 80; sihirbaz; g 07-disk
    # "Yanına kur" ilk seçenek, sonra çubuktan Windows bölümü seçilir
    t tab tab tab; sleep 1; t spc; sleep 4; g 07b-yanina
    tik "${TIKX:-760}" "${TIKY:-574}"; sleep 5; g 07c-bolum
    kur_bitir; kapat 1
    L=$(losetup -fP --show "$D/disk"); sleep 1; fdisk -l "$L"
    ntfs-3g -o ro "${L}p3" "$M"; ozet "$M" > "$D/ntfs.sonra"; df -h "$M"; umount "$M"
    kontrol "Windows bölümündeki dosyalar aynı" 'cmp "$D/ntfs.once" "$D/ntfs.sonra"'
    mount -o ro "${L}p1" "$M"; ozet "$M/EFI/Microsoft" > "$D/efi.sonra"; find "$M/EFI" -type f | head -30; umount "$M"
    kontrol "Windows önyükleyicisi aynı" 'cmp "$D/efi.once" "$D/efi.sonra"'
    K=$(blkid -t TYPE=ext4 -o device "$L"p* | tail -1); kontrol "Linux bölümü var" '[ -n "$K" ]'
    if [ -n "$K" ]; then
        mount -o ro,noload "$K" "$M"; grep -i "menuentry.*windows" "$M/boot/grub/grub.cfg"; cat "$M/etc/adjtime"
        kontrol "Menüde Windows var" 'grep -qi "menuentry.*windows" "$M/boot/grub/grub.cfg"'
        kontrol "Menü 10 saniye bekliyor" 'grep -q "set timeout=10" "$M/boot/grub/grub.cfg"'
        kontrol "Donanım saati yerel" 'grep -qx LOCAL "$M/etc/adjtime"'; umount "$M"
    fi
    losetup -d "$L"
    ac disk; sleep 7; t down; sleep 1; g 20-menu; t down; sleep 1; g 20b-windows; t ret; sleep 8; g 21-windows; kapat 1
    ac disk; sleep 70; g 22-giris; giris; kapat 15
    exit $HATA
fi

truncate -s 30G "$D/disk"
echo "== USB'den aç"
ac usb; sleep 10; g 01-menu; sleep 8; t ret; sleep 80; g 02-canli
if [ "$TUR" = ag ]; then
    # Güncel ISO'da yenilenecek paket olmayabilir: kurulan sistemde iki paketi Ubuntu'nun ilk sürümüne indir, adım onları geri yükseltsin
    cat > /tmp/h/h <<'H'
cat > /usr/lib/yalin-kurulum/guncel-once <<'I'
#!/bin/sh
chroot "$1" apt-get -o APT::Sandbox::User=root update >/dev/null 2>&1
for p in tzdata curl libcurl4t64 distro-info-data; do v=$(chroot "$1" apt-cache madison $p | awk -F'|' '{print $2}' | tail -1 | tr -d ' '); [ -z "$v" ] || echo $p=$v; done | xargs chroot "$1" apt-get -y --allow-downgrades install
I
chmod 755 /usr/lib/yalin-kurulum/guncel-once
H
    (cd /tmp/h && exec python3 -m http.server 8000 >/dev/null 2>&1) &
    t ctrl-alt-t; sleep 4; y "wget 10.0.2.2:8000/h"; t ret; sleep 3; y "sudo sh h"; t ret; sleep 2; g 02b-hazirlik; y exit; t ret; sleep 1
fi
echo "== Kur"
sihirbaz; t tab tab tab; sleep 1; t up spc; sleep 4; g 07-disk; kur_bitir; kapat 1
echo "== Kurulan diski denetle"
M=$D/m; mkdir -p "$M"; L=$(losetup -fP --show "$D/disk"); sleep 1; fdisk -l "$L"
K=$(blkid -t TYPE=ext4 -o device "$L"p* | tail -1); kontrol "Linux bölümü var" '[ -n "$K" ]'
if [ -n "$K" ]; then
    mount -o ro,noload "$K" "$M"; ku() { grep -A3 "^Package: $1$" "$M/var/lib/dpkg/status" | grep -q "^Status: install ok installed"; }
    if [ "$TUR" = bios ]; then P=grub-pc; else P=grub-efi-amd64; fi
    kontrol "İnternetsiz kuruldu, önyükleyici: $P" 'ku $P && [ -s "$M/boot/grub/grub.cfg" ]'
    kontrol "Kurulum artıkları temizlendi" '! ku calamares && ! ku casper && [ ! -e "$M/usr/lib/yalin-kurulum" ] && [ ! -e "$M/etc/polkit-1/rules.d/99-yalin-canli.rules" ]'
    kontrol "Ubuntu depoları yazıldı" 'grep -q "Suites: resolute-security" "$M/etc/apt/sources.list.d/ubuntu.sources" && ! grep -rqi "debian.org" "$M/etc/apt"'
    if [ "$TUR" = ag ]; then
        grep -A3 "^Start-Date" "$M/var/log/apt/history.log" | tail -30 | cut -c1-500; ls -l "$M/var/lib/dagitim"; cat "$M/var/lib/dagitim/kurulumda-guncellendi"
        cut -c1-220 "$M/var/log/yalin-kurulum.log" | tail -90
        kontrol "Kurulurken güncellendi" '[ "$(cat "$M/var/lib/dagitim/kurulumda-guncellendi")" -ge 1 ]'
        kontrol "Kurulum izi kalmadı" '[ ! -e "$M/usr/sbin/policy-rc.d" ] && ! grep -A3 "^Package: grub-common$" "$M/var/lib/dpkg/status" | grep -q "^Status: hold"'
    fi
    kontrol "Giriş ekranı bizimki" '! grep -q "^greeter-session *= *lightdm-" "$M/etc/lightdm/lightdm.conf" 2>/dev/null'
    kontrol "Kullanıcı açıldı" '[ -d "$M/home/genc" ]'
    umount "$M"
fi
losetup -d "$L"; [ -n "$K" ] || exit 1
if [ "$TUR" = ag ]; then ac disk; sleep 60; g 12-giris; giris; for i in 1 2 3 4 5 6; do sleep 14; g "14-bildirim$i"; done; kapat 15; exit $HATA; fi
if [ "$TUR" = bios ]; then ac disk; sleep 60; g 12-giris; giris; kapat 15; exit $HATA; fi
echo "== Diskten aç"
(cd "$(dirname "$ISO")" && exec python3 -m http.server 8000 >/dev/null 2>&1) & SUNUCU=$!
ac disk; sleep 60; g 12-giris; giris
t ctrl-alt-t; sleep 4; y "sudo whoami"; t ret; sleep 2; y deneme1; t ret; sleep 2; y "systemctl --failed"; t ret; sleep 2; y "df -h /"; t ret; sleep 2; y "uname -r"; t ret; sleep 1
y "flatpak remotes"; t ret; sleep 4; g 14-sudo
t meta_l-apostrophe; sleep 6; g 15-ayarlar; t alt-f4; sleep 2; t meta_l-k; sleep 9; g 16-yansit; t alt-f4; sleep 2
t meta_l-l; sleep 6; t shift; sleep 3; t shift; sleep 2; g 16b-kilit; y deneme1; t ret; sleep 5
y "xfconf-query -c xfce4-screensaver -p /saver/enabled -n -t bool -s false"; t ret; sleep 1; y "xset s off -dpms"; t ret; sleep 1
echo "== Güncelleme ve geri dönüş noktası"
Y="sudo /usr/lib/dagitim/guncelle-yardimci"
y clear; t ret; y "$Y denetle"; t ret; sleep 40; y clear; t ret; y "$Y yukle anlik"; t ret; sleep 150; g 17-anlik
y clear; t ret; y "sudo timeshift --list"; t ret; sleep 8; g 18-anlik-liste
echo "== Windows uygulaması"
y clear; t ret; y "$Y wine"; t ret; sleep 300; g 19-wine
y clear; t ret; y "wget 10.0.2.2:8000/deneme64.exe 10.0.2.2:8000/deneme32.exe"; t ret; sleep 4
y "xdg-open deneme64.exe"; t ret; sleep 8; g 20-exe-sor; t tab tab ret; sleep 15; g 21-exe-hazirlik; sleep 60; g 22-exe
t ret; sleep 3; t ret; sleep 4; y "wine deneme32.exe"; t ret; sleep 15; g 23-exe32; t ret; sleep 3
echo "== Yazılım merkezi"
t ctrl-c; y "yazilim-merkezi"; t ret; sleep 90; g 24-yazilim
kapat 15; kill "$SUNUCU"
exit $HATA
