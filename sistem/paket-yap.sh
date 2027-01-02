#!/bin/bash
# Kullanım: paket-yap.sh <hedef-klasör>
# Bize ait her şeyi (uygulamalar, tema, ayarlar) KOD-temel adlı tek bir .deb yapar.
# Kurulu sistemler yeni sürümü bu paketle alır.
set -euo pipefail
S=$(dirname "$(readlink -f "$0")"); K=$(dirname "$S")
. "$K/ayarlar.conf"
hedef=$(readlink -f "$1")
[[ $SURUM =~ ^[0-9][0-9.]*$ ]] || { echo "SURUM sadece rakam ve nokta içerebilir" >&2; exit 1; }
P=$(mktemp -d); trap 'rm -rf "$P"' EXIT
chmod 755 "$P"
cp -r "$S/dosyalar/." "$P/"
G=$P/usr/share/dagitim
rsvg-convert -w 256 -h 256 "$K/gorsel/logo.svg" -o "$G/calamares/logo.png"
# Duvar kağıtları, küçük resimleri ve temalar
B=$P/usr/share/backgrounds/dagitim; T=$(mktemp -d)
mkdir -p "$B" "$G/onizleme"
(cd "$S/tema" && export PYTHONDONTWRITEBYTECODE=1 && python3 duvar.py "$T" && python3 tema.py "$P" "$K/gorsel/logo.svg" && python3 simgeler.py "$P" "$K/gorsel/logo.svg")
for f in "$T"/*.svg; do
    ad=$(basename "$f" .svg)
    rsvg-convert -w 2560 "$f" -o "$B/$ad.png"
    rsvg-convert -w 336 "$f" -o "$G/onizleme/$ad.png"
done
rm -rf "$T"
# Kapadokya ve Göl: Blender ile modellenmiş 3D manzaralar (kaynakları gorsel/duvar/*.py), hazır resim olarak durur. Dağ evi, koy, akçaağaç ve çöl geliştiricinin verdiği resimlerdir, tek halleri var
for ad in kapadokya kapadokya-koyu gol gol-koyu dag-evi koy akcaagac col; do install -m644 "$K/gorsel/duvar/$ad.jpg" "$B/$ad.jpg"; install -m644 "$K/gorsel/duvar/kucuk-$ad.png" "$G/onizleme/$ad.png"; done
cp "$S/tema/renkler.py" "$G/"
cp "$K/gorsel/logo.svg" "$G/"
if [ -n "$DEPO_URL" ]; then
    [ -s "$S/anahtar/depo.gpg" ] || { echo "DEPO_URL dolu ama sistem/anahtar/depo.gpg yok. Önce ./anahtar-yap.sh" >&2; exit 1; }
    install -Dm644 "$S/anahtar/depo.gpg" "$P/usr/share/keyrings/dagitim.gpg"
    mkdir -p "$P/etc/apt/sources.list.d"
    printf 'Types: deb\nURIs: %s\nSuites: ./\nSigned-By: /usr/share/keyrings/dagitim.gpg\n' "$DEPO_URL" \
        > "$P/etc/apt/sources.list.d/dagitim.sources"
fi
bash "$S/ad-yaz.sh" "$K/ayarlar.conf" "$P"
mkdir "$P/DEBIAN"
(cd "$P" && find etc -type f -printf '/%p\n' | sort) > "$P/DEBIAN/conffiles"
cat > "$P/DEBIAN/control" <<C
Package: $KOD-temel
Version: $SURUM
Architecture: all
Maintainer: $AD <$KOD@localhost>
Depends: python3, python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, pkexec, apt, libnotify-bin, unattended-upgrades, plymouth, plymouth-themes, x11-xserver-utils, xfconf, fonts-inter, fonts-jetbrains-mono, fonts-dejavu-core, flatpak, appstream, gir1.2-appstream-1.0, gir1.2-flatpak-1.0, webp-pixbuf-loader, pciutils, mesa-utils, pulseaudio-utils, qrencode, xdotool, x11-utils, gir1.2-wnck-3.0, gir1.2-lightdm-1, openssl, x11-xkb-utils, picom, xcape, xfce4-genmon-plugin, elementary-xfce-icon-theme
Recommends: timeshift, xdg-desktop-portal-gtk
Section: misc
Priority: optional
Homepage: $SITE
Description: $AD masaüstü, ayarlar ve güncelleme araçları
 $AD dağıtımına özgü uygulamalar, tema ve sistem ayarları.
C
cp "$S/paket-postinst" "$P/DEBIAN/postinst"
cp "$S/paket-preinst" "$P/DEBIAN/preinst"
bash "$S/ad-yaz.sh" "$K/ayarlar.conf" "$P/DEBIAN"
find "$P" -type d -exec chmod 755 {} +
find "$P" -type f -exec chmod 644 {} +
chmod 755 "$P/DEBIAN/postinst" "$P/DEBIAN/preinst" "$P"/usr/bin/* "$P"/usr/lib/dagitim/* "$P"/usr/local/bin/* "$P"/usr/libexec/xfce4-screensaver/*
dpkg-deb --root-owner-group --build "$P" "$hedef/$KOD-temel_${SURUM}_all.deb"
