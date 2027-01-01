"""Yalın Geliştirici'nin işleri: Apache, PHP, MariaDB, phpMyAdmin ve SQL Server.
Her şey kullanıcının kendi hesabında, sadece bu bilgisayardan erişilir biçimde çalışır. Ağa kapı açılmaz, sistem servisi kurulmaz."""
import glob
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request

EV = os.path.expanduser("~")
AYAR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or EV + "/.config", "yalin-gelistirici")
VERI = os.path.join(os.environ.get("XDG_DATA_HOME") or EV + "/.local/share", "yalin-gelistirici")
KOS = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/tmp", "yalin-gelistirici")
PROJE = os.path.join(EV, "Projeler")
WEB, SQL = 8080, 1433
PMA = "/usr/share/phpmyadmin"
IMAJ = "mcr.microsoft.com/mssql/server:2022-latest"
MODUL = "/usr/lib/apache2/modules"
KULLANICI = "yalin"


def yaz(yol, metin):
    os.makedirs(os.path.dirname(yol), mode=0o700, exist_ok=True)
    f = os.open(yol + ".yeni", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(f, "w", encoding="utf-8") as d:
        d.write(metin)
    os.replace(yol + ".yeni", yol)


def parola(ne="mariadb"):
    """İlk istekte üretilir. SQL Server büyük, küçük harf ve rakam ister."""
    y = os.path.join(AYAR, ne + ".parola")
    try:
        with open(y, encoding="ascii") as f:
            return f.read().strip()
    except OSError:
        p = "Y" + secrets.token_hex(6) + "z7"
        yaz(y, p + "\n")
        return p


def web_kurulu():
    return all(map(os.path.exists, ("/usr/sbin/apache2", "/usr/sbin/mariadbd", PMA, "/etc/phpmyadmin/conf.d/yalin.php"))) and bool(glob.glob(MODUL + "/libphp*.so"))


def php_surum():
    y = sorted(glob.glob(MODUL + "/libphp*.so"))
    return re.sub(r".*libphp|\.so$", "", y[-1]) if y else ""


def acik(kapi):
    s = socket.socket()
    s.settimeout(.5)
    try:
        return s.connect_ex(("127.0.0.1", kapi)) == 0
    finally:
        s.close()


# --- Projeler
def uygun(ad):
    return bool(re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,40}[a-z0-9])?", ad))


def ad_yap(metin):
    """"Benim Sitem" → benim-sitem"""
    return re.sub(r"[^a-z0-9]+", "-", metin.translate(str.maketrans("İIıŞşĞğÜüÖöÇç", "iiissgguuoocc")).lower()).strip("-")[:40].strip("-")


def projeler():
    """[(ad, klasör, adres)]"""
    try:
        l = sorted(x.name for x in os.scandir(PROJE) if x.is_dir() and not x.name.startswith("."))
    except OSError:
        return []
    return [(a, os.path.join(PROJE, a), f"http://{a}.localhost:{WEB}" if uygun(a) else f"http://localhost:{WEB}/{urllib.request.quote(a)}/") for a in l]


