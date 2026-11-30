# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Configuration (TOML) et emplacements des fichiers selon l'OS."""
import os
import sys
import copy
import tomllib
from pathlib import Path

APP = "mosaicsaver"


def system_env():
    """Environnement pour lancer un programme du système. Dans la version empaquetée
    (PyInstaller, AppImage), LD_LIBRARY_PATH désigne les bibliothèques embarquées :
    des outils comme gdbus les chargeraient au lieu de celles du système et
    échoueraient (« undefined symbol »). On rétablit la valeur d'origine."""
    env = dict(os.environ)
    if getattr(sys, "frozen", False) and sys.platform.startswith("linux"):
        orig = env.pop("LD_LIBRARY_PATH_ORIG", None)
        if orig:
            env["LD_LIBRARY_PATH"] = orig
        else:
            env.pop("LD_LIBRARY_PATH", None)
    return env


def config_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", Path.home())) / APP
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / APP


def cache_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", Path.home())) / APP
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / APP


def app_root() -> Path:
    """Dossier des ressources (README, LICENSE, icône), y compris une fois empaqueté."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent.parent


def work_dir() -> Path:
    return Path(sys.executable).parent if getattr(sys, "frozen", False) else app_root()


def _frozen_exe():
    # AppImage : sys.executable est dans un montage temporaire, $APPIMAGE est le fichier
    return os.environ.get("APPIMAGE") or sys.executable


def self_cmd(*args, config=None):
    """Commande pour relancer ce programme (python -m mosaicsaver, ou l'exécutable)."""
    a = (["--config", str(config)] if config else []) + list(args)
    if getattr(sys, "frozen", False):
        return _frozen_exe(), a
    return sys.executable, ["-m", "mosaicsaver"] + a


def launcher_cmd(*args):
    """Commande durable pour un raccourci ou un service (fonctionne hors du dossier courant)."""
    if getattr(sys, "frozen", False):
        return [_frozen_exe(), *args]
    sh = app_root() / "mosaicsaver.sh"
    if sys.platform != "win32" and sh.exists():
        return [str(sh), *args]
    prog, a = self_cmd(*args)
    return [prog, *a]


def pictures_dir() -> str:
    """Dossier Images de l'utilisateur (nom localisé : ~/Images, ~/Bilder…)."""
    home = Path.home()
    if sys.platform.startswith("linux"):
        f = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")) / "user-dirs.dirs"
        try:
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.startswith("XDG_PICTURES_DIR="):
                    p = Path(os.path.expandvars(line.split("=", 1)[1].strip().strip('"')))
                    if p.is_dir() and p != home:
                        return str(p)
        except OSError:
            pass
    if sys.platform == "win32":
        od = os.environ.get("OneDrive")
        if od and (Path(od) / "Pictures").is_dir() and not (home / "Pictures").is_dir():
            return str(Path(od) / "Pictures")
    return str(home / "Pictures")


DEFAULTS = {
    "language": "auto",          # "auto" (langue du système), ou en, zh, hi, es, ar, fr, bn, pt, ru, ur
    "directories": [pictures_dir()],
    "recursive": True,
    "extensions": [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff",
                   ".gif", ".heic", ".heif"],
    "display": {
        "hold_seconds": 5.0,     # durée d'affichage de l'image avant le zoom
        "zoom_seconds": 20.0,    # durée du zoom (image entière -> une case)
        "grid_size": 256,        # nombre de "pixels" de mosaïque par côté
        "fps": 50,
        "multi_monitor": "mosaic",  # mosaic (une mosaïque par écran) | black | primary
        "pixel_visible": 30.0,   # hauteur (px écran) d'une case quand la pixelisation devient nette
        "tiles_start": 50.0,     # hauteur d'une case à partir de laquelle les images apparaissent
        "tiles_full": 80.0,      # hauteur d'une case où les images sont totalement opaques
    },
    "mosaic": {
        "max_tiles": 700,        # nombre maxi d'images affichées simultanément
        "adaptive": True,        # réduit max_tiles automatiquement si la machine rame
        "tile_resolution": 256,  # largeur (px) des vignettes en mémoire GPU
        "candidates": 6,         # tirage aléatoire parmi les N images les plus proches
        "recent_exclusion": 30,  # n'utilise pas comme cible les N dernières images
        "min_color_jump": 20.0,  # écart de couleur minimal (ΔE) entre une image et la suivante
        "prefer_detail": 0.5,    # préférence pour les images contrastées comme image suivante (0..1)
        "min_contrast": 10.0,    # contraste (écart-type de luminance) minimal d'une image suivante
        "escape_stuck": True,    # saut vers une image aléatoire si l'enchaînement s'enlise
        "loader_threads": 4,
    },
    "color": {
        "tolerance": 8.0,        # ΔE en dessous duquel une image n'est pas retouchée
        "correction": 0.85,      # force de la correction colorimétrique (0 = jamais)
        "fade_seconds": 3.0,     # retour progressif aux couleurs d'origine après le zoom
    },
    "index": {
        "workers": 0,            # 0 = nombre de cœurs
        "aspect": "auto",        # "auto" ou "16:9", "16:10"... (format de l'écran)
        "thumb_size": 384,
        "auto_hours": 24.0,      # mise à jour auto de l'index au lancement si plus ancien (0 = jamais)
    },
    "daemon": {
        "idle_minutes": 10,
        "lock_on_exit": False,   # verrouiller la session à la sortie de l'économiseur
    },
}

EXAMPLE = '''# Configuration de Mosaic Saver / Mosaic Saver configuration
language = "auto"
directories = ["~/Pictures"]   # répertoires à explorer
recursive = true

[display]
hold_seconds = 5.0      # temps d'affichage d'une image avant de zoomer
zoom_seconds = 20.0     # durée du zoom
grid_size = 256         # résolution de la mosaïque (cases par côté)
fps = 50

[mosaic]
max_tiles = 700         # limite d'images simultanées (baisser sur machine modeste)
adaptive = true         # ajustement automatique selon les performances
candidates = 6          # variété : tirage parmi les N meilleures correspondances

[color]
tolerance = 8.0         # écart de couleur (ΔE) accepté sans retouche
correction = 0.85       # 0 = jamais retoucher, 1 = retouche complète

[daemon]
idle_minutes = 10
lock_on_exit = false    # verrouiller la session à la sortie de l'économiseur
'''


def _merge(base, over):
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def config_path() -> Path:
    return config_dir() / "config.toml"


def load(path=None) -> dict:
    cfg = copy.deepcopy(DEFAULTS)
    path = Path(path) if path else config_path()
    if not path.exists() and path == config_path():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(EXAMPLE, encoding="utf-8")
    if path.exists():
        with open(path, "rb") as f:
            _merge(cfg, tomllib.load(f))
    cfg["directories"] = [str(Path(os.path.expandvars(d)).expanduser())
                          for d in cfg["directories"]]
    cfg["_path"] = str(path)   # interne (non enregistré)
    return cfg


def parse_aspect(value):
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str) and ":" in value:
        a, b = value.split(":")
        return float(a) / float(b)
    return None


