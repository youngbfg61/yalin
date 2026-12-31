#!/bin/bash
# Yalın Geliştirici'yi Debian'da gerçek paketlerle dener. docker debian:trixie içinde root.
export DEBIAN_FRONTEND=noninteractive
H=0; k() { if eval "$2"; then echo "@@TAMAM $1"; else echo "@@KALDI $1"; H=1; fi; }
apt-get update -qq; apt-get install -y -qq --no-install-recommends curl ca-certificates python3 procps iproute2 >/dev/null 2>&1
mkdir -p /usr/lib/dagitim; cp -r /k/sistem/dosyalar/usr/share/dagitim /usr/share/; cp /k/sistem/dosyalar/usr/lib/dagitim/* /usr/lib/dagitim/; cp /k/sistem/dosyalar/usr/share/keyrings/* /usr/share/keyrings/
useradd -m dene
/usr/lib/dagitim/guncelle-yardimci gelistirici web >/tmp/w.log 2>&1 || { tail -30 /tmp/w.log; exit 1; }
k "Sistem servisi kurulmadı" '! ls /lib/systemd/system | grep -E "^(apache2|mariadb|php.*fpm)"'
cat > /tmp/ic.sh <<'I'
export LANG=C.UTF-8 XDG_RUNTIME_DIR=/tmp/r; mkdir -m700 /tmp/r; cd
/usr/lib/dagitim/gelistirici-calistir veritabani >/tmp/vt.log 2>&1 & /usr/lib/dagitim/gelistirici-calistir web >/tmp/web.log 2>&1 &
sleep 15; tail -5 /tmp/vt.log /tmp/web.log
H=0; k() { if eval "$2"; then echo "@@TAMAM $1"; else echo "@@KALDI $1"; H=1; fi; }
c() { curl -sS -m 20 --resolve "*:8080:127.0.0.1" "$@"; }
k "Örnek proje açılıyor" 'c http://ornek.localhost:8080/ | grep -q "PHP 8"'
k "Liste açılıyor" 'c http://localhost:8080/ | grep -q ornek'
k "Yabancı adla gelen istek reddediliyor" '[ $(c -o /dev/null -w "%{http_code}" -H "Host: kotu.com" http://localhost:8080/) = 403 ]'
k "Sadece bu bilgisayara açık" '! ss -ltnH | grep -E ":(8080|3306) " | grep -v "127.0.0.1:"'
k "phpMyAdmin parola sormadan açılıyor" 'c -L -c /tmp/r/c -b /tmp/r/c http://localhost:8080/phpmyadmin/ > /tmp/r/p.html; grep -q "server_databases\|index.php?route=/server/databases" /tmp/r/p.html'
grep -oE "(error|warning|notice)[^<]{0,160}" /tmp/r/p.html | sort -u | head -8
cat > /tmp/r/y.py <<'P'
import sys, traceback
sys.path.insert(0, "/usr/share/dagitim")
import gelistirici as g
print(g.php_surum(), g.projeler(), g.ad_yap("Benim İlk Sitem!"), g.web_kurulu())
for f, a in ((g.proje_wordpress, "blog"), (g.proje_laravel, "dukkan")):
    try: print(f(a))
    except Exception: traceback.print_exc()
for a in ("../kotu", "Büyük", "blog"):
    try: g.proje_bos(a); print("@@KALDI", a)
    except OSError as h: print("beklenen:", h)
print(g.sorgu("SHOW DATABASES").split())
P
python3 /tmp/r/y.py; python3 /usr/lib/dagitim/gelistirici-calistir yenile; sleep 3
k "WordPress kurulum sayfası" 'c -L http://blog.localhost:8080/ | grep -qi "wordpress"'; c -L http://blog.localhost:8080/ | grep -o "<title>[^<]*"
k "Laravel açılıyor" 'c http://dukkan.localhost:8080/ | grep -qi laravel'
k ".env gizli" '[ $(c -o /dev/null -w "%{http_code}" http://localhost:8080/dukkan/.env) = 403 ]'
cat ~/.local/share/yalin-gelistirici/apache-hata.log | tail -15; ls -la ~/.config/yalin-gelistirici; ps -eo rss,args | grep -E "[a]pache2|[m]ariadbd" | cut -c1-90
exit $H
I
chmod 755 /tmp/ic.sh; su dene -c "bash /tmp/ic.sh" || H=1
/usr/lib/dagitim/guncelle-yardimci gelistirici microsoft >/tmp/m.log 2>&1 || tail -20 /tmp/m.log
k ".NET kuruldu" 'dotnet --version'; k "VS Code kuruldu" 'dpkg -s code | grep ^Version'
ls /etc/apt/sources.list.d; apt-cache policy code | head -4
/usr/lib/dagitim/guncelle-yardimci gelistirici sql >/tmp/q.log 2>&1 || tail -20 /tmp/q.log
cat > /tmp/s.py <<'P'
import sys, time
sys.path.insert(0, "/usr/share/dagitim")
import gelistirici as g
print(g.sql_durum()); b = time.time()
g.sql_kur(lambda s: None); print("kuruldu", int(time.time() - b)); print("@@TAMAM SQL Server" if g.sql_bekle() else "@@KALDI SQL Server", g.sql_durum(), int(time.time() - b))
print(g.podman("logs", "--tail", "5", "yalin-sql").stdout[-600:])
P
mkdir -p /etc/containers; printf '[containers]\ncgroups="disabled"\n[engine]\ncgroup_manager="cgroupfs"\n' > /etc/containers/containers.conf
mount -t tmpfs tmpfs /var/lib/containers 2>/dev/null; python3 /tmp/s.py || H=1; podman stats --no-stream 2>/dev/null; podman images
exit $H