def apache_ayari():
    def t(y):  # Yolda tırnak ya da satır sonu olursa ayar dosyasına komut sızmasın
        if re.search(r'["\\\n$%]', y):
            raise ValueError("Ev klasörünün adında desteklenmeyen işaret var")
        return f'"{y}"'
    os.makedirs(KOS, mode=0o700, exist_ok=True)
    os.makedirs(VERI + "/gecici", mode=0o700, exist_ok=True)
    s = ["ServerRoot /etc", f"Listen 127.0.0.1:{WEB}", f"PidFile {t(KOS + '/apache.pid')}", f"DefaultRuntimeDir {t(KOS)}", "Mutex sem", "ServerName localhost", "ServerTokens Prod", "Timeout 300",
         f"ErrorLog {t(VERI + '/apache-hata.log')}", "LogLevel warn", "StartServers 2", "MinSpareServers 1", "MaxSpareServers 4", "MaxRequestWorkers 40", "TypesConfig /etc/mime.types"]
    mod = "mpm_prefork authz_core authz_host dir mime rewrite alias vhost_alias autoindex headers expires deflate filter env setenvif negotiation".split()
    s[1:1] = [f"LoadModule {m}_module {MODUL}/mod_{m}.so" for m in mod] + [f"LoadModule php_module {MODUL}/libphp{php_surum()}.so"]
    s += ["<Directory />", "Require all denied", "AllowOverride None", "</Directory>",
          f"<Directory {t(PROJE)}>", "Options Indexes FollowSymLinks", "AllowOverride All", "Require local", "</Directory>",
          '<FilesMatch "\\.ph(ar|p|tml)$">', "SetHandler application/x-httpd-php", "</FilesMatch>",
          '<FilesMatch "^\\.(ht|env|git)">', "Require all denied", "</FilesMatch>",
          "DirectoryIndex index.php index.html", "IndexOptions FancyIndexing HTMLTable Charset=UTF-8 FoldersFirst SuppressDescription", "AddDefaultCharset UTF-8",
          f"php_admin_value mysqli.default_socket {t(KOS + '/mysql.sock')}", f"php_admin_value pdo_mysql.default_socket {t(KOS + '/mysql.sock')}",
          f"php_admin_value session.save_path {t(VERI + '/gecici')}", f"php_admin_value upload_tmp_dir {t(VERI + '/gecici')}", f"php_admin_value sys_temp_dir {t(VERI + '/gecici')}",
          "php_value display_errors 1", "php_value error_reporting 32767", "php_value upload_max_filesize 256M", "php_value post_max_size 256M", "php_value memory_limit 512M", "php_value max_execution_time 300"]

    def sunucu(ad, *ic):
        return [f"<VirtualHost 127.0.0.1:{WEB}>", *ad, *ic, "</VirtualHost>"]
    # Tanınmayan adla gelen istek reddedilir: internetteki bir site buraya ulaşamasın
    s += sunucu(["ServerName kapali.invalid"], "<Location />", "Require all denied", "</Location>")
    s += sunucu(["ServerName localhost", "ServerAlias 127.0.0.1"], f"DocumentRoot {t(PROJE)}", f"Alias /phpmyadmin {PMA}",
                f"<Directory {PMA}>", "Options SymLinksIfOwnerMatch", "Require local", f"SetEnv YALIN_PMA {t(AYAR + '/phpmyadmin.php')}", "php_value error_reporting 0", "</Directory>",
                f"<DirectoryMatch \"^{PMA}/(templates|libraries)\">", "Require all denied", "</DirectoryMatch>")
    for a, y, _u in projeler():
        if uygun(a) and os.path.isdir(y + "/public") and not os.path.exists(y + "/index.php"):  # Laravel, Symfony gibi
            s += sunucu([f"ServerName {a}.localhost"], f"DocumentRoot {t(y + '/public')}")
    s += sunucu(["ServerName proje.localhost", "ServerAlias *.localhost"], "UseCanonicalName Off", f"VirtualDocumentRoot \"{PROJE}/%1\"")
    return "\n".join(s) + "\n"


def web_hazirla():
    os.makedirs(PROJE, exist_ok=True)
    k = PROJE + "/ornek"
    if not os.listdir(PROJE):
        proje_bos("ornek")
        assert os.path.isdir(k)
    yaz(AYAR + "/apache.conf", apache_ayari())
    p = parola()
    yaz(AYAR + "/phpmyadmin.php", "<?php\n" + "".join(f"$cfg['Servers'][1]['{a}'] = {json.dumps(d)};\n" for a, d in
                                                       {"auth_type": "config", "host": "127.0.0.1", "connect_type": "tcp", "port": "3306", "user": KULLANICI, "password": p, "AllowNoPassword": False}.items())
        + f"$cfg['blowfish_secret'] = '{parola('phpmyadmin').ljust(32, 'x')}';\n$cfg['TempDir'] = {json.dumps(VERI + '/gecici')};\n$cfg['PmaNoRelation_DisableWarning'] = true;\n")
    return ["/usr/sbin/apache2", "-f", AYAR + "/apache.conf", "-D", "FOREGROUND"]


