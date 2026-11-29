# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Traductions. La langue suit celle du système, sauf si `language` est fixé
dans la configuration. Pour ajouter une langue : copier locales/en.py en
locales/<code>.py, traduire, puis l'ajouter à CATALOGS ci-dessous."""
import locale
import os
import subprocess
import sys

from .locales import ar, bn, en, es, fr, hi, pt, ru, ur, zh

# Les 10 langues les plus parlées au monde (locuteurs natifs + seconde langue)
CATALOGS = {"en": en.STRINGS, "zh": zh.STRINGS, "hi": hi.STRINGS, "es": es.STRINGS,
            "ar": ar.STRINGS, "fr": fr.STRINGS, "bn": bn.STRINGS, "pt": pt.STRINGS,
            "ru": ru.STRINGS, "ur": ur.STRINGS}
RTL = {"ar", "ur"}   # écritures de droite à gauche
NAMES = {code: cat["lang.name"] for code, cat in CATALOGS.items()}
FALLBACK = "en"

_lang = None


def detect():
    """Code langue (2 lettres) de l'utilisateur, ou FALLBACK si non pris en charge."""
    code = ""
    if sys.platform == "win32":
        try:
            import ctypes
            lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            code = locale.windows_locale.get(lcid, "")
        except Exception:
            pass
    if not code:
        for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
            v = os.environ.get(var, "")
            if v and v not in ("C", "POSIX", "C.UTF-8"):
                code = v.split(":")[0]
                break
    if not code and sys.platform == "darwin":
        try:
            out = subprocess.run(["defaults", "read", "-g", "AppleLanguages"],
                                 capture_output=True, text=True, timeout=3).stdout
            code = out.strip("()\n ").split(",")[0].strip(' "\n')
        except Exception:
            pass
    code = code[:2].lower()
    return code if code in CATALOGS else FALLBACK


def set_language(code=None):
    """`code` : "auto"/None (langue du système) ou un code de CATALOGS."""
    global _lang
    _lang = code if code in CATALOGS else detect()
    return _lang


def language():
    return _lang or set_language()


def is_rtl(code=None):
    return (code or language()) in RTL


def tr_in(lang, key, **kw):
    """Traduction dans une langue donnée (repli : anglais, puis la clé elle-même)."""
    s = CATALOGS.get(lang, {}).get(key)
    if s is None:
        s = CATALOGS[FALLBACK].get(key, key)
    return s.format(**kw) if kw else s


def tr(key, **kw):
    return tr_in(language(), key, **kw)
