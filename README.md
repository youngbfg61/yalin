# Yalın

Ubuntu 26.04 LTS (Minimal) üzerine kurulu, sade masaüstü dağıtımı. Ubuntu'nun genel çekirdeği, tam `linux-firmware` ve ağ ayarları olduğu gibi kullanılır; masaüstü ve uygulamalar Yalın'ındır. Snap yoktur. JeOS mantığı: önerilen ek paketler kurulmaz, listede ne varsa o ve bağımlılıkları gelir.

> **Dal:** Bu, Ubuntu tabanlı 3.x dalıdır (`ubuntu-26.04`). Debian 13 tabanlı 2.x `main` dalında durur. Ayrıntı: [TABAN.md](TABAN.md)

## İndir

### [⬇️ Yalın'ı indir](https://youngbfg61.github.io/yalin)

64-bit Intel ve AMD bilgisayarlar için tek ISO. ISO ilk kurulum içindir, sonraki sürümler Güncelleme Yöneticisi'nden gelir. Bütün sürümler ve notlar: [sürümler sayfası](https://github.com/youngbfg61/yalin/releases)

ISO'yu [balenaEtcher](https://etcher.balena.io) ile USB belleğe yaz (içindekiler silinir), bilgisayarı USB'den aç ve önce **Dene** ile bak. **Kur** seçeneğinde "Diski sil" dersen o diskteki her şey silinir.

## İçindekiler

- **Masaüstü:** Xfce üzerinde Windows tarzı alt çubuk ve kendi Başlat menüsü (istersen rıhtım ya da klasik menü), kendi simge takımı, Yalın temaları (6 renk, açık ve koyu), Kapadokya dahil 22 özgün duvar kağıdı
- **Hızlı Ayarlar:** ağ, Bluetooth, ses, parlaklık, güç modu, koyu mod, gece ışığı, bildirimler ve takvim tek panelde (Win+A). Görünüm > İnce ayar'dan kapatılabilir, açılamazsa eski simgeler kendiliğinden döner
- **Uygulamalar:** Yalın Tarayıcı (Firefox motoru, dikey sekmeler, kendi yeni sekme sayfası), LibreOffice (Writer, Calc, Impress), kendi Yazılım Merkezi (Ubuntu ve Flathub), uçbirim
- **Windows uygulamaları:** `.exe` ve `.msi` dosyasına çift tıkla. Wine ilk seferde tek tıkla kurulur (yaklaşık 400 MB). Hepsi çalışmaz
- **Yalın AI:** Türkçe yaz ya da Win+Y'ye basıp söyle. Uygulama açar, ayar değiştirir, ses, internet ve yavaşlık sorununa bakar, hatırlatır, nasıl yapılacağını anlatır. Komutları kurallarla tanır. İstersen “sohbeti kur” dersin: 3 GB'lık Gemma 4 E2B modeli iner ve soru yanıtlar, metin yazar. Model bilgisayarın içinde llama.cpp ile çalışır, yazdıkların dışarı çıkmaz, 4-5 GB bellek kullanır, yanlış söyleyebilir. “Çalışma modu deyince Writer'ı aç” gibi yeni komutlar öğrenir, öğrendikleri `~/.local/share/yalin-ai/hafiza.json` dosyasında kalır. Yol tarifi ve web araması tarayıcıda açılır
- **Yalın Geliştirici:** Apache, PHP, MariaDB, phpMyAdmin ve SQL Server 2022 (Linux sürümü) tek pencerede; boş PHP, WordPress ve Laravel projesi açar. Sunucular senin hesabında ve sadece bu bilgisayara açık çalışır. .NET Ubuntu deposundan, VS Code Microsoft'un deposundan kurulur
- **Windows'tan Taşın:** aynı bilgisayardaki Windows'tan belge, fotoğraf ve yer imi alır, Windows'a yazmaz
- **Telefonunu Bağla:** karekodla dosya gönderip alma, telefonu fare ve sunum kumandası yapma (aynı Wi-Fi, Android ve iPhone)
- **Yalın araçları:** Görünüm (tema, duvar kağıdı, menü stili), Güncelleme Yöneticisi, Güç ve Ekran Kartı, Dil ve Saat, Yazılım Merkezi, Donanım Kontrolü, Yalın Hakkında, Paket Kurucu (`.deb`)
- **Ayarlar:** Xfce Ayarlar tek merkezdir. Ekran, ses, bağlantılar, Bluetooth, yazıcı, klavye, sahip bilgisi, donanım bilgisi, GParted, güvenlik duvarı ve gece ışığı oradan açılır
- **Dil:** kurulumda ve Ayarlar'da dil, konum ve klavye seçimi. Yalın'ın kendi araçları Türkçe ve İngilizcedir, diğer dillerde İngilizce görünür
- **Donanım:** kablolu ağ, Wi-Fi, Bluetooth, yazıcı ve tarayıcı, AMD/Intel/NVIDIA ekran kartı, Thunderbolt harici kart
- **Sağlamlık:** otomatik güvenlik güncellemesi, sıkıştırılmış bellek (zram), bellek dolunca donmayı önleme (earlyoom), güncellemeden önce geri dönüş noktası (Timeshift), güncellemeden sonra üç açılışta giriş ekranı gelmezse kendiliğinden o noktaya dönme
- **Açılış:** Yalın temalı açılış menüsü, yükleme ekranı, giriş ekranı