def vt_hazirla():
    os.makedirs(KOS, mode=0o700, exist_ok=True)
    d = VERI + "/mariadb"
    if not os.path.isdir(d + "/mysql"):
        os.makedirs(d, mode=0o700, exist_ok=True)
        subprocess.run(["/usr/bin/mariadb-install-db", "--no-defaults", "--datadir=" + d, "--auth-root-authentication-method=normal", "--skip-test-db", "--skip-name-resolve"], check=True, stdout=subprocess.DEVNULL)
    p = parola()
    yaz(AYAR + "/ilk.sql", f"CREATE USER IF NOT EXISTS '{KULLANICI}'@'localhost' IDENTIFIED BY '{p}';\nCREATE USER IF NOT EXISTS '{KULLANICI}'@'127.0.0.1' IDENTIFIED BY '{p}';\n"
        f"GRANT ALL ON *.* TO '{KULLANICI}'@'localhost' WITH GRANT OPTION;\nGRANT ALL ON *.* TO '{KULLANICI}'@'127.0.0.1' WITH GRANT OPTION;\n")
    return ["/usr/sbin/mariadbd", "--no-defaults", "--datadir=" + d, "--socket=" + KOS + "/mysql.sock", "--pid-file=" + KOS + "/mysql.pid", "--bind-address=127.0.0.1", "--port=3306", "--skip-name-resolve",
            "--character-set-server=utf8mb4", "--collation-server=utf8mb4_unicode_ci", "--innodb-buffer-pool-size=64M", "--init-file=" + AYAR + "/ilk.sql", "--local-infile=0"]


SERVIS = ("yalin-veritabani.service", "yalin-web.service")


def servis(*k, sure=60):
    return subprocess.run(["systemctl", "--user", *k], capture_output=True, text=True, timeout=sure)


def web_calisiyor():
    return servis("is-active", *SERVIS).stdout.split() == ["active", "active"]


def web_ac():
    """"" ya da hata."""
    for k, ad in ((WEB, "8080"), (3306, "3306")):
        if acik(k) and not web_calisiyor():
            return f"{ad} kapısını başka bir program kullanıyor (XAMPP ya da Docker olabilir). Önce onu kapat."
    r = servis("start", *SERVIS, sure=120)
    for _i in range(60):
        if acik(WEB) and acik(3306):
            return ""
        time.sleep(.5)
    return (r.stderr.strip() or gunluk())[-400:]


def web_kapat():
    servis("stop", *reversed(SERVIS))


def web_yenile():
    if web_calisiyor():
        servis("reload", SERVIS[1])


def gunluk():
    try:
        with open(VERI + "/apache-hata.log", encoding="utf-8", errors="replace") as f:
            return "".join(f.readlines()[-15:])
    except OSError:
        return ""


def sorgu(sql):
    r = subprocess.run(["mariadb", "--no-defaults", "-h127.0.0.1", "-P3306", "-u" + KULLANICI, "-N", "-e", sql], capture_output=True, text=True, env={**os.environ, "MYSQL_PWD": parola()}, timeout=60)
    if r.returncode:
        raise OSError(r.stderr.strip()[-300:])
    return r.stdout


def vt_yap(ad):
    v = ad.replace("-", "_")
    sorgu(f"CREATE DATABASE IF NOT EXISTS `{v}`")
    return v


# --- Yeni proje. Hepsi (klasör) döndürür, hata: OSError
def yer(ad):
    y = os.path.join(PROJE, ad)
    if not uygun(ad):
        raise OSError("Ad sadece küçük harf, rakam ve tireden oluşmalı")
    if os.path.exists(y):
        raise OSError("Bu adda bir proje var")
    os.makedirs(PROJE, exist_ok=True)
    return y


