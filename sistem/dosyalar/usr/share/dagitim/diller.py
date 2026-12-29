"""Sık kullanılan diller: (yerel ayar, kendi dilindeki adı, klavye düzeni). Kalanlar sistem listesinden gelir."""
import re

DILLER = [
    ("tr_TR", "Türkçe", "tr"), ("en_US", "English (US)", "us"), ("en_GB", "English (UK)", "gb"), ("de_DE", "Deutsch", "de"),
    ("fr_FR", "Français", "fr"), ("es_ES", "Español", "es"), ("it_IT", "Italiano", "it"), ("pt_PT", "Português", "pt"),
    ("pt_BR", "Português (Brasil)", "br"), ("nl_NL", "Nederlands", "us"), ("pl_PL", "Polski", "pl"), ("ru_RU", "Русский", "us,ru"),
    ("uk_UA", "Українська", "us,ua"), ("ar_SA", "العربية", "us,ara"), ("fa_IR", "فارسی", "us,ir"), ("he_IL", "עברית", "us,il"),
    ("az_AZ", "Azərbaycanca", "az"), ("ku_TR", "Kurdî", "tr"), ("kk_KZ", "Қазақша", "us,kz"), ("uz_UZ", "Oʻzbekcha", "us"),
    ("el_GR", "Ελληνικά", "us,gr"), ("bg_BG", "Български", "us,bg"), ("ro_RO", "Română", "ro"), ("hu_HU", "Magyar", "hu"),
    ("cs_CZ", "Čeština", "cz"), ("sk_SK", "Slovenčina", "sk"), ("sr_RS", "Српски", "us,rs"), ("hr_HR", "Hrvatski", "hr"),
    ("bs_BA", "Bosanski", "ba"), ("sq_AL", "Shqip", "al"), ("sv_SE", "Svenska", "se"), ("da_DK", "Dansk", "dk"),
    ("nb_NO", "Norsk", "no"), ("fi_FI", "Suomi", "fi"), ("ka_GE", "ქართული", "us,ge"), ("hy_AM", "Հայերեն", "us,am"),
    ("hi_IN", "हिन्दी", "us,in"), ("id_ID", "Bahasa Indonesia", "us"), ("vi_VN", "Tiếng Việt", "us"),
    ("zh_CN", "简体中文", "us"), ("ja_JP", "日本語", "jp"), ("ko_KR", "한국어", "kr"),
]


def destekli():
    """Sistemin üretebildiği UTF-8 yerel ayarlar: {kod: SUPPORTED dosyasındaki ad}"""
    try:
        with open("/usr/share/i18n/SUPPORTED", encoding="utf-8") as f:
            return {m[1]: m[0].split()[0] for m in re.finditer(r"^([a-z]{2,3}_[A-Z]{2})(?:\.UTF-8)? UTF-8$", f.read(), re.M)}
    except OSError:
        return {d[0]: d[0] + ".UTF-8" for d in DILLER}


def liste():
    """[(kod, ad, klavye)]: önce bilinenler, sonra sistemdeki diğerleri."""
    var = destekli()
    bilinen = [d for d in DILLER if d[0] in var]
    adlar = {d[0] for d in bilinen}
    return bilinen + [(k, k, "us") for k in sorted(var) if k not in adlar]
