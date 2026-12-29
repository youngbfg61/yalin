#!/bin/bash
# ISO'yu sanal makinede dener: UEFI + Secure Boot ile USB'den açar, boş diske kurar, kurulan sistemi açar.
# Ekran görüntülerini günlüğe base64 olarak yazar. Kullanım: sudo sinama/sina.sh DOSYA.iso
set -u
ISO=$1; D=$(mktemp -d); C=${CIKTI:-goruntu}; mkdir -p "$C"
KOD=/usr/share/OVMF/OVMF_CODE_4M.ms.fd; DEG=/usr/share/OVMF/OVMF_VARS_4M.ms.fd
truncate -s 30G "$D/disk"
ac() { # ac usb|disk
    cp "$DEG" "$D/vars"
    U=(); [ "$1" = usb ] && U=(-drive "if=none,id=u,format=raw,readonly=on,file=$ISO" -device "usb-storage,drive=u,bootindex=1")
    qemu-system-x86_64 -machine q35,smm=on -accel kvm -cpu host -smp 4 -m 6000 \
        -global driver=cfi.pflash01,property=secure,value=on -global ICH9-LPC.disable_s3=1 \
        -drive "if=pflash,format=raw,unit=0,readonly=on,file=$KOD" -drive "if=pflash,format=raw,unit=1,file=$D/vars" \
        -vga std -device qemu-xhci -device usb-tablet "${U[@]}" -device intel-hda -device hda-duplex \
        -drive "if=none,id=d,format=raw,cache=unsafe,file=$D/disk" -device virtio-blk-pci,drive=d,bootindex=2 \
        -serial "file:$D/seri" -display none -monitor "unix:$D/mon,server,nowait" -nic user & PID=$!
    sleep 2
}
m() { echo "$1" | socat - "unix-connect:$D/mon" >/dev/null; }
t() { for k in "$@"; do m "sendkey $k"; sleep .15; done; }
g() { # g AD: ekran görüntüsü
    m "screendump $D/s.ppm"; sleep 1
    convert "$D/s.ppm" -resize '1000x>' -quality 60 "$C/$1.jpg"
    echo "@@RESIM $1"; base64 -w 1000 "$C/$1.jpg"; echo "@@SON"
}
kapat() { m "system_powerdown"; sleep "${1:-1}"; m quit; wait "$PID"; }
# Yazı: küçük harf, rakam, boşluk. TR klavyede i ayrı tuştur
y() { local s=$1 i c; for ((i = 0; i < ${#s}; i++)); do c=${s:i:1}; case $c in
    i) t apostrophe ;; ' ') t spc ;; -) t equal ;; .) t slash ;; /) t shift-7 ;; _) t shift-equal ;; *) t "$c" ;; esac; done; }

echo "== USB'den aç"
ac usb; sleep 12; g 01-menu; t ret; sleep 75; g 02-canli
t ctrl-alt-t; sleep 4; y "cat /etc/debian_version"; t ret; y "mokutil --sb-state"; t ret; sleep 2; g 03-ucbirim
echo "== Kur"
y "calamares-install-debian"; t ret; sleep 25; g 04-sihirbaz
t alt-s; sleep 4; g 05-konum; t alt-s; sleep 3; g 06-klavye; t alt-s; sleep 8
t tab tab tab; sleep 1; t up spc; sleep 4; g 07-disk
t alt-s; sleep 3; y genc; t tab tab tab; y deneme1; t tab; y deneme1; sleep 2; g 08-kullanici
t alt-s; sleep 4; g 09-ozet; t alt-k; sleep 3; t alt-k; sleep 60; g 10-kurulum; sleep 30; g 10b-kurulum
for i in $(seq 1 "${DAKIKA:-7}"); do sleep 60; done; g 11-bitti
t ctrl-alt-t; sleep 5; y "sudo cp /root/.cache/calamares/session.log /dev/tty"; t shift-s; y 0; t ret; sleep 4; g 11b-gunluk
echo "@@GUNLUK"; grep -aiE 'qml|slide|error|warn|fail' "$D/seri" | cut -c1-300 | tail -60; echo "@@GUNLUKSON"
kapat 1
echo "== Diskten aç"
ac disk; sleep 60; g 12-giris; y deneme1; t ret; sleep 30; g 13-masaustu
t ctrl-alt-t; sleep 4; y "sudo whoami"; t ret; sleep 2; y deneme1; t ret; sleep 2; y "systemctl --failed"; t ret; sleep 2; y "df -h /"; t ret; sleep 2; g 14-sudo
t meta_l-apostrophe; sleep 6; g 15-ayarlar; t alt-f4; sleep 2; t meta_l-k; sleep 9; g 16-yansit; t alt-f4; sleep 2
y firefox; t ret; sleep 15; g 17-firefox
kapat 15
