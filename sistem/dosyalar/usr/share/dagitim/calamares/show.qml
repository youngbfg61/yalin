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
        Image { anchors.fill: parent; source: "file:///usr/share/backgrounds/dagitim/" + resim + ".png"; fillMode: Image.PreserveAspectCrop }
        Rectangle {
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
            height: 104; color: "#e60d2420"
            Text { x: 24; y: 18; text: baslik; color: "#ffffff"; font.pixelSize: 22; font.bold: true }
            Text { x: 24; y: 54; width: parent.width - 48; text: metin; color: "#dfe8e5"; font.pixelSize: 15; wrapMode: Text.WordWrap }
        }
    }

    Sayfa { resim: "orman"; baslik: sunum.tr ? "__AD__ kuruluyor" : "Installing __AD__"; metin: sunum.tr ? "Birkaç dakika sürebilir. Bu sırada kısaca tanışalım." : "This can take a few minutes. Meanwhile, a quick tour." }
    Sayfa { resim: "kiremit"; baslik: sunum.tr ? "Kendine benzet" : "Make it yours"; metin: sunum.tr ? "Görünüm uygulamasında beş renk, koyu mod, menü stilleri ve ince ayarlar var." : "The Appearance app has five colours, dark mode, menu styles and fine-tuning." }
    Sayfa { resim: "deniz"; baslik: sunum.tr ? "İhtiyacın olan burada" : "What you need is here"; metin: sunum.tr ? "Firefox ve LibreOffice kurulu gelir. Gerisi için yazılım merkezine bak." : "Firefox and LibreOffice come installed. Find the rest in the software centre." }
    Sayfa { resim: "erik-koyu"; baslik: sunum.tr ? "Güvenlik kendiliğinden" : "Security takes care of itself"; metin: sunum.tr ? "Güvenlik güncellemeleri her gün kurulur. Yeni sürümleri Güncelleme Yöneticisi haber verir." : "Security updates install daily. Update Manager tells you about new versions." }
}
