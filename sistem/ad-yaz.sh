#!/bin/bash
# Kullanım: ad-yaz.sh <ayarlar.conf> <klasör>...  Dosyalardaki __AD__ gibi alanları doldurur.
set -euo pipefail
export LC_ALL=C.UTF-8
. "$1"; shift
kacis() { printf '%s' "$1" | sed 's/[&\\#]/\\&/g'; }
# ADA: aksansız ad. Secure Boot açıkken GRUB sadece gömülü yazı tipini kullanır, Türkçe harfleri gösteremez
ADA=$(printf '%s' "$AD" | sed 'y/ıİşŞğĞüÜöÖçÇ/iIsSgGuUoOcC/')
{ grep -rIlZ -E '__(AD|ADA|KOD|SURUM_ADI|SURUM|YAPAN|SITE|TEMEL_NO|TEMEL)__' "$@" || true; } | xargs -0 -r sed -i \
    -e "s#__ADA__#$(kacis "$ADA")#g" -e "s#__KOD__#$KOD#g" -e "s#__AD__#$(kacis "$AD")#g" -e "s#__SURUM_ADI__#$(kacis "$SURUM_ADI")#g" -e "s#__SURUM__#$(kacis "$SURUM")#g" \
    -e "s#__YAPAN__#$(kacis "$YAPAN")#g" -e "s#__SITE__#$(kacis "$SITE")#g" -e "s#__TEMEL_NO__#$TEMEL_NO#g" -e "s#__TEMEL__#$(kacis "$TEMEL")#g"
