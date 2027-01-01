# Debian 13'ten Ubuntu 26.04 LTS'e geçiş

Yalın 3.x (`ubuntu-26.04` dalı) Ubuntu 26.04 LTS üzerine kuruludur. Debian tabanlı 2.x `main` dalında durur, bu geçiş ona dokunmaz.

## İlke

Alt katman Ubuntu'nun kendi ayarlarıyla çalışır, üst katman Yalın'dır. Çekirdeğe, ağa ve güç yönetimine Yalın'ın 2.x'te eklediği ayarlar (`preempt=full`, `loglevel`, NetworkManager ayarları) kaldırıldı.

| Katman | 2.x | 3.x |
|---|---|---|
| Taban | Debian 13 `important` | Ubuntu 26.04 LTS, `ubuntu-minimal` |
| Çekirdek | Debian backports | `linux-image-generic` |
| Donanım yazılımı | seçilmiş `firmware-*` | `linux-firmware` tamamı, `firmware-sof-signed`, `ath9k-htc`, `carl9170`, `bluez-firmware` |
| Ağ | NetworkManager | NetworkManager, netplan (`renderer: NetworkManager`), systemd-resolved |
| USB oturumu | live-boot, live-config | casper (Ubuntu'nun canlı sistemi) |
| Kurulum | Calamares + `calamares-settings-debian` | Calamares + kendi ayarlarımız (`sistem/iso-dosyalari/etc/calamares`) |
| Secure Boot | Debian imzalı shim ve GRUB | Canonical imzalı shim, GRUB ve çekirdek |
| NVIDIA | Debian `non-free`, Secure Boot kapalıyken | `ubuntu-drivers` seçer, Canonical imzalı hazır modül |
| Tarayıcı motoru | Debian `firefox-esr` | Mozilla'nın APT deposundan `firefox-esr` (Ubuntu paketi Snap kurar) |
| .NET | Microsoft deposu | Ubuntu deposu |
| Snap | yok | yok, `snapd` ayrıca engelli (`/etc/apt/preferences.d/yalin-snapsiz`). 3.1.1'den beri kullanıcı Yazılım Merkezi'nden açabilir |
| Güncelleme deposu | `/yalin/depo` | `/yalin/ubuntu` |

Debian ve Ubuntu depoları hiçbir yerde birlikte kullanılmaz. `yalin-temel` 3.x paketi Ubuntu 26.04 dışında kurulmayı reddeder.

## Özellik karşılaştırması

2.2 ile 3.0 arasında dosya karşılaştırması: 17 komut ve uygulama, 16 arka plan aracı, 15 menü kaydı, kullanıcı masaüstü ayarları, temalar, simgeler, duvar kağıtları ve yetkili işlemlerin tamamı duruyor. Kaldırılanlar yalnızca Debian'a özgü altyapı dosyalarıdır:

| Kaldırılan | Yerine gelen |
|---|---|
| `kancalar/5015-cekirdek` (backports çekirdeği) | Ubuntu'nun çekirdeği |
| `calamares/sources-final`, `sources.list` | `yalin-kurulum/son`, `ubuntu.sources` |
| `NetworkManager/conf.d/zz-dagitim.conf` | Ubuntu varsayılanı |

## Intel Raptor Lake CNVi Wi-Fi (8086:51f1, alt sistem 8086:0094)

AX211 (Wi-Fi 6E). Debian tabanlı 2.1'de `iwlwifi` kartı uyandıramadı (`CSR_RESET = 0x10`). Aynı bilgisayarda Linux Mint ve Ubuntu ile çalıştığı kullanıcı tarafından bildirildi.

Ubuntu 26.04 paketlerinde doğrulananlar:

- `linux-modules-7.0.0-56-generic` içindeki `iwlwifi`, `pci:v00008086d000051F1sv*sd*` ile bütün alt sistemleri üstlenir, `0094` dahil.
- `linux-firmware-intel-wireless` içinde bu kartın yazılımının 11 sürümü (`iwlwifi-so-a0-gf-a0-72` … `-89`) ve `.pnvm` dosyası vardır. ISO derlemesi bunlar yoksa durur.
- Çekirdeğe ya da sürücüye ek ayar verilmez.

**Gerçek kartla (MSI, RTX 4050, 1 Ocak 2027):** Yalın 3.0 USB'den açıldığında kart yine gelmedi, yani sorun tabanda değildi. Donanım Kontrolü'ndeki "Wi-Fi'yi düzelt" düğmesinden sonra iki dakika içinde açıldı ve çevredeki ağı gördü (fotoğrafla doğrulandı). Hangi yöntemin (PCI sıfırlaması, güç döngüsü, yönetim motoru sürücüsünü bırakma, kartı yeniden tanıtma) işe yaradığı henüz kaydedilmedi. Bu yüzden `wifi-uyandir.service` aynı yöntemleri her açılışta, yalnızca kart 15 saniyede gelmediyse sırayla dener. Açılıştaki bu kendiliğinden deneme gerçek kartta henüz doğrulanmadı.

## Sınamalar

Hepsi GitHub Actions'ta, sanal makinede çalışır (`ISO üret`).

| Sınama | Neyi doğrular |
|---|---|
| `sina (bos)` | UEFI + Secure Boot, ağ kartı olmadan kurulum, ilk giriş, Wine, geri dönüş noktası |
| `sina (cift)` | Windows'a benzeyen diskin yanına kurulum, dosyalar bozulmadı mı |
| `sina (bios)` | Eski BIOS, ağ kartı olmadan kurulum |
| `temel` | Ubuntu Minimal, genel çekirdek, Snap yok, depolar, 16 donanım ailesinin sürücüsü, ağ, ses, sanal Bluetooth, 3B, bütün Yalın uygulamaları |
| `wifi` | Sanal telsizle yayınlanan parolalı ağ: menüde görünme, bağlanma; Wi-Fi'yi düzelt, Broadcom sürücüsü |
| `windows` | Wine, 64 ve 32 bit Windows programı |
| `nvidia` | RTX 4050 kimliğine uyan sürücü, imzalı modül, Secure Boot |
| `olc`, `guncelle`, `merkez`, `ai`, `hiz`, `onarim`, `gelistir` | Bellek, güncelleme ve geri dönüş, Yazılım Merkezi, Yalın AI, masaüstü, kendini onarma, Geliştirici |

Sanal makinede **doğrulanamayanlar**: gerçek Wi-Fi ve Bluetooth kartları, gerçek ekran kartları (Intel, AMD, NVIDIA), gerçek ses kartları, uyku ve uyanma, pil, yazıcı, kablosuz yansıtma, gerçek bir Windows diski.
