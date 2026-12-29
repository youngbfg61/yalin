#!/bin/bash
# Güncelleme deposunun imza anahtarını bir kez üretir. Kendi bilgisayarında çalıştır.
set -euo pipefail
[ -z "${GIZLI:-}" ] || GIZLI=$(readlink -m "$GIZLI")
cd "$(dirname "$(readlink -f "$0")")"
. ./ayarlar.conf
[ ! -e sistem/anahtar/depo.gpg ] || { echo "Anahtar zaten var. Değiştirirsen kurulu sistemler güncelleme alamaz." >&2; exit 1; }
G=$(mktemp -d); trap 'gpgconf --homedir "$G" --kill all; rm -rf "$G"' EXIT
export GNUPGHOME=$G
gpg --batch --quiet --passphrase '' --quick-gen-key "$KOD depo <$KOD@localhost>" ed25519 sign never
gpg --export > sistem/anahtar/depo.gpg
(umask 077; gpg --armor --export-secret-keys > "${GIZLI:=GIZLI-ANAHTAR.asc}")
echo "Hazır."
echo "1) GIZLI-ANAHTAR.asc içeriğini GitHub'da DEPO_ANAHTARI adlı gizli değere yapıştır (Settings > Secrets and variables > Actions)."
echo "2) Dosyayı güvenli bir yerde yedekle. Kimseyle paylaşma, depoya gönderme. Kaybedersen güncelleme yayınlayamazsın."
