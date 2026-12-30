# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Point d'entrée : python -m mosaicsaver [index|run|preview|daemon|config]

Compatible avec la convention Windows des économiseurs (.scr) :
  /s plein écran · /c[:hwnd] configuration · /p <hwnd> aperçu (ignoré) · sans argument = configuration
"""
import argparse
import multiprocessing
import os
import shutil
import subprocess
import sys

from . import config as C
from .i18n import set_language, tr


def daemon(cfg, args):
    """Linux : lance l'économiseur après N minutes d'inactivité (voir idle.py :
    Wayland natif, GNOME, X11 ou swayidle ; rien à installer en général)."""
    from . import idle
    from .indexer import run_index
    try:
        run_index(cfg, quiet=True)
    except Exception as e:
        print(f"index: {e}", file=sys.stderr)
    minutes = args.idle if args.idle else cfg["daemon"]["idle_minutes"]
    eng, errors = idle.detect()
    if eng is None:
        raise SystemExit(tr("daemon.need_swayidle", cmd=C.install_cmd("swayidle"))
                         + "\n  " + "\n  ".join(errors))
    print(f"idle: {eng.name}, {minutes:g} min", flush=True)
    prog, a = C.self_cmd("run", config=args.config)
    lock = bool(cfg["daemon"].get("lock_on_exit"))
    while True:
        eng.wait_idle(minutes * 60)
        # l'économiseur se ferme tout seul au moindre mouvement (et verrouille si demandé)
        r = subprocess.run([prog, *a], cwd=str(C.work_dir()), env=C.system_env())
        if lock and r.returncode != 0:
            # arrêt anormal (plantage, processus tué) : la session ne doit pas rester ouverte
            from .lock import lock_session
            lock_session()


def selftest():
    """Vérifie que les composants indispensables se chargent (utilisé par la CI). -> code retour."""
    import importlib
    if sys.stdout is None:   # exécutable Windows sans console : résultat dans un fichier
        sys.stdout = open("selftest.txt", "w", encoding="utf-8")
    ok = True
    checks = [("numpy", True), ("PIL", True), ("pygame", True), ("scipy.spatial", True),
              ("pi_heif", False)]
    for name, required in checks:
        try:
            m = importlib.import_module(name)
            print(f"ok   {name} {getattr(m, '__version__', '')}")
        except Exception as e:
            print(f"{'FAIL' if required else 'warn'} {name}: {e}")
            ok = ok and not required
    from .matcher import Matcher
    import numpy as np
    m = Matcher(np.random.default_rng(0).random((5000, 3)) * 255)
    print(("ok  " if m.tree is not None else "FAIL") + " kd-tree")
    ok = ok and m.tree is not None
    try:
        from . import gui  # noqa: F401  (liaison Qt)
        print("ok   Qt", gui.QtCore.qVersion())
    except Exception as e:
        print(f"FAIL Qt: {e}")
        ok = False
    print("selftest", "OK" if ok else "FAILED")
    sys.stdout.flush()
    return 0 if ok else 1


def windows_args(argv):
    """Traduit les arguments Windows (/s, /c:1234, /p 1234...) en sous-commandes."""
    if not argv:
        # sans argument (« Paramètres » d'un .scr Windows, double-clic sur l'exécutable
        # ou l'AppImage) : configuration
        return ["config"]
    flag = argv[0].lower()
    if flag[:1] in "/-" and flag[1:2] in ("s", "c", "p") and len(flag.split(":")[0]) == 2:
        return {"s": ["run"], "c": ["config"], "p": ["noop"]}[flag[1]]
    return argv


def main(argv=None):
    multiprocessing.freeze_support()  # indispensable pour l'indexation parallèle une fois empaqueté
    argv = windows_args(list(sys.argv[1:] if argv is None else argv))
    set_language(None)
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--config")
    known, _ = pre.parse_known_args(argv)
    try:
        cfg = C.load(known.config)
    except Exception as e:
        raise SystemExit(f"{known.config or C.config_path()}: {e}")
    set_language(cfg.get("language"))

    ap = argparse.ArgumentParser(prog="mosaicsaver", description=tr("cli.description"))
    ap.add_argument("--config", help=tr("cli.config"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("index", help=tr("cli.index"))
    p.add_argument("--force", action="store_true", help=tr("cli.force"))
    p = sub.add_parser("run", help=tr("cli.run"))
    p.add_argument("--window", action="store_true", help=tr("cli.window"))
    p.add_argument("--record", help=tr("cli.record"))
    p.add_argument("--duration", type=float, help=tr("cli.duration"))
    p.add_argument("--screens", type=int, help=tr("cli.screens"))
    p.add_argument("--stats", action="store_true", help=tr("cli.stats"))
    sub.add_parser("preview", help=tr("cli.preview"))
    p = sub.add_parser("config", help=tr("cli.gui"))
    p.add_argument("--path", action="store_true", help=tr("cli.path"))
    p = sub.add_parser("daemon", help=tr("cli.daemon"))
    p.add_argument("--idle", type=float, help=tr("cli.idle"))
    sub.add_parser("noop")
    sub.add_parser("selftest")
    args = ap.parse_args(argv)

    if args.cmd == "noop":
        return
    if args.cmd == "selftest":
        sys.exit(selftest())
    if args.cmd == "index":
        from .indexer import run_index
        run_index(cfg, force=args.force)
    elif args.cmd in ("run", "preview"):
        from .saver import Saver
        windowed = args.cmd == "preview" or args.window
        Saver(cfg, windowed=windowed, record=getattr(args, "record", None),
              duration=getattr(args, "duration", None),
              screens=getattr(args, "screens", None),
              stats=getattr(args, "stats", False)).run()
    elif args.cmd == "config":
        path = args.config or C.config_path()
        if args.path:
            print(path)
            return
        try:
            from .gui import main as gui_main
        except ImportError as e:  # Qt absent : on ouvre le fichier texte
            print(tr("cli.gui_unavailable", e=e, path=path))
            if sys.platform == "win32":
                os.startfile(path)
            else:
                if shutil.which("xdg-open"):
                    subprocess.Popen(["xdg-open", str(path)], env=C.system_env())
            return
        sys.exit(gui_main(path))
    elif args.cmd == "daemon":
        daemon(cfg, args)


if __name__ == "__main__":
    main()
