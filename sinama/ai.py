#!/usr/bin/python3
"""Yalın AI cümleleri doğru anlıyor mu? Hiçbir şey çalıştırmaz. Kullanım: ai.py AI_KLASÖRÜ"""
import sys

sys.path.insert(0, sys.argv[1])
sys.dont_write_bytecode = True
import ai  # noqa: E402

SAHTE = {"firefox esr": ("Firefox ESR", "firefox-esr.desktop"), "firefox": ("Firefox ESR", "firefox-esr.desktop"), "galculator": ("Hesap Makinesi", "galculator.desktop"),
         "libreoffice writer": ("LibreOffice Writer", "libreoffice-writer.desktop"), "libreoffice calc": ("LibreOffice Calc", "libreoffice-calc.desktop"),
         "thunar dosya yoneticisi": ("Dosyalar", "thunar.desktop"), "ayarlar": ("Ayarlar", "xfce-settings-manager.desktop"), "gimp": ("GIMP", "gimp.desktop"),
         "yazilim merkezi": ("Yazılım Merkezi", "org.gnome.Software.desktop"), "ucbirim": ("Uçbirim", "xfce4-terminal.desktop"), "gorunum": ("Görünüm", "gorunum.desktop"),
         "gorev yoneticisi": ("Görev Yöneticisi", "xfce4-taskmanager.desktop")}
