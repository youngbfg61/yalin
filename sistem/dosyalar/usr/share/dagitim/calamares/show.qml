import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation {
    id: sunum
    // Türkçe dışındaki dillerde İngilizce göster
    property bool tr: Qt.locale().name.substring(0, 2) === "tr"
    Timer { interval: 9000; running: sunum.activatedInCalamares; repeat: true; onTriggered: sunum.goToNextSlide() }

    function onActivate() { sunum.currentSlide = 0; }

    component Sayfa: Slide {
        property string resim
        property string baslik
        property string metin
        Image { anchors.fill: parent; source: "file:///usr/share/backgrounds/dagitim/" + resim; fillMode: Image.PreserveAspectCrop }
        Rectangle {
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
            height: 104; color: "#e60d2420"
            Text { x: 24; y: 18; text: baslik; color: "#ffffff"; font.pixelSize: 22; font.bold: true }
            Text { x: 24; y: 54; width: parent.width - 48; text: metin; color: "#dfe8e5"; font.pixelSize: 15; wrapMode: Text.WordWrap }
        }
    }

    Sayfa { resim: "dag-evi.jpg"; baslik: sunum.tr ? "__AD__ kuruluyor" : "Installing __AD__"; metin: sunum.tr ? "İnternete bağlıysan son güncellemeler de yükleniyor. Bu sırada kısaca tanışalım." : "If you are online, the latest updates are installed too. Meanwhile, a quick tour." }
    Sayfa { resim: "koy.jpg"; baslik: sunum.tr ? "Kendine benzet" : "Make it yours"; metin: sunum.tr ? "Görünüm uygulamasında altı renk, koyu mod ve 26 duvar kağıdı var." : "The Appearance app has six colours, dark mode and 26 wallpapers." }
    Sayfa { resim: "akcaagac.jpg"; baslik: sunum.tr ? "İhtiyacın olan burada" : "What you need is here"; metin: sunum.tr ? "Yalın Tarayıcı ve LibreOffice kurulu gelir. Gerisi için Yazılım Merkezi'ne bak." : "Yalın Browser and LibreOffice come installed. Find the rest in the Software Centre." }
    Sayfa { resim: "col.jpg"; baslik: sunum.tr ? "Güvenlik kendiliğinden" : "Security takes care of itself"; metin: sunum.tr ? "Güvenlik güncellemeleri her gün kurulur. Yeni sürümleri Güncelleme Yöneticisi haber verir." : "Security updates install daily. Update Manager tells you about new versions." }
}
