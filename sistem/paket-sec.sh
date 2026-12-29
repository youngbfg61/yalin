#!/bin/bash
# EKSIK_TAMAM=1: eksikleri atla (sadece deneme derlemesi).
# Kullanım: paket-sec.sh <depodaki-adlar> <hedef-klasör> <liste>...
# "a|b": var olan ilk paket. "a?": yoksa atla. Zorunlu bir paket yoksa hata verir.
set -euo pipefail
adlar=$1; hedef=$2; shift 2
hata=0
for liste in "$@"; do
    cikti="$hedef/$(basename "$liste").chroot"
    : > "$cikti"
    while IFS= read -r satir; do
        satir=${satir%%#*}; satir=${satir//[[:space:]]/}
        [ -n "$satir" ] || continue
        istege=0
        [[ $satir == *\? ]] && { istege=1; satir=${satir%\?}; }
        bulundu=
        IFS='|' read -ra secenekler <<< "$satir"
        for p in "${secenekler[@]}"; do
            if grep -qxF -- "$p" "$adlar"; then bulundu=$p; break; fi
        done
        if [ -n "$bulundu" ]; then echo "$bulundu" >> "$cikti"
        elif [ $istege = 1 ]; then echo "Atlandı (depoda yok): $satir"
        elif [ -n "${EKSIK_TAMAM:-}" ]; then echo "Denemede atlandı: $satir"
        else echo "HATA: depoda yok: $satir ($(basename "$liste"))" >&2; hata=1
        fi
    done < "$liste"
done
exit $hata
