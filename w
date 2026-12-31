#!/bin/bash
# Kilitli kalan Intel Wi-Fi kartını uyandırır. Diske dokunmaz, hiçbir ayarı kalıcı değiştirmez
S=${DENEME_KOK:-}
bul() {
    local y
    for y in "$S"/sys/bus/pci/devices/*; do
        [ "$(cat "$y/vendor" 2>/dev/null)" = 0x8086 ] || continue
        case "$(cat "$y/class" 2>/dev/null)" in 0x0280*) echo "$y"; return ;; esac
    done
}
var() { ls -d "$K"/net/* >/dev/null 2>&1; }
kaldir() { modprobe -r iwlmld 2>/dev/null; modprobe -r iwlmvm 2>/dev/null; modprobe -r iwlwifi 2>/dev/null; sleep 1; }
yukle() {
    local i
    modprobe iwlwifi
    for i in 1 2 3 4 5 6 7 8 9 10; do var && return 0; sleep 1; done
    return 1
}
sifirla() { kaldir; echo 1 > "$K/reset"; sleep 2; yukle; }
guc() { kaldir; setpci -s "$A" CAP_PM+4.w=3; sleep 5; setpci -s "$A" CAP_PM+4.w=0; sleep 1; echo 1 > "$K/reset"; sleep 1; yukle; }
yonetim() { kaldir; modprobe -r iwlmei; modprobe -r mei_wdt; modprobe -r mei_me; echo 1 > "$K/reset"; sleep 1; yukle; }
tak() { kaldir; echo 1 > "$K/remove"; sleep 5; echo 1 > "$S/sys/bus/pci/rescan"; sleep 3; K=$(bul); [ -n "$K" ] && { var || yukle; }; }
tamam() { rfkill unblock wifi 2>/dev/null; nmcli radio wifi on 2>/dev/null; echo; echo "*** WI-FI CALISIYOR ($1) ***"; echo "Bu ekranin fotografini at."; exit 0; }
ana() {
    [ "$(id -u)" = 0 ] || { echo "Basina sudo yaz"; exit 1; }
    K=$(bul); [ -n "$K" ] || { echo "Intel Wi-Fi karti bulunamadi"; exit 1; }
    A=${K##*/}; B=$K
    var && tamam "zaten acik"
    dmesg -C 2>/dev/null
    for y in sifirla guc yonetim tak; do
        echo "Deneniyor: $y"
        $y 2>/dev/null && tamam "$y"
        [ -n "$K" ] || { K=$B; echo "  kart yeniden gorunmedi"; }
    done
    modprobe mei_me 2>/dev/null
    echo; echo "*** KART UYANMADI - bu ekranin fotografini at ***"
    echo "Model: $(cat "$S/sys/class/dmi/id/product_name" 2>/dev/null) / BIOS $(cat "$S/sys/class/dmi/id/bios_version" 2>/dev/null) / $(uname -r)"
    echo "Uyku: $(cat "$S/sys/power/mem_sleep" 2>/dev/null) / Sifirlama: $(cat "$B/reset_method" 2>/dev/null)"
    echo "AMT: $(lspci -s 00:16.3 2>/dev/null | grep . || echo yok)"
    dmesg | grep -i iwl | grep -vE 'iter|Host monitor' | sort -u -k2 | tail -8
}
ana
