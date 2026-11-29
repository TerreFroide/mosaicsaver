# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Intégration Windows : déclarer MosaicSaver.scr comme écran de veille actif.
Toutes les fonctions sont sans effet hors Windows."""
import subprocess
import sys
from pathlib import Path

DESKTOP_KEY = r"Control Panel\Desktop"
SPI_SETSCREENSAVEACTIVE = 0x0011
SPI_SETSCREENSAVETIMEOUT = 0x000F
SPIF_UPDATE = 0x01 | 0x02   # SPIF_UPDATEINIFILE | SPIF_SENDCHANGE


def scr_path():
    """Chemin du .scr installé à côté de l'exécutable (version empaquetée), sinon None."""
    if sys.platform != "win32" or not getattr(sys, "frozen", False):
        return None
    p = Path(sys.executable).with_name("MosaicSaver.scr")
    return p if p.exists() else None


def _short(path):
    import ctypes
    buf = ctypes.create_unicode_buffer(1024)
    n = ctypes.windll.kernel32.GetShortPathNameW(str(path), buf, 1024)
    return buf.value if n else str(path)


def _read(name):
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, DESKTOP_KEY) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def is_ours():
    scr = scr_path()
    cur = _read("SCRNSAVE.EXE")
    if not scr or not cur:
        return False
    return cur.lower() in (str(scr).lower(), _short(scr).lower())


def set_timeout(minutes):
    if sys.platform != "win32":
        return
    import ctypes
    ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETSCREENSAVETIMEOUT, max(60, int(minutes * 60)), None, SPIF_UPDATE)


def activate(minutes):
    """Déclare notre .scr comme écran de veille de l'utilisateur courant."""
    import ctypes
    import winreg
    scr = scr_path()
    if not scr:
        raise RuntimeError("MosaicSaver.scr introuvable / not found")
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, DESKTOP_KEY, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "SCRNSAVE.EXE", 0, winreg.REG_SZ, _short(scr))
    ctypes.windll.user32.SystemParametersInfoW(SPI_SETSCREENSAVEACTIVE, 1, None, SPIF_UPDATE)
    set_timeout(minutes)


def open_settings():
    if sys.platform == "win32":
        subprocess.Popen(["control.exe", "desk.cpl,,@screensaver"])