ai.uygulamalar = lambda: SAHTE
BEKLE = """
tarayıcıyı aç|tarayici
interneti aç|tarayici
internete gir|tarayici
xampp kur|gelistirici
phpmyadmin'i aç|gelistirici
sql server kur|gelistirici
visual studio yükle|gelistirici
sohbeti kur|sohbet-kur
sesim çıkmıyor|ses-yok
Yalın, ses yok|ses-yok
hoparlörden ses gelmiyor|ses-yok
kulaklık çalışmıyor|ses-yok
sesim neden çıkmıyor|ses-yok
yılın sesim çıkmıyor|ses-yok
internet yok|internet-yok
internete bağlanamıyorum|internet-yok
wifi çalışmıyor|internet-yok
internetim gitti|internet-yok
bluetooth çalışmıyor|bluetooth-yok
kameram açılmıyor|kamera-yok
mikrofonum çalışmıyor|mikrofon-yok
bilgisayar çok yavaş|yavas
bilgisayar neden yavaş|yavas
bilgisayarım kasıyor|yavas
donanımı kontrol et|donanim
sesi kıs|ses-kis
yılın sesi kıs|ses-kis
sesi biraz azalt|ses-kis
sesi aç|ses-ac
yılın sesi aç|ses-ac
sesi yükselt|ses-ac
sesi kapat|ses-sus
sus|ses-sus
sesi yüzde elli yap|ses-yuzde
sesi 30 yap|ses-yuzde
ekranı kilitle|kilitle
yalın ekranı kitle|kilitle
bilgisayarı kilitle|kilitle
ekran görüntüsü al|ekran-goruntusu
yılın ekran görüntüsü al|ekran-goruntusu
bilgisayarı kapat|kapat
yalın bilgisayarı kapat|kapat
yeniden başlat|yeniden
bilgisayarı yeniden başlat|yeniden
uyku moduna al|uyku
bilgisayar uykudan uyanmıyor|uyku-yok
oturumu kapat|oturum
karanlık moda geç|koyu
yılın karanlık moda geç|koyu
karanlık modu kapat|acik
aydınlık moda geç|acik
wifi'yi kapat|wifi-kapat
wifi aç|wifi-ac
bluetooth'u aç|bluetooth-ac
müziği durdur|muzik-dur
sonraki şarkı|muzik-sonraki
saat kaç|saat
yılın saat kaç|saat
bugün günlerden ne|tarih
bugün ayın kaçı|tarih
pil ne kadar|pil
şarjım ne kadar kaldı|pil
diskte ne kadar yer kaldı|disk
güncelleme var mı|guncelle
yılın güncelleme var mı|guncelle
sistemi güncelle|guncelle
hangi sürümü kullanıyorum|surum
firefox'u aç|ac-uygulama
yılın fire fox saç|ac-uygulama
yalın hesap makinesini ağaç|ac-uygulama
hesap makinesini aç|ac-uygulama
word aç|ac-uygulama
excel'i açar mısın|ac-uygulama
dosyalarımı aç|ac-uygulama
yalın dosyaları ağaç|ac-uygulama
yılın yazılım merkezine ağaç|ac-uygulama
ayarları aç|ac-uygulama
terminali aç|ac-uygulama
gimp'i başlat|ac-uygulama
görev yöneticisini aç|ac-uygulama
spotify kur|kur-uygulama
discord'u yükle|kur-uygulama
whatsapp indir|kur-uygulama
uygulama nasıl kurulur|nasil-kur
yazıcı nasıl kurulur|nasil-yazici
yazıcım çalışmıyor|nasil-yazici
yazıcı kurmak istiyorum|nasil-yazici
yazıcıları aç|ac-ayar
duvar kağıdını değiştirmek istiyorum|nasil-duvar
telefondan dosya almak istiyorum|nasil-telefon
telefonumu bağla|nasil-telefon
windows'tan dosyalarımı aktar|nasil-windowstan
windows programı çalışır mı|nasil-exe
exe nasıl açılır|nasil-exe
televizyona yansıt|nasil-yansit
sistemi eski haline döndür|nasil-geridon
parolamı değiştirmek istiyorum|nasil-parola
klavyeyi değiştir|nasil-dil
kısayollar neler|nasil-kisayol
antivirüs lazım mı|nasil-virus
yazılar çok küçük|nasil-yazitipi
yazılar küçük|nasil-yazitipi
usb belleği biçimlendir|nasil-usb
10 dakika sonra çayı hatırlat|hatirlat
yarım saat sonra hatırlat|hatirlat
on dakika sonra çayı hatırlat|hatirlat
not al süt alınacak|not
not al: yarın toplantı var|not
fatura dosyasını bul|dosya
tatil fotoğraflarını bul|dosya
google'da hava durumu ara|web
internette pasta tarifi ara|web
25 çarpı 4|hesap
yirmi beş çarpı dört kaç eder|hesap
250'nin yüzde 18'i kaç|hesap
yüzde yirmisi beş yüzün|None
12+30/2|hesap
merhaba|selam
teşekkürler|tesekkur
sen kimsin|kimsin
neler yapabilirsin|yardim
yalın yardım et|yardim
bugün hava çok güzel dışarı çıkalım mı|None
akşama ne yemek yapsak acaba|None
yarın toplantı saat onda başlıyor|None
annem beni aradı|None
dün gece çok güzel bir film izledim|None
aşkım seni seviyorum|None
ses gelmiyo ya|ses-yok
sesi biraz açsana|ses-ac
sesi fulle|ses-tam
ses çok az|ses-ac
müziğin sesini kıs|ses-kis
kulaklığımı takınca ses gelmiyor|ses-yok
nete giremiyorum|internet-yok
internet çok yavaş|nasil-internetyavas
wifi şifresini nasıl öğrenirim|nasil-wifisifre
wi-fi görünmüyor|internet-yok
bilgisayar donuyor|yavas
pc'm çok ısınıyor|isinma
fan çok ses yapıyor|isinma
kapat bilgisayarı|kapat
pc yi kapat|kapat
bilgisayarı 10 dakika sonra kapat|kapat-sonra
bilgisayarı uyut|uyku
ekranı kapat|ekran-kapat
firefoxu açar mısın lütfen|ac-uygulama
bana spotify'ı kurar mısın|kur-uygulama
spotify'ı aç|ac-uygulama
youtube'u aç|site
whatsapp'ı aç|site
oyun oynamak istiyorum|nasil-oyun
film izlemek istiyorum|nasil-film
fotoğraflarım nerede|klasor
belgelerim nerede|klasor
indirdiğim dosyalar nerede|klasor
cv dosyam nerede|dosya
ekran görüntüsü nasıl alınır|nasil-goruntu
ekran görüntüsünü nereye kaydediyor|nasil-goruntu
yazıcıdan çıktı alamıyorum|nasil-yazici
word dosyası nasıl açılır|nasil-office
office var mı|nasil-office
excel dosyam açılmıyor|nasil-office
klavyem ingilizce oldu|nasil-dil
türkçe karakter çıkmıyor|nasil-dil
yazılar çok küçük|nasil-yazitipi
ekran çok parlak|nasil-cozunurluk
parlaklığı azalt|parlaklik-az
duvar kağıdımı değiştir|nasil-duvar
temayı mavi yap|nasil-duvar
masaüstünü değiştir|nasil-duvar
şifremi unuttum|nasil-parola
güncelleme nasıl yapılır|guncelle
güncellemeden sonra bozuldu|geri-don
virüs var mı|nasil-virus
bu bilgisayarda kaç gb ram var|bellek
işlemcim ne|hakkinda
ekran kartım ne|hakkinda
hangi linux bu|hakkinda
iki saat sonra toplantıyı hatırlat|hatirlat
5 dk sonra haber ver|hatirlat
yarın sabah beni uyandır|hatirlat
bugün ne günü|tarih
saati söyle|saat
kaç yaşındasın|kimsin
nasılsın|selam
seni kim yaptı|kimsin
bana bir şaka yap|saka
hava nasıl|canli
dolar kaç lira|canli
100 dolar kaç tl|canli
3 kere 7|hesap
yüz elli bölü üç|hesap
sesi aç ve firefox'u başlat|ses-ac
bluetooth kulaklığımı bağla|nasil-bluetooth
telefonumdan resim atacağım|nasil-telefon
programı kaldırmak istiyorum|nasil-kaldir
spotify'ı kaldır|None
çöp kutusunu boşalt|cop
çıkış yap|oturum
kamera çalışıyor mu|kamera-yok
usb takıyorum görünmüyor|nasil-usb
zip dosyası açılmıyor|nasil-sikistir
bir şey yazdırmam lazım|nasil-yazici
televizyona nasıl bağlarım|nasil-yansit
yalın a.i nedir|kimsin
siktir git|None
kapat|eksik
aç|eksik
evet|None
müziği kapat|muzik-dur
sesi yarıya indir|ses-kis
bilgisayar geç açılıyor|yavas
ekranda yazılar bulanık|nasil-yazitipi
diskim doldu|disk
yeni kullanıcı ekle|nasil-kullanici
fare çalışmıyor|nasil-fare
tam ekran nasıl yapılır|nasil-tamekran
kopyala yapıştır nasıl yapılır|nasil-kopya
gizli dosyaları göster|nasil-gizli
faturalar nerede|dosya
sesi yüzde yüz yap|ses-yuzde
"""
yanlis = 0
for x in BEKLE.strip().splitlines():
    c, b = x.split("|")
    n = ai.niyet_bul(c)
    a = n[0] if n else "None"
    if a != b:
        yanlis += 1
        print(f"YANLIŞ {c!r}: {a}, beklenen {b}")
for c, b in (("25 çarpı 4", "100"), ("yirmi beş çarpı dört kaç eder", "100"), ("250'nin yüzde 18'i kaç", "45"), ("12+30/2", "27"), ("yüzde 20'si 500", "100"), ("10 bölü 0", "Sıfıra bölünmez."),
             ("bin iki yüz artı otuz", "1.230"), ("1.500 + 2,5", "1.502,5"), ("7 bölü 2", "3,5")):
    h = ai.hesapla(c)
    if h is None or ai.sayi(h) != b:
        yanlis += 1
        print(f"YANLIŞ hesap {c!r}: {h}, beklenen {b}")
for c, b in (("fire fox", "Firefox ESR"), ("firefox u", "Firefox ESR"), ("hesap makinesini", "Hesap Makinesi"), ("excel i", "LibreOffice Calc"), ("writeri", "LibreOffice Writer"), ("pasta", None)):
    u = ai.uygulama_bul(c)
    if (u and u[0]) != b:
        yanlis += 1
        print(f"YANLIŞ uygulama {c!r}: {u}, beklenen {b}")
print(f"{len(BEKLE.strip().splitlines()) + 15} cümleden {yanlis} yanlış")
sys.exit(bool(yanlis))
