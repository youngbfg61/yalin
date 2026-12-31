#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq; apt-get install -y -qq --no-install-recommends curl ca-certificates gnupg >/dev/null 2>&1
apt-get -s --no-install-recommends install apache2-bin libapache2-mod-php mariadb-server-core mariadb-client phpmyadmin php-cli php-mysql php-xml php-mbstring php-curl php-zip php-gd php-intl php-sqlite3 php-bcmath composer git unzip podman uidmap passt slirp4netns fuse-overlayfs | grep ^Inst | awk '{print $2,$3}' | tr '\n' ' '
apt-get install -y --no-install-recommends apache2-bin libapache2-mod-php mariadb-server-core mariadb-client phpmyadmin php-mysql composer 2>&1 | tail -30
ls /etc/init.d /lib/systemd/system/*.service | grep -E "maria|apache|php"; ls /etc/apparmor.d | grep -i maria; which mariadbd mariadb-install-db apache2; apache2 -l; ls /usr/lib/apache2/modules | tr '\n' ' '
cat /etc/phpmyadmin/config.inc.php | grep -v '^ \*\|^$\|^#'; ls -la /var/lib/phpmyadmin /etc/phpmyadmin/conf.d; cat /etc/phpmyadmin/apache.conf
for u in https://packages.microsoft.com/keys/microsoft-2025.asc https://packages.microsoft.com/keys/microsoft.asc; do echo "@@ANAHTAR $u"; curl -sSf $u | tee /tmp/k.asc; gpg --show-keys /tmp/k.asc; done
for r in debian/13/prod/dists/trixie repos/code/dists/stable; do curl -sSfI https://packages.microsoft.com/$r/InRelease | head -1; curl -sSf https://packages.microsoft.com/$r/InRelease > /tmp/ir; gpg --verify /tmp/ir 2>&1 | grep -i key; done
curl -sSf https://packages.microsoft.com/debian/13/prod/dists/trixie/main/binary-amd64/Packages | grep "^Package: dotnet-sdk\|^Package: .*sql" | sort -u
curl -sS https://mcr.microsoft.com/v2/mssql/server/tags/list | tr ',' '\n' | grep -E "20(22|25)-latest"