def proje_bos(ad):
    y = yer(ad)
    os.mkdir(y)
    with open(y + "/index.php", "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html>
<html lang="tr">
<meta charset="utf-8">
<title>{ad}</title>
<style>body {{ font: 18px/1.6 Inter, sans-serif; max-width: 640px; margin: 15vh auto; padding: 0 20px }}</style>
<h1>Merhaba, burası {ad}</h1>
<p>Bu sayfa <code>Projeler/{ad}/index.php</code> dosyası. Değiştir, kaydet, sayfayı yenile.</p>
<p>PHP <?= PHP_VERSION ?>, saat <?= date('H:i:s') ?></p>
</html>
""")
    return y


def proje_wordpress(ad):
    y = yer(ad)
    v = vt_yap(ad)
    with tempfile.TemporaryDirectory(dir=PROJE, prefix=".kuruluyor-") as g:
        with urllib.request.urlopen(urllib.request.Request("https://tr.wordpress.org/latest-tr_TR.tar.gz", headers={"User-Agent": "Yalin"}), timeout=60) as r, open(g + "/w.tgz", "wb") as f:
            shutil.copyfileobj(r, f)
        shutil.unpack_archive(g + "/w.tgz", g, "gztar", filter="data")
        with open(g + "/wordpress/wp-config-sample.php", encoding="utf-8") as f:
            a = f.read()
        for x, d in (("DB_NAME", v), ("DB_USER", KULLANICI), ("DB_PASSWORD", parola()), ("DB_HOST", "127.0.0.1"), ("DB_CHARSET", "utf8mb4")):
            a = re.sub(rf"(define\(\s*'{x}',\s*)'[^']*'", lambda e, d=d: e[1] + f"'{d}'", a)
        a = re.sub(r"(define\(\s*'[A-Z_]*(?:KEY|SALT)',\s*)'[^']*'", lambda e: e[1] + f"'{secrets.token_hex(32)}'", a)
        a = a.replace("<?php", "<?php\ndefine( 'FS_METHOD', 'direct' );", 1)
        with open(g + "/wordpress/wp-config.php", "w", encoding="utf-8") as f:
            f.write(a)
        os.replace(g + "/wordpress", y)
    return y


def proje_laravel(ad):
    y = yer(ad)
    v = vt_yap(ad)
    r = subprocess.run(["composer", "create-project", "--no-interaction", "--prefer-dist", "--no-progress", "laravel/laravel", y], capture_output=True, text=True, timeout=1200)
    if r.returncode:
        shutil.rmtree(y, ignore_errors=True)
        raise OSError(r.stderr.strip()[-300:])
    with open(y + "/.env", encoding="utf-8") as f:
        a = f.read()
    for x, d in (("DB_CONNECTION", "mysql"), ("DB_HOST", "127.0.0.1"), ("DB_PORT", "3306"), ("DB_DATABASE", v), ("DB_USERNAME", KULLANICI), ("DB_PASSWORD", parola()), ("APP_URL", f"http://{ad}.localhost:{WEB}")):
        a = re.sub(rf"(?m)^#?\s*{x}=.*$", f"{x}={d}", a)
    yaz(y + "/.env", a)
    r = subprocess.run(["php", "artisan", "migrate", "--force"], cwd=y, capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise OSError((r.stdout + r.stderr).strip()[-300:])
    return y


# --- SQL Server (Microsoft'un Linux sürümü, podman içinde, yetkisiz)
def podman(*k, sure=60, **a):
    return subprocess.run(["podman", *k], capture_output=True, text=True, timeout=sure, **a)


def sql_durum():
    """"yok" (podman ya da kap yok), "kapali", "acik" """
    if not shutil.which("podman"):
        return "yok"
    s = podman("inspect", "-f", "{{.State.Running}}", "yalin-sql").stdout.strip()
    return {"true": "acik", "false": "kapali"}.get(s, "yok")


def sql_kur(satir):
    """İndirir ve çalıştırır. Lisans pencerede kabul edildikten sonra çağrılır."""
    s = subprocess.Popen(["podman", "pull", IMAJ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    son = ""
    for x in s.stderr:
        if x.strip():
            son = x.strip()
            satir(son[:90])
    if s.wait():
        raise OSError(son)
    r = podman("run", "-d", "--name", "yalin-sql", "-e", "MSSQL_MEMORY_LIMIT_MB=2048", "-e", "ACCEPT_EULA=Y", "-e", "MSSQL_PID=Developer", "-e", "MSSQL_SA_PASSWORD", "-p", f"127.0.0.1:{SQL}:1433", "-v", "yalin-sql:/var/opt/mssql", IMAJ,
               sure=180, env={**os.environ, "MSSQL_SA_PASSWORD": parola("sqlserver")})
    if r.returncode:
        podman("rm", "-f", "yalin-sql")
        raise OSError(r.stderr.strip()[-300:])


def sql_bekle(sure=120):
    """Parolayla gerçekten bağlanılabiliyor mu?"""
    b = time.time()
    while time.time() - b < sure:
        r = podman("exec", "-e", "SQLCMDPASSWORD", "yalin-sql", "/opt/mssql-tools18/bin/sqlcmd", "-C", "-S", "localhost", "-U", "sa", "-l", "5", "-h", "-1", "-Q", "SET NOCOUNT ON; SELECT 'hazir'",
                   env={**os.environ, "SQLCMDPASSWORD": parola("sqlserver")})
        if "hazir" in r.stdout:
            return True
        if sql_durum() != "acik":
            return False
        time.sleep(3)
    return False


# --- Docker. SQL Server'ın podman'ından ayrıdır, ikisi birlikte durur
DOCKER_SOKET = "/run/docker.sock"


def docker_durum():
    """(durum, çalışan kap sayısı). durum: "yok", "kapali", "hazir" (ilk kullanımda başlar), "acik" """
    if not os.path.exists("/usr/bin/dockerd"):
        return "yok", 0
    s = subprocess.run(["systemctl", "is-active", "docker.service", "docker.socket"], capture_output=True, text=True).stdout.split()
    if s[:1] != ["active"]:  # Kapalıyken soket sorulmaz, sormak servisi başlatır
        return ("hazir" if s[1:2] == ["active"] else "kapali"), 0
    r = subprocess.run(["docker", "ps", "-q"], capture_output=True, text=True, timeout=20)
    return "acik", len(r.stdout.split())


def docker_izni():
    return os.access(DOCKER_SOKET, os.R_OK | os.W_OK)


# --- Başka yerden proje ve veritabanı al (XAMPP'ın htdocs'u, Laragon'un www'si)
def proje_al(kaynak):
    """Klasörü Projeler'e kopyalar. htdocs ya da www seçildiyse içindeki her klasör ayrı proje olur. Alınanların adları döner."""
    os.makedirs(PROJE, exist_ok=True)
    kaynak = os.path.realpath(kaynak)
    if os.path.commonpath([kaynak, os.path.realpath(PROJE)]) in (kaynak, os.path.realpath(PROJE)):
        raise OSError("Bu klasör zaten Projeler'in içinde")
    hepsi = [kaynak]
    if os.path.basename(kaynak).lower() in ("htdocs", "www"):
        hepsi = [x.path for x in os.scandir(kaynak) if x.is_dir(follow_symlinks=False) and x.name.lower() not in ("dashboard", "webalizer", "xampp", "img", "forbidden") and not x.name.startswith(".")]
    alinan = []
    for k in sorted(hepsi):
        ad = ad_yap(os.path.basename(k)) or "proje"
        y, i = os.path.join(PROJE, ad), 2
        while os.path.exists(y):
            y, i = os.path.join(PROJE, f"{ad}-{i}"), i + 1
        gecici = tempfile.mkdtemp(dir=PROJE, prefix=".aliniyor-")
        try:
            shutil.copytree(k, gecici + "/p", symlinks=True, ignore_dangling_symlinks=True)
            os.replace(gecici + "/p", y)
        finally:
            shutil.rmtree(gecici, ignore_errors=True)
        alinan.append(os.path.basename(y))
    if not alinan:
        raise OSError("Bu klasörde proje bulunamadı")
    return alinan


def vt_al(dosya):
    """phpMyAdmin ya da mysqldump yedeğini dosyanın adıyla yeni bir veritabanına yükler."""
    ad = ad_yap(os.path.splitext(os.path.basename(dosya))[0]) or "yedek"
    v = ad.replace("-", "_")
    if sorgu(f"SHOW DATABASES LIKE '{v}'").strip():
        raise OSError(f"{v} adında bir veritabanı zaten var")
    vt_yap(ad)
    with open(dosya, "rb") as f:
        r = subprocess.run(["mariadb", "--no-defaults", "-h127.0.0.1", "-P3306", "-u" + KULLANICI, "--default-character-set=utf8mb4", v], stdin=f, capture_output=True, text=True, errors="replace",
                           env={**os.environ, "MYSQL_PWD": parola()}, timeout=1800)
    if r.returncode:
        sorgu(f"DROP DATABASE `{v}`")
        raise OSError(r.stderr.strip()[-300:])
    return v


# --- Geliştirme uygulamaları
def dotnet_surum():
    y = sorted(glob.glob("/usr/lib/dotnet/sdk/*"), key=lambda y: [int(x) if x.isdigit() else 0 for x in re.split(r"[.-]", os.path.basename(y))])
    return os.path.basename(y[-1]) if y else ""


def flat_var(ad):
    return os.path.exists(f"/var/lib/flatpak/app/{ad}/current")


def snap_var(ad):
    return os.path.exists(f"/snap/{ad}/current")


def flat_kur(ad, yaz):
    """Flathub'dan kurar. Hata metni ya da boş döner."""
    p = subprocess.Popen(["flatpak", "install", "--system", "-y", "--noninteractive", "flathub", ad], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    son = []
    for x in p.stdout:
        if x.strip():
            son = (son + [x.strip()])[-4:]
            yaz(x.strip()[:80])
    return "\n".join(son) if p.wait() else ""
