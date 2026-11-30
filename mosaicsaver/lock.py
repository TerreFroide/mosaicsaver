# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Linux : verrouiller la session à la sortie de l'économiseur.

Mosaic Saver ne demande jamais de mot de passe lui-même : il demande au bureau
d'afficher son propre écran de verrouillage (KDE, GNOME…), qui reste seul juge.
Sous Windows, c'est Windows qui verrouille (option « ScreenSaverIsSecure »,
voir winsaver.py)."""
import os
import shutil
import subprocess
import sys
import time

from . import config as C


def _run(cmd, timeout=5):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           env=C.system_env())
        return r.returncode == 0, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return False, ""


def _session_id():
    """Session graphique de l'utilisateur. Un service systemd n'a pas XDG_SESSION_ID :
    on demande alors à logind la session « Display » de l'utilisateur."""
    sid = os.environ.get("XDG_SESSION_ID")
    if sid:
        return sid
    ok, out = _run(["loginctl", "show-user", str(os.getuid()), "-p", "Display", "--value"])
    return out if ok and out else None


def _locked(sid):
    ok, out = _run(["loginctl", "show-session", sid, "-p", "LockedHint", "--value"])
    return ok and out == "yes"


def _wait_locked(sid, seconds=2.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if _locked(sid):
            return True
        time.sleep(0.2)
    return False


def lock_session():
    """Demande le verrouillage, par ordre de préférence :
    1. logind (loginctl lock-session) : KDE, GNOME et la plupart des bureaux ;
    2. l'interface D-Bus org.freedesktop.ScreenSaver ;
    3. xdg-screensaver lock.
    Quand logind sait dire si la session est verrouillée (LockedHint), on passe à la
    méthode suivante tant que ce n'est pas le cas. Retourne True si une méthode a
    abouti (ou n'a pas pu être vérifiée)."""
    if not sys.platform.startswith("linux"):
        return False
    sid = _session_id() if shutil.which("loginctl") else None
    if sid and _locked(sid):
        return True
    methods = []
    if sid:
        methods.append(["loginctl", "lock-session", sid])
    if shutil.which("gdbus"):
        methods.append(["gdbus", "call", "--session", "--dest", "org.freedesktop.ScreenSaver",
                        "--object-path", "/ScreenSaver", "--method", "org.freedesktop.ScreenSaver.Lock"])
    if shutil.which("xdg-screensaver"):
        methods.append(["xdg-screensaver", "lock"])
    done = False
    for cmd in methods:
        ok, _ = _run(cmd)
        if not ok:
            continue
        done = True
        if not sid or _wait_locked(sid):
            return True
    if not done:
        print("lock: " + ("aucune méthode de verrouillage disponible / no lock method"
                          if not methods else "échec / failed"), file=sys.stderr)
    return done