def _fmt(v):
    import json
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_fmt(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)


def dumps(cfg) -> str:
    lines = ["# Configuration de Mosaic Saver (modifiable à la main ou avec "
             "`mosaicsaver config`)"]
    tables = []
    for k, v in cfg.items():
        if k.startswith("_"):
            continue
        if isinstance(v, dict):
            tables.append((k, v))
        else:
            lines.append(f"{k} = {_fmt(v)}")
    for name, tbl in tables:
        lines.append(f"\n[{name}]")
        lines += [f"{k} = {_fmt(v)}" for k, v in tbl.items()]
    return "\n".join(lines) + "\n"


def save(cfg, path=None):
    path = Path(path) if path else config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(dumps(cfg), encoding="utf-8")
    tomllib.loads(tmp.read_text(encoding="utf-8"))  # vérification
    os.replace(tmp, path)


_PKG_MANAGERS = [("zypper", "sudo zypper install {p}"), ("apt", "sudo apt install {p}"),
                 ("dnf", "sudo dnf install {p}"), ("pacman", "sudo pacman -S {p}"),
                 ("apk", "sudo apk add {p}"), ("xbps-install", "sudo xbps-install {p}"),
                 ("emerge", "sudo emerge {p}"), ("nix-env", "nix-env -iA nixpkgs.{p}")]


def install_cmd(package):
    """Commande d'installation adaptée à la distribution Linux détectée."""
    import shutil
    for exe, cmd in _PKG_MANAGERS:
        if shutil.which(exe):
            return cmd.format(p=package)
    return f"sudo <package-manager> install {package}"
