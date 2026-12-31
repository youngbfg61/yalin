// Yalın Tarayıcı ayarları. Her açılışta profile yeniden yazılır; kendi değişikliklerin için about:config yerine
// ~/.local/share/yalin-tarayici/kendi.js dosyasını kullan.
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
user_pref("svg.context-properties.content.enabled", true);
// Yanda dikey sekmeler
user_pref("sidebar.revamp", true);
user_pref("sidebar.verticalTabs", true);
user_pref("sidebar.main.tools", "aichat,bookmarks,history,syncedtabs");
user_pref("sidebar.verticalTabs.dragToPinPromo.dismissed", true);
user_pref("browser.tabs.groups.enabled", true);
user_pref("browser.uidensity", 0);
user_pref("browser.tabs.inTitlebar", 1);  // Başlık çubuğu ayrı yer kaplamasın
user_pref("browser.translations.neverTranslateLanguages", "tr");
user_pref("browser.toolbars.bookmarks.visibility", "newtab");
// Açılış ve karşılama
user_pref("browser.startup.homepage", "file:///usr/share/yalin-tarayici/yeni.html");
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("browser.aboutwelcome.enabled", false);
user_pref("trailhead.firstrun.didSeeAboutWelcome", true);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.newtabpage.activity-stream.showSponsoredTopSites", false);
user_pref("browser.newtabpage.activity-stream.showSponsoredCheckboxes", false);
user_pref("browser.newtabpage.activity-stream.feeds.section.topstories", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.addons", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features", false);
user_pref("browser.preferences.moreFromMozilla", false);
// Korumalı yayınlar (Netflix, Disney+, Spotify): Widevine parçası Google'dan iner
user_pref("media.eme.enabled", true);
user_pref("media.gmp-widevinecdm.enabled", true);
user_pref("media.gmp-widevinecdm.visible", true);
// Akıcılık
user_pref("general.smoothScroll", true);
user_pref("apz.overscroll.enabled", true);
user_pref("browser.sessionstore.interval", 30000);
// Gizlilik
user_pref("browser.contentblocking.category", "standard");
user_pref("dom.security.https_only_mode", false);
user_pref("dom.security.https_first", true);
// Yan çubuktaki sohbet: kendi bilgisayarındaki Yalın AI
user_pref("browser.ml.chat.enabled", true);
user_pref("browser.ml.chat.hideLocalhost", false);
user_pref("browser.ml.chat.provider", "http://localhost:8767/");