## ISO üretmek

### GitHub ile
1. GitHub'da boş bir depo aç. Herkese açık olsun: ücretsiz hesapta özel depoların dosya saklama kotası ISO'ya yetmeyebilir.
2. Bu klasörü gönder (gizli `.github` klasörü dahil):

       git init -b main && git add -A && git commit -m "İlk sürüm"
       git remote add origin https://github.com/KULLANICI/yalin.git
       git push -u origin main

3. Depoda Actions > ISO üret > Run workflow. Bitince sayfanın altındaki `iso` dosyasını indir.

### Ubuntu 26.04 makinede
    sudo ./derle.sh

20 GB boş alan gerekir. Sonuç `cikti/` klasörüne yazılır.

### Docker olan herhangi bir Linux'ta
    docker run --rm --privileged -v "$PWD:/is" -w /is ubuntu:26.04 bash ./derle.sh

## Yeni sürüm yayınlamak

Kullanıcılar ISO'yu yeniden indirmez. Sana ait her şey `KOD-temel` adlı tek pakettedir, kurulu sistemler onu senin depondan alır.

### Bir kez yapılacak hazırlık
İmza anahtarı ve depo adresi hazır (`sistem/anahtar/depo.gpg`, `ayarlar.conf`). GitHub'da iki ayar kalır:

1. Settings > Secrets and variables > Actions > **New repository secret**. Ad: `DEPO_ANAHTARI`, değer: gizli imza anahtarının tamamı.
2. Settings > Pages > Source: **GitHub Actions**.

Gizli anahtarı yedekle, kimseyle paylaşma, bu depoya koyma. Kaybolursa kurulu sistemlere yeni sürüm gönderilemez. Projeyi kendi adına çoğaltıyorsan `sistem/anahtar/depo.gpg` dosyasını sil, `./anahtar-yap.sh` ile kendi anahtarını üret ve `ayarlar.conf` içindeki adresleri değiştir.

### Web sitesi ve güncelleme deposu
Actions > **Yayınla** > Run workflow. Site https://youngbfg61.github.io/yalin adresinde, 3.x deposu altındaki `/ubuntu`, Debian tabanlı 2.x deposu `/depo` klasöründe açılır. İkisi hiç karışmaz. İndirme düğmesi son sürüme, asıl sürüm yoksa deneme sürümüne gider.

### Her sürümde
Yeni ISO gerekmez.

1. `ayarlar.conf` içinde `SURUM` değerini artır, `SURUM_ADI` için bir ağaç adı seç, `sistem/dosyalar/usr/share/dagitim/yenilikler.txt` dosyasına neler değiştiğini yaz ve `main` dalına gönder.
2. Sınamalar kendiliğinden başlar: yayındaki ISO sanal makineye kurulur, yeni sürüme güncellenir, önceki haline döndürülür, 4 GB bellekle denenir. Actions sayfasında hepsi yeşil olsun.
3. Actions > **Yayınla** > Run workflow.

Sonuç: kurulu sistemlerde "yeni sürüm çıktı" bildirimi görünür, Releases sayfasında notlar yayınlanır, sitedeki indirme düğmesi ISO'su olan en yeni sürümde kalır.

