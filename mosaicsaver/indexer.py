# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Exploration des répertoires et calcul de la colorimétrie de chaque image."""
import hashlib
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import config as C
from .db import DB
from .i18n import tr
from .imaging import open_rgb, image_stats


def db_path():
    return C.cache_dir() / "index.sqlite"


def thumb_path_for(path: str) -> Path:
    h = hashlib.sha1(path.encode("utf-8", "surrogatepass")).hexdigest()
    return C.cache_dir() / "thumbs" / h[:2] / (h[2:22] + ".jpg")


def detect_aspect(cfg):
    a = C.parse_aspect(cfg["index"]["aspect"])
    if a:
        return a
    try:
        import pygame
        pygame.display.init()
        w, h = pygame.display.get_desktop_sizes()[0]
        pygame.display.quit()
        return w / h
    except Exception:
        return 16 / 9


class Throttle:
    """Laisse passer un appel au plus toutes les `period` secondes (ou si `force`)."""

    def __init__(self, fn, period=0.5):
        self.fn, self.period, self.last = fn, period, 0.0

    def __call__(self, *args, force=False):
        now = time.monotonic()
        if self.fn and (force or now - self.last >= self.period):
            self.last = now
            self.fn(*args)


def scan(cfg, tick=None):
    """Images des répertoires configurés. `tick(n)` : nombre trouvé jusqu'ici."""
    exts = {e.lower() for e in cfg["extensions"]}
    found = {}
    tick = Throttle(tick)
    for root in cfg["directories"]:
        if not os.path.isdir(root):
            print("  ! " + tr("idx.missing_dir", d=root), file=sys.stderr)
            continue
        walker = os.walk(root) if cfg["recursive"] else [(root, [], os.listdir(root))]
        for d, dirs, files in walker:
            dirs[:] = [x for x in dirs if not x.startswith(".")]
            for f in files:
                if os.path.splitext(f)[1].lower() in exts:
                    p = os.path.join(d, f)
                    try:
                        st = os.stat(p)
                    except OSError:
                        continue
                    if st.st_size > 0:
                        found[p] = (st.st_mtime, st.st_size)
                        tick(len(found))
    tick(len(found), force=True)
    return found


def _detail_job(job):
    """Rattrapage du contraste à partir de la vignette (bases d'une version antérieure)."""
    path, thumb, aspect = job
    try:
        return image_stats(open_rgb(thumb), aspect)[1], path
    except Exception:
        return 0.0, path


def _process(job):
    path, mtime, size, thumb, thumb_size, aspect = job
    try:
        im = open_rgb(path, (thumb_size, thumb_size))
        w, h = im.size
        im.thumbnail((thumb_size, thumb_size))
        thumb.parent.mkdir(parents=True, exist_ok=True)
        im.save(thumb, "JPEG", quality=88)
        (r, g, b), detail = image_stats(im, aspect)
        return (path, mtime, size, w, h, float(r), float(g), float(b), str(thumb), detail), None
    except Exception as e:  # image corrompue, format inconnu...
        return None, f"{path}: {e}"


class IndexLock:
    """Empêche deux indexations simultanées (interface, démon, économiseur)."""

    def __init__(self):
        self.path = C.cache_dir() / "index.lock"
        self.fd = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            if time.time() - self.path.stat().st_mtime > 6 * 3600:
                self.path.unlink()  # verrou abandonné (plantage)
        except OSError:
            pass
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(self.fd, str(os.getpid()).encode())
            return True
        except FileExistsError:
            return False

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)
            try:
                self.path.unlink()
            except OSError:
                pass


def index_age_hours():
    p = db_path()
    return (time.time() - p.stat().st_mtime) / 3600 if p.exists() else float("inf")


def run_index(cfg, force=False, quiet=False, log=None, progress=None):
    """Met à jour la base. `log(str)` et `progress(done, total)` sont optionnels
    (par défaut : affichage console). Pendant l'exploration des répertoires,
    `total` vaut 0 et `done` est le nombre d'images trouvées jusqu'ici."""
    console = log is None and not quiet
    if log is None:
        log = (lambda *a: None) if quiet else print
    if progress is None and not quiet:
        open_line = [False]   # une ligne de progression attend son retour à la ligne

        def progress(done, total):
            text = f"{done}/{total}" if total else tr("idx.scan_progress", n=done)
            end = "\n" if total and done == total else ""
            print("\r  " + text, end=end, flush=True)
            open_line[0] = not end

        if console:
            def log(msg):
                if open_line[0]:
                    print()
                    open_line[0] = False
                print(msg)
    with IndexLock() as ok:
        if not ok:
            log(tr("idx.locked"))
            return False
        _run_index(cfg, force, log, progress)
        return True


def _run_index(cfg, force, log, progress):
    db = DB(db_path())
    aspect = detect_aspect(cfg)
    old_aspect = float(db.get_meta("aspect", 0) or 0)
    if abs(old_aspect - aspect) > 0.01:
        force = True  # le format d'écran a changé : recalcul des moyennes
    t0 = time.time()
    log(tr("idx.scanning", n=len(cfg["directories"])))
    files = scan(cfg, tick=(lambda n: progress(n, 0)) if progress else None)
    known = db.file_states()
    removed = [p for p in known if p not in files]
    for p in removed:
        try:
            os.remove(known[p][2])
        except OSError:
            pass
    db.delete_paths(removed)
    todo = [(p, m, s) for p, (m, s) in files.items()
            if force or p not in known or known[p][0] != m or known[p][1] != s]
    log(tr("idx.found", found=len(files), todo=len(todo), removed=len(removed)))
    if todo:
        ts = cfg["index"]["thumb_size"]
        jobs = [(p, m, s, thumb_path_for(p), ts, aspect) for p, m, s in todo]
        workers = cfg["index"]["workers"] or os.cpu_count() or 2
        batch, errors, done = [], 0, 0
        report = Throttle(progress)
        report(0, len(jobs), force=True)
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for row, err in ex.map(_process, jobs, chunksize=4):
                done += 1
                if row:
                    batch.append(row)
                else:
                    errors += 1
                    log(f"  ! {err}")
                if len(batch) >= 200:
                    db.upsert_many(batch)
                    batch.clear()
                report(done, len(jobs), force=done == len(jobs))
        db.upsert_many(batch)
        log(tr("idx.errors", n=errors))
    missing = db.missing_detail()
    if missing:   # contraste absent (base créée par une version antérieure)
        workers = cfg["index"]["workers"] or os.cpu_count() or 2
        with ProcessPoolExecutor(max_workers=workers) as ex:
            db.set_details(list(ex.map(_detail_job, [(p, t, aspect) for p, t in missing],
                                       chunksize=16)))
    db.set_meta("aspect", aspect)
    db.set_meta("indexed_at", time.time())
    log(tr("idx.done", t=f"{time.time() - t0:.1f}", path=db_path()))