Yeni ISO sadece ilk kurulum değişecekse gerekir (yeni Ubuntu ara sürümü, sihirbaz, yeni donanım). O zaman Actions > ISO üret, bitince Yayınla'da ISO kutusunu işaretle.

Kurulu sistemde kullanıcının kendi seçtiği ayarlar değiştirilmez. Yeni bir varsayılan (yazı tipi, duvar kağıdı) `gorunum` içindeki `yeni_gorunum` ile bir kez ve sadece eski varsayılan duruyorsa uygulanır.

`sistem/paketler/` listesine eklenen bir uygulama sadece yeni ISO'ya girer. Güncellemeyle gitsin istiyorsan `sistem/paket-yap.sh` içindeki `Depends` satırına ekle.

## Güncelleme ve destek süresi

- Güvenlik güncellemeleri (Ubuntu güvenlik deposu ve tarayıcı motoru için Mozilla deposu) her gün kendiliğinden kurulur. Yeni çekirdek yeniden başlatınca devreye girer.
- Diğerleri Güncelleme Yöneticisi'nden ya da `sudo apt update && sudo apt full-upgrade` ile kurulur.
- Ubuntu 26.04 LTS'in standart desteği 5 yıldır (2031 baharına kadar). Bu süre `main` ve `restricted` depolarını kapsar: çekirdek, donanım yazılımları, ağ, LibreOffice. Xfce gibi `universe` paketlerine güvenlik düzeltmesini topluluk yapar, Canonical'ın garantili desteği için Ubuntu Pro gerekir.
- 2.x'ten 3.x'e güncellemeyle geçilmez, yeni kurulum gerekir.

## USB'ye yazmak

ISO tek dosyadır, hem denemek hem kurmak için kullanılır. En az 4 GB'lık bir USB belleğe [balenaEtcher](https://etcher.balena.io) ya da Rufus ile yaz (Rufus sorarsa **DD modu**nu seç). USB'deki her şey silinir.

Bilgisayarı USB'den başlat (çoğunda F12, F9 ya da Esc). UEFI, Secure Boot ve eski BIOS desteklenir. Menüde:

| Seçenek | Ne yapar |
|---|---|
| dene veya kur | Canlı sistem açılır, "Dene" ve "Kur" sorulur |
| doğrudan kur | Kurulum sihirbazı kendiliğinden açılır |
| Other languages | Canlı sistemi başka dilde açar |
| güvenli görüntü | Ekran siyah kalırsa bunu dene |
| USB belleği denetle | Yazma hatası var mı bakar |

**"Diski sil" seçeneği o diskteki her şeyi siler. Önce yedek al.** Canlı oturumda parola yoktur, sorulursa boş bırak.

## Önce sanal makinede denemek

VirtualBox'ta yeni makine: Ubuntu 64-bit, 4 GB RAM, 25 GB disk. Ayarlar > Sistem bölümünde **EFI'yi etkinleştir**. ISO'yu tak ve başlat.

## Değiştirmek

| Ne | Nerede |
|---|---|
| Ad, sürüm, yapan, site | `ayarlar.conf` |
| Kurulu paketler | `sistem/paketler/*.list` |
| Logo | `gorsel/logo.svg` |
| USB açılış menüsü | `sistem/acilis-menusu.cfg` |
| Tema renkleri | `sistem/tema/renkler.py` |
| Duvar kağıtları | `sistem/tema/duvar.py`, 3D göl manzarası `gorsel/duvar/gol.py` (Blender) |
| Kurulum sihirbazı | `sistem/iso-dosyalari/etc/calamares/`, `sistem/iso-dosyalari/usr/lib/yalin-kurulum/` |
| Pil tasarrufu ve asistan | `sistem/dosyalar/usr/share/dagitim/pil.py`, `sistem/dosyalar/usr/lib/dagitim/guc-sistem` |
| Panel ve tema | `sistem/dosyalar/etc/skel/.config/` |
| Güncelleme yöneticisi | `sistem/dosyalar/usr/bin/guncelleme-yoneticisi` |
| ISO üretimi | `derle.sh`, `sistem/acilis-yap.sh` |
| Derleme sırasında çalışan adımlar | `sistem/kancalar/` |

## Kısayollar

| Tuş | Ne yapar |
|---|---|
| Win | Başlat menüsü |
| Win+I | Ayarlar |
| Win+Z | Pencere yerleşimleri |
| Win + Y | Yalın AI'yı aç ve konuş |
| Win + K | Ekranı kablosuz televizyona yansıt (Miracast) |
| Win + P | HDMI ile bağlı ekran: aynısını göster ya da genişlet |
| Win + I | Ayarlar |
| Win + L | Ekranı kilitle |
| Ctrl + Alt + T | Uçbirim |

## Bilinmesi gerekenler

- Akıcı pencereler (picom) sadece uygun Intel, AMD ve NVIDIA ekran kartlarında açılır, iki kez çökerse kendiliğinden kapanır. Görünüm > İnce ayar'dan kapatılabilir. Şimdiye kadar sanal makinede denendi.

- Kablosuz yansıtma için televizyonun Miracast, Wi-Fi kartının Wi-Fi Direct desteklemesi gerekir. Program hâlâ deneme aşamasındadır, her televizyonla çalışmayabilir. 0.96 sürümü açılışta bazen çöktüğü için `ekran-yansit` onu yeniden açar. Ses televizyona gitmezse Ayarlar > Ses'ten "Network-Displays" çıkışını seç.
- Yalın AI'nın kulağı ayrı pakettir (`yalin-ses`, yaklaşık 45 MB), mikrofona ilk basışta kurulur. Vosk'un küçük Türkçe modelini kullanır, gürültülü yerde yanlış duyabilir. Kapatma ve yeniden başlatmayı her zaman sorar.
- Telefonunu Bağla sadece pencere açıkken çalışır ve her telefon için onay ister. Aktarım şifreli değildir, ortak Wi-Fi'da kullanma.
- Güvenlik duvarı açık gelir: dışarıdan gelen bağlantılar kapalıdır (yazıcı bulma ve ekran yansıtma hariç).
- "Konumdan bul" ve "Her girişte konumuma göre ayarla" geoip.kde.org hizmetine bağlanır. İkincisi kapalı gelir.

- Bilgisayarın BIOS/UEFI listesinde sistem "ubuntu" adıyla görünür. Ubuntu'nun imzalı açılış yükleyicisi bu adı arar, değiştirmek açılışı bozar. Yalın'ın kendi menüsünde ad doğru görünür.
- NVIDIA'nın kapalı sürücüsü ISO'da yoktur, "Güç ve Ekran Kartı" uygulamasından kurulur. Ubuntu'nun imzalı hazır modülü kullanılır, bu yüzden Secure Boot'u kapatmak gerekmez.
- Yalın Tarayıcı'nın motoru (`firefox-esr`) Mozilla'nın resmi deposundan gelir, çünkü Ubuntu'nun `firefox` paketi Snap kurar.
- Kurulum sırasında konumu bulmak için KDE'nin geoip.kde.org hizmetine bir kez bağlanılır. İnternet yoksa İstanbul seçilir.
- Güncelleme Yöneticisi kurmadan önce geri dönüş noktası alır (kapatılabilir) ve son ikisini saklar. Kişisel dosyaları kapsamaz, yedek yerine geçmez. Kendiliğinden gelen güvenlik güncellemelerinde alınmaz.
- **Windows'un yanına kurmadan önce** önemli dosyalarını yedekle. Windows'ta Hızlı Başlatma'yı kapatıp bilgisayarı tamamen kapat. BitLocker açıksa kurtarma anahtarını sakla ve korumayı kapat, yoksa bölüm küçültülemez. Bu yol sanal makinede Windows'a benzeyen bir diskle denendi, gerçek Windows ile henüz denenmedi.
- Hile koruması olan oyunlar, yeni Microsoft Office ve Adobe sürümleri ile sürücü kuran Windows programları çoğunlukla çalışmaz.
- Sadece 64-bit Intel/AMD bilgisayarlar içindir.
- Dağıtmadan önce Canonical'ın marka kurallarına ve paket lisanslarına bak. Yalın resmi bir Ubuntu ürünü değildir ve Canonical ile bağı yoktur.

## Lisans

Yalın'ın kendi kodu ve çizimleri [GPL-3.0](LICENSE) lisanslıdır. Sistemle gelen diğer yazılımlar kendi lisanslarını korur.
