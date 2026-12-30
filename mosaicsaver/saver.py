# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Moteur d'affichage : zoom infini en photomosaïque (SDL2 via pygame-ce, rendu GPU).
Une fenêtre plein écran par moniteur, chacune avec sa propre mosaïque."""
import itertools
import math
import os
import queue
import random
import re
import subprocess
import sys
import threading
import time
from collections import OrderedDict
from pathlib import Path

os.environ.setdefault("SDL_VIDEO_ALLOW_SCREENSAVER", "1")  # ne pas bloquer verrouillage/veille
if sys.platform == "win32":  # vraie résolution malgré la mise à l'échelle Windows (125 %, 150 %...)
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
# fenêtres plein écran : ne pas se réduire quand une autre fenêtre (autre écran) a le focus
os.environ.setdefault("SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS", "0")
# Session Wayland : SDL2 passe par défaut par XWayland, où le curseur ne peut être
# masqué qu'après un mouvement de souris (qui fermerait l'économiseur). En Wayland
# natif, le curseur est masqué dès l'apparition de la fenêtre. Repli X11 si échec.
_WAYLAND_AUTO = (sys.platform.startswith("linux") and os.environ.get("WAYLAND_DISPLAY")
                 and "SDL_VIDEODRIVER" not in os.environ)
if _WAYLAND_AUTO:
    os.environ["SDL_VIDEODRIVER"] = "wayland"

import numpy as np
import pygame
from pygame._sdl2 import video
from PIL import Image

from . import config as C
from . import i18n
from .chooser import choose_target
from .colors import srgb_to_lab, correct_towards
from .db import DB
from .i18n import set_language, tr
from .imaging import open_rgb, cover, image_stats
from .indexer import db_path, index_age_hours
from .matcher import Matcher

HOLD, ZOOM = range(2)
POS_DISPLAY = 0x2FFF0000   # SDL_WINDOWPOS_CENTERED_DISPLAY(i) = POS_DISPLAY | i

# Polices capables d'afficher chaque écriture (message « base vide »)
SCRIPT_FONTS = {
    "zh": ("Hani", ["notosanscjksc", "notosanscjk", "sourcehansanssc", "microsoftyahei",
                    "pingfangsc", "wenquanyimicrohei", "simhei", "simsun"]),
    "hi": ("Deva", ["notosansdevanagari", "nirmalaui", "mangal", "kohinoordevanagari",
                    "lohitdevanagari", "freesans"]),
    "bn": ("Beng", ["notosansbengali", "nirmalaui", "vrinda", "kohinoorbangla",
                    "lohitbengali", "freesans"]),
    "ar": ("Arab", ["notonaskharabic", "notosansarabic", "segoeui", "arial", "geezapro",
                    "dejavusans"]),
    "ur": ("Arab", ["notonastaliqurdu", "notonaskharabic", "notosansarabic", "segoeui",
                    "arial", "dejavusans"]),
    "ru": ("Cyrl", ["notosans", "dejavusans", "segoeui", "arial", "freesans"]),
}


def lower_priority():
    """Un économiseur d'écran ne doit jamais ralentir les tâches de fond de l'utilisateur."""
    try:
        if sys.platform == "win32":
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL
        else:
            os.nice(10)
    except Exception:
        pass


_BLANK_CURSOR = None


def set_cursor_hidden(hidden):
    """Masque le curseur : commande SDL + curseur entièrement transparent (certains
    compositeurs Wayland/KDE/GNOME ignorent la première). Un curseur immobile à
    l'écran marquerait toujours les mêmes pixels : à éviter dans un économiseur."""
    global _BLANK_CURSOR
    try:
        pygame.mouse.set_visible(not hidden)
    except pygame.error:
        pass
    try:   # séparé : la création d'un curseur peut échouer selon le pilote
        if hidden:
            if _BLANK_CURSOR is None:
                _BLANK_CURSOR = pygame.cursors.Cursor((0, 0), pygame.Surface((1, 1), pygame.SRCALPHA))
            pygame.mouse.set_cursor(_BLANK_CURSOR)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    except pygame.error:
        pass


def smoothstep(a, b, x):
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    t = (x - a) / (b - a)
    return t * t * (3 - 2 * t)


def _has_glyphs(font, text):
    """Vérifie que la police dessine vraiment les caractères (et pas des carrés vides)."""
    chars = sorted({ch for ch in text if ord(ch) > 0x2FF and not ch.isspace()})[:80]
    if not chars:
        return True
    missing = pygame.image.tobytes(font.render("\U0010FFFD", True, (255, 255, 255)), "RGBA")
    return all(pygame.image.tobytes(font.render(ch, True, (255, 255, 255)), "RGBA") != missing
               for ch in chars)


def message_font(lang, size, sample):
    """-> (police, langue utilisable). Sans police adaptée : police par défaut + anglais."""
    spec = SCRIPT_FONTS.get(lang)
    if not spec:
        return pygame.font.Font(None, size), lang
    script, names = spec
    for name in names:
        path = pygame.font.match_font(name)
        if not path:
            continue
        font = pygame.font.Font(path, size)
        try:
            font.set_script(script)
        except (AttributeError, pygame.error):
            pass
        if _has_glyphs(font, sample):
            return font, lang
    return pygame.font.Font(None, size), "en"


_LTR_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,:;()/\\-]*[A-Za-z0-9)]|[A-Za-z0-9]")


def render_text(font, text, lang, color=(230, 230, 230)):
    """Rendu d'une ligne. Écritures de droite à gauche : les segments latins restent
    de gauche à droite et l'ensemble est composé de droite à gauche (bidi simplifié)."""
    if lang not in i18n.RTL:
        return font.render(text, True, color)
    runs, pos = [], 0
    for m in _LTR_RUN.finditer(text):
        if m.start() > pos:
            runs.append((text[pos:m.start()], True))
        runs.append((m.group(), False))
        pos = m.end()
    if pos < len(text):
        runs.append((text[pos:], True))
    surfs = []
    for chunk, rtl in runs:
        if not chunk:
            continue
        try:
            font.set_direction(pygame.DIRECTION_RTL if rtl else pygame.DIRECTION_LTR)
        except (AttributeError, pygame.error):
            pass
        surfs.append(font.render(chunk, True, color))
    w = sum(sf.get_width() for sf in surfs)
    h = max(sf.get_height() for sf in surfs)
    out = pygame.Surface((max(1, w), h), pygame.SRCALPHA)
    x = w
    for sf in surfs:          # premier segment à droite
        x -= sf.get_width()
        out.blit(sf, (x, 0))
    return out


class Loader:
    """Chargement des images en arrière-plan, par ordre de priorité.
    Le décodage Pillow libère le GIL, plusieurs threads sont donc efficaces."""

    def __init__(self, nthreads):
        self.q = queue.PriorityQueue()
        self.out = queue.Queue()
        self.gen = 0
        self.seq = itertools.count()
        for _ in range(nthreads):
            threading.Thread(target=self._work, daemon=True).start()

    def submit(self, prio, key, fn, keep=False):
        self.q.put((prio, next(self.seq), None if keep else self.gen, key, fn))

    def new_generation(self):
        """Annule les demandes en attente (changement de cible)."""
        self.gen += 1

    def _work(self):
        while True:
            _, _, gen, key, fn = self.q.get()
            if gen is not None and gen != self.gen:
                self.out.put((key, None))
                continue
            try:
                res = fn()
            except Exception as e:
                print(tr("saver.load_error", key=key, e=e), file=sys.stderr)
                res = None
            self.out.put((key, res))


class Screen:
    """Un moniteur : sa fenêtre, son rendu GPU et sa propre mosaïque."""

    def __init__(self, app, index, win, mode, vsync, threads):
        self.app, self.index, self.win, self.mode = app, index, win, mode
        self.ren = video.Renderer(win, vsync=vsync)
        vp = self.ren.get_viewport()
        self.W, self.H = vp.w, vp.h
        self.hold_drawn = False
        if mode != "mosaic":
            return
        m = app.m
        self.N = int(app.d["grid_size"])
        self.tile_w = int(m["tile_resolution"])
        self.tile_h = max(1, round(self.tile_w * self.H / self.W))
        self.rng = np.random.default_rng()

        # Voisins triés par distance à l'écran (les cases ont le format de l'écran)
        R = self.N
        dy, dx = np.mgrid[-R:R + 1, -R:R + 1]
        dist = np.hypot(dx * self.W, dy * self.H) / self.N
        order = np.argsort(dist, axis=None, kind="stable")
        self.off_dx = dx.ravel()[order].astype(np.int32)
        self.off_dy = dy.ravel()[order].astype(np.int32)
        self.off_r = dist.ravel()[order].astype(np.float32)
        self.hold_drawn = False
        self.loads = 0

        self.loader = Loader(threads)
        self.cache = OrderedDict()   # clé -> Texture (LRU)
        self.cache_cap = app.max_tiles * 2 + 64
        self.pending = set()
        self.full = {}               # clé -> dict (image plein écran déjà téléversée)
        self.phase, self.cycle_t0 = HOLD, 0.0

    # ------------------------------------------------------------ textures
    def texture(self, arr, nearest=False):
        os.environ["SDL_RENDER_SCALE_QUALITY"] = "nearest" if nearest else "linear"
        h, w = arr.shape[:2]
        surf = pygame.image.frombuffer(np.ascontiguousarray(arr).tobytes(), (w, h), "RGB")
        tex = video.Texture.from_surface(self.ren, surf)
        tex.blend_mode = 1  # SDL_BLENDMODE_BLEND
        return tex

    def _load_tile(self, idx, target):
        c = self.app.c
        im = open_rgb(self.app.thumbs[idx], (self.tile_w, self.tile_h))
        arr = np.asarray(cover(im, (self.tile_w, self.tile_h), Image.BILINEAR))
        if target is not None:
            fixed = correct_towards(arr, target, c["correction"], c["tolerance"])
            if fixed is not None:
                arr = fixed
        return arr

    def _load_full(self, idx, target):
        c = self.app.c
        im = open_rgb(self.app.paths[idx], (self.W, self.H))
        plain = np.asarray(cover(im, (self.W, self.H)))
        grid = np.asarray(Image.fromarray(plain).resize((self.N, self.N), Image.BOX))
        corr = None
        if target is not None:
            corr = correct_towards(plain, target, c["correction"], c["tolerance"])
        return {"plain": plain, "corr": corr, "grid": grid}

    def request_tile(self, key, prio):
        if key in self.cache or key in self.pending:
            return
        self.pending.add(key)
        idx, target = key
        self.loader.submit(prio, key, lambda: self._load_tile(idx, target))

    def request_full(self, key):
        if key in self.full or key in self.pending:
            return
        self.pending.add(key)
        _, idx, target = key
        self.loader.submit(-1e9, key, lambda: self._load_full(idx, target), keep=True)

    def pump_loader(self, budget):
        """Téléverse vers le GPU au plus `budget` vignettes par image (évite les saccades)."""
        if self.mode != "mosaic":
            return
        n = 0
        while n < budget:
            try:
                key, res = self.loader.out.get_nowait()
            except queue.Empty:
                break
            self.pending.discard(key)
            if res is None:
                continue
            if key[0] == "full":
                self.full[key] = {
                    "plain": self.texture(res["plain"]),
                    "corr": self.texture(res["corr"]) if res["corr"] is not None else None,
                    "grid": res["grid"]}
            else:
                self.cache[key] = self.texture(res)
                self.app.stat_loads += 1
                while len(self.cache) > self.cache_cap:
                    self.cache.popitem(last=False)
                n += 1

    # ------------------------------------------------------------ cycle
    def start(self, now, offset):
        """Première image (chargée tout de suite). `offset` décale les écrans dans le temps."""
        app = self.app
        busy = app.busy_targets()
        free = [i for i in range(app.n_img) if i not in busy] or list(range(app.n_img))
        first = random.choice(free)
        res = self._load_full(first, None)
        full = {"plain": self.texture(res["plain"]), "corr": None, "grid": res["grid"]}
        self.begin_image(first, full, now)
        self.cycle_t0 = now - offset
        self.hold_drawn = False

    def tile_key(self, cell):
        return self.keys[cell]

    def _build_keys(self):
        """Clé (image, couleur de correction) de chaque case, calculée une fois par cycle."""
        q = ((self.grid_flat // 8) * 8 + 4).tolist()
        self.keys = [(c, tuple(qq) if corr else None)
                     for c, qq, corr in zip(self.choice.tolist(), q, self.need_corr.tolist())]

    def begin_image(self, idx, full, now):
        """L'image `idx` occupe tout l'écran : préparation du zoom suivant."""
        app, c, m = self.app, self.app.c, self.app.m
        self.cur_idx = idx
        app.history.append(idx)
        self.base = full
        self.cycle_t0 = now
        self.phase = HOLD
        self.full = {k: v for k, v in self.full.items() if v is full}
        self.loader.new_generation()
        self.pending = {k for k in self.pending if k[0] == "full"}

        N, k_req = self.N, app.k
        self.grid_flat = full["grid"].reshape(-1, 3).astype(np.int32)
        self.grid_tex = self.texture(full["grid"], nearest=True)
        lab = srgb_to_lab(self.grid_flat)
        dist, cand = app.matcher.query(lab, k_req)
        k = cand.shape[1]
        # tirage biaisé vers les meilleures correspondances, en évitant que deux
        # cases voisines (gauche / haut) affichent la même image
        start = np.minimum((self.rng.random(len(cand)) ** 2 * k).astype(int), k - 1)
        cl, sl = cand.tolist(), start.tolist()
        choice = [0] * (N * N)
        pick = [0] * (N * N)
        for cidx in range(N * N):
            left = choice[cidx - 1] if cidx % N else -1
            up = choice[cidx - N] if cidx >= N else -1
            row = cl[cidx]
            j = sl[cidx]
            for t in range(k):
                jj = (sl[cidx] + t) % k
                if row[jj] != left and row[jj] != up:
                    j = jj
                    break
            choice[cidx], pick[cidx] = row[j], j
        rows = np.arange(len(cand))
        self.choice = np.array(choice)
        cdist = dist[rows, np.array(pick)]

        # Case cible = image suivante : voir chooser.py (diversité des couleurs, contraste)
        recent = set(app.history[-int(m["recent_exclusion"]):]) | app.busy_targets(self)
        if len(recent) >= app.n_img:
            recent = {idx} if app.n_img > 1 else set()
        cell, tile, d, _mode = choose_target(
            app.matcher, lab, idx, recent, app.target_labs[-4:], app.detail, self.rng, k_req,
            min_jump=float(m.get("min_color_jump", 20.0)),
            prefer_detail=float(m.get("prefer_detail", 0.5)),
            min_contrast=float(m.get("min_contrast", 10.0)),
            escape=bool(m.get("escape_stuck", True)),
            get_detail=app.get_detail)
        app.target_labs.append(app.matcher.lab[tile])
        self.choice[cell] = tile
        cdist[cell] = d
        self.need_corr = (cdist > c["tolerance"]) & (c["correction"] > 0)
        self._build_keys()
        self.hold_drawn = False

        self.tx, self.ty = cell % N, cell // N
        self.fx = self.tx * N / (N - 1)  # point fixe du zoom : la case cible
        self.fy = self.ty * N / (N - 1)  # remplit exactement l'écran à la fin
        self.target_idx = tile
        tk = self.tile_key(cell)
        self.target_full_key = ("full", tk[0], tk[1])
        self.request_full(self.target_full_key)
        # préchargement des vignettes autour de la cible
        for rank, cell in enumerate(self.cells_near(0, 0, N, N, app.max_tiles)):
            self.request_tile(self.tile_key(cell), rank)

    def cells_near(self, i0, j0, i1, j1, limit):
        """Cases visibles [i0,i1)x[j0,j1) les plus proches de la cible."""
        N, tx, ty = self.N, self.tx, self.ty
        rmax = max(math.hypot((a - tx) * self.W, (b - ty) * self.H)
                   for a in (i0, i1) for b in (j0, j1)) / N + 1
        n = int(np.searchsorted(self.off_r, rmax, side="right"))
        x = tx + self.off_dx[:n]
        y = ty + self.off_dy[:n]
        sel = np.flatnonzero((x >= i0) & (x < i1) & (y >= j0) & (y < j1))[:limit]
        return (y[sel] * N + x[sel]).tolist()

    # ------------------------------------------------------------ rendu
    def draw_base(self, rect, since):
        b = self.base
        b["plain"].alpha = 255
        b["plain"].draw(dstrect=rect)
        if b["corr"] is not None:
            fade = max(1e-3, float(self.app.c["fade_seconds"]))
            a = 1.0 - smoothstep(0.0, fade, since)
            if a > 0:
                b["corr"].alpha = int(255 * a)
                b["corr"].draw(dstrect=rect)

    def frame(self, now, force=False):
        """Dessine l'image courante. Retourne False si rien n'a changé (image fixe déjà
        affichée) : la boucle principale peut alors dormir au lieu de redessiner."""
        if self.mode != "mosaic":
            if self.hold_drawn and not force:
                return False
            self.ren.draw_color = (0, 0, 0, 255)
            self.ren.clear()
            self.hold_drawn = True
            return True
        W, H, N, d = self.W, self.H, self.N, self.app.d
        since = now - self.cycle_t0
        if self.phase == HOLD:
            if since >= float(d["hold_seconds"]):
                self.phase, self.zoom_t0 = ZOOM, now
            else:
                fading = self.base["corr"] is not None and since < float(self.app.c["fade_seconds"])
                if self.hold_drawn and not fading and not force:
                    return False
                self.ren.draw_color = (0, 0, 0, 255)
                self.ren.clear()
                self.draw_base(pygame.FRect(0, 0, W, H), since)
                self.hold_drawn = True
                return True
        self.ren.draw_color = (0, 0, 0, 255)
        self.ren.clear()

        p = min(1.0, (now - self.zoom_t0) / float(d["zoom_seconds"]))
        z = N ** p
        cw, ch = W / N * z, H / N * z
        x0, y0 = self.fx * (1 - 1 / z), self.fy * (1 - 1 / z)
        ox, oy = -x0 * cw, -y0 * ch
        whole = pygame.FRect(ox, oy, W * z, H * z)
        s = min(cw, ch)

        # 1) image de départ qui se pixelise progressivement
        pix = float(d["pixel_visible"])
        ga = smoothstep(pix * 0.5, pix, s)
        if ga > 0:
            self.grid_tex.alpha = 255
            self.grid_tex.draw(dstrect=whole)
        if ga < 1:
            if ga > 0:
                self.base["plain"].alpha = int(255 * (1 - ga))
                self.base["plain"].draw(dstrect=whole)
            else:
                self.draw_base(whole, since)

        # 2) les "pixels" proches de la cible deviennent des images
        ta = smoothstep(float(d["tiles_start"]), float(d["tiles_full"]), s)
        if ta > 0:
            i0, j0 = max(0, int(x0)), max(0, int(y0))
            i1, j1 = min(N, int(math.ceil(x0 + N / z)) + 1), min(N, int(math.ceil(y0 + N / z)) + 1)
            alpha = int(255 * ta)
            for rank, cell in enumerate(self.cells_near(i0, j0, i1, j1, int(self.app.eff_tiles))):
                key = self.tile_key(cell)
                tex = self.cache.get(key)
                if tex is None:
                    self.request_tile(key, rank)
                    continue
                self.cache.move_to_end(key)
                self.app.stat_tiles += 1
                x, y = cell % N, cell // N
                tex.alpha = alpha
                tex.draw(dstrect=pygame.FRect(ox + x * cw, oy + y * ch, cw, ch))

        # 3) fondu vers l'image cible en pleine résolution
        full = self.full.get(self.target_full_key)
        if full is not None:
            fa = smoothstep(self.tile_w * 1.2, self.tile_w * 2.5, cw)
            if fa > 0:
                tex = full["corr"] or full["plain"]
                tex.alpha = int(255 * fa)
                tex.draw(dstrect=pygame.FRect(ox + self.tx * cw, oy + self.ty * ch, cw, ch))
        if p >= 1.0:
            if full is not None:
                self.begin_image(self.target_full_key[1], full, now)
            else:
                self.request_full(self.target_full_key)  # on attend le chargement
        return True


class Saver:
    def __init__(self, cfg, windowed=False, record=None, duration=None, screens=None,
                 stats=False):
        self.cfg = cfg
        self.stats = stats
        self.stat_tiles = self.stat_loads = 0
        lower_priority()
        self.d, self.m, self.c = cfg["display"], cfg["mosaic"], cfg["color"]
        self.windowed = windowed or record is not None
        self.record = Path(record) if record else None
        self.duration = duration

        paths, thumbs, rgb, self.detail = DB(db_path()).load_all()
        set_language(cfg.get("language"))
        self.paths, self.thumbs = paths, thumbs
        self.matcher = Matcher(rgb) if paths else None
        self.n_img = len(paths)
        self.k = max(1, int(self.m["candidates"]))
        self.max_tiles = int(self.m["max_tiles"])
        self.eff_tiles = float(self.max_tiles)
        self.history = []
        self.target_labs = []        # couleurs des dernières images cibles (tous écrans)

        try:
            pygame.init()
            pygame.display.init()
        except pygame.error:
            if not _WAYLAND_AUTO:
                raise
            os.environ["SDL_VIDEODRIVER"] = "x11"   # repli XWayland
            pygame.display.quit()
            pygame.init()
        self.screens = self._create_screens(screens)
        self.aspect = self.screens[0].W / self.screens[0].H
        if self.n_img and np.isnan(self.detail).any():
            # contraste inconnu (base d'une version antérieure) : complété en arrière-plan
            threading.Thread(target=self._fill_details, daemon=True).start()
        self.cursor_hidden = False
        self.last_motion = time.monotonic()
        self.cursor_check = 0.0
        if not self.windowed:
            set_cursor_hidden(True)
            self.cursor_hidden = True

    def _create_screens(self, simulate):
        policy = self.d.get("multi_monitor", "mosaic")
        if self.windowed:
            # aperçu : une fenêtre (ou plusieurs pour simuler le multi-écran)
            n = max(1, int(simulate or 1))
            size = (1280, 720) if n == 1 else (640, 360)
            specs = [(video.Window(f"Mosaic Saver {i + 1}" if n > 1 else "Mosaic Saver", size),
                      "mosaic" if i == 0 or policy == "mosaic" else "black") for i in range(n)]
        else:
            sizes = pygame.display.get_desktop_sizes()
            if policy == "primary":
                sizes = sizes[:1]
            specs = []
            for i, size in enumerate(sizes):
                pos = (POS_DISPLAY | i, POS_DISPLAY | i)
                win = video.Window("Mosaic Saver", size, position=pos, fullscreen_desktop=True)
                specs.append((win, "mosaic" if i == 0 or policy == "mosaic" else "black"))
        n_mosaic = sum(1 for _, mode in specs if mode == "mosaic")
        threads = max(2, int(self.m["loader_threads"]) // max(1, n_mosaic))
        # vsync sur le premier écran seulement : sinon chaque present() attendrait son tour
        return [Screen(self, i, win, mode, vsync=(i == 0 and not self.record), threads=threads)
                for i, (win, mode) in enumerate(specs)]

    def get_detail(self, i):
        """Contraste de l'image i, calculé depuis sa vignette s'il est inconnu."""
        v = self.detail[i]
        if np.isnan(v):
            try:
                v = image_stats(open_rgb(self.thumbs[i]), self.aspect)[1]
            except Exception:
                v = 0.0
            self.detail[i] = v
        return float(v)

    def _fill_details(self):
        for i in np.flatnonzero(np.isnan(self.detail)):
            self.get_detail(int(i))
            time.sleep(0.001)   # priorité au chargement des vignettes affichées

    def busy_targets(self, exclude=None):
        """Images actuellement affichées ou visées sur les autres écrans."""
        out = set()
        for s in self.screens:
            if s is not exclude and s.mode == "mosaic" and hasattr(s, "cur_idx"):
                out.add(s.cur_idx)
                out.add(getattr(s, "target_idx", s.cur_idx))
        return out

    # ------------------------------------------------------------ boucle
    def update_cursor(self, force=False):
        """Plein écran : curseur toujours masqué (réappliqué régulièrement, le système
        pouvant le restaurer). Aperçu : masqué après 2 s d'immobilité de la souris."""
        now = time.monotonic()
        if not self.windowed:
            if force or now - self.cursor_check > 2.0:
                set_cursor_hidden(True)
                self.cursor_check = now
            return
        want_hidden = now - self.last_motion > 2.0
        if want_hidden != self.cursor_hidden:
            set_cursor_hidden(want_hidden)
            self.cursor_hidden = want_hidden

    def handle_events(self):
        for e in pygame.event.get():
            if e.type in (pygame.QUIT, pygame.WINDOWCLOSE):
                return False
            if e.type in (pygame.WINDOWENTER, pygame.WINDOWFOCUSGAINED, pygame.WINDOWSHOWN):
                self.update_cursor(force=True)
            if e.type == pygame.MOUSEMOTION:
                self.last_motion = time.monotonic()
            if e.type == pygame.KEYDOWN:
                if self.windowed:
                    if e.key in (pygame.K_ESCAPE, pygame.K_q):
                        return False
                    if e.key == pygame.K_SPACE:
                        for s in self.screens:
                            if s.mode == "mosaic" and s.phase == HOLD:
                                s.cycle_t0 -= float(self.d["hold_seconds"])
                    continue
                return False
            if self.windowed:
                continue
            if e.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEWHEEL, pygame.FINGERDOWN):
                return False
            if e.type == pygame.MOUSEMOTION and time.monotonic() - self.started > 1.0:
                self.moved += abs(e.rel[0]) + abs(e.rel[1])
                if self.moved > 12:
                    return False
        return True

    def maybe_auto_index(self):
        """Lance en arrière-plan (priorité basse) une mise à jour de l'index s'il est
        vide ou plus ancien que index.auto_hours. Retourne True si lancée."""
        hours = float(self.cfg["index"].get("auto_hours", 0) or 0)
        incomplete = self.n_img and np.isnan(self.detail).any()
        if self.n_img and not incomplete and (hours <= 0 or index_age_hours() < hours):
            return False
        prog, args = C.self_cmd("index", config=self.cfg.get("_path"))
        kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
              "stderr": subprocess.DEVNULL, "cwd": str(C.work_dir()), "env": C.system_env()}
        if sys.platform == "win32":
            kw["creationflags"] = 0x08000000 | 0x00004000  # CREATE_NO_WINDOW | BELOW_NORMAL
        else:
            kw["start_new_session"] = True
            kw["preexec_fn"] = lambda: os.nice(10)
        try:
            subprocess.Popen([prog, *args], **kw)
            return True
        except OSError:
            return False

    def empty_screen(self):
        """Base vide : message sur chaque écran (au lieu d'une erreur invisible)."""
        pygame.font.init()
        keys = ["saver.empty_title", "saver.empty_hint"] + (["saver.indexing"] if self.indexing else [])
        per_screen = []
        for s in self.screens:
            texs = []
            for n, key in enumerate(keys):
                text = i18n.tr(key)
                font, lang = message_font(i18n.language(), max(18, s.H // (18 if n == 0 else 36)), text)
                surf = render_text(font, i18n.tr_in(lang, key), lang)
                texs.append((video.Texture.from_surface(s.ren, surf), surf.get_size()))
            per_screen.append(texs)
        while self.handle_events():
            self.update_cursor()
            for s, texs in zip(self.screens, per_screen):
                s.ren.draw_color = (0, 0, 0, 255)
                s.ren.clear()
                y = s.H // 2 - sum(h for _, (_, h) in texs)
                for tex, (w, h) in texs:
                    tex.draw(dstrect=(int((s.W - w) / 2), int(y), w, h))
                    y += h * 1.6
                s.ren.present()
            if self.record:
                for s in self.screens:
                    pygame.image.save(s.ren.to_surface(), str(self.record / f"empty_s{s.index}.png"))
            if self.duration and time.monotonic() - self.started > self.duration:
                break
            pygame.time.wait(30)
        else:
            self.user_exit()
        pygame.quit()

    def user_exit(self):
        """Sortie demandée par l'utilisateur (clavier, souris…). Linux, plein écran :
        verrouillage de la session si l'option est active. La mosaïque reste affichée
        jusqu'à l'apparition de l'écran de verrouillage : le bureau n'est jamais visible."""
        if (self.windowed or not sys.platform.startswith("linux")
                or not self.cfg.get("daemon", {}).get("lock_on_exit")):
            return
        from .lock import lock_session
        lock_session()

    def run(self):
        fps = float(self.d["fps"])
        budget = 1.0 / fps
        self.started = time.monotonic()
        self.moved = 0
        now = 0.0
        if self.record:
            self.record.mkdir(parents=True, exist_ok=True)
        self.indexing = False if self.record else self.maybe_auto_index()
        if not self.n_img:
            return self.empty_screen()
        mosaics = [s for s in self.screens if s.mode == "mosaic"]
        hold = float(self.d["hold_seconds"])
        for i, s in enumerate(mosaics):
            s.start(now, offset=hold * i / len(mosaics))   # écrans décalés dans le temps

        clock_t = time.monotonic()
        ema = budget
        frame_no = 0
        drew_last = False
        st_t0, st_frames, st_busy = time.monotonic(), 0, 0.0
        while self.handle_events():
            self.update_cursor()
            t = time.monotonic()
            dt = t - clock_t
            clock_t = t
            if self.record:
                now += budget
                # en enregistrement, on attend les chargements pour un rendu fidèle
                deadline = time.monotonic() + 5
                while any(s.pending for s in mosaics) and time.monotonic() < deadline:
                    for s in mosaics:
                        s.pump_loader(1000)
                    time.sleep(0.002)
            else:
                now += dt
                if drew_last:   # la mesure de fluidité ne vaut que pendant l'animation
                    ema = ema * 0.95 + dt * 0.05
                    if self.m["adaptive"] and frame_no > 30:
                        if ema > budget * 1.35:
                            self.eff_tiles = max(30.0, self.eff_tiles * 0.97)
                        elif ema < budget * 1.1:
                            self.eff_tiles = min(float(self.max_tiles), self.eff_tiles * 1.01 + 0.5)
            upload = 1000 if self.record else max(8, 24 // max(1, len(mosaics)))
            drawn = []
            for s in self.screens:
                s.pump_loader(upload)
                if s.frame(now, force=bool(self.record)):
                    drawn.append(s)
            busy = time.monotonic() - t
            for s in drawn:
                s.ren.present()
            drew_last = bool(drawn)
            if drawn:
                st_frames += 1
                st_busy += busy
                # cadence plafonnée à display.fps (la synchro verticale plafonne déjà
                # à la fréquence de l'écran)
                rest = budget - (time.monotonic() - t)
                if rest > 0.002 and not self.record:
                    time.sleep(rest - 0.001)
            else:
                time.sleep(0.04)   # image fixe : on ne redessine pas, on surveille juste les événements
            if self.stats and time.monotonic() - st_t0 >= 5:
                el = time.monotonic() - st_t0
                print(f"[stats] {st_frames / el:5.1f} img/s | calcul {1000 * st_busy / max(1, st_frames):5.1f} ms/img"
                      f" | vignettes dessinées {self.stat_tiles / max(1, st_frames):5.0f}/img"
                      f" | chargées {self.stat_loads / el:5.1f}/s | plafond {self.eff_tiles:4.0f}",
                      file=sys.stderr, flush=True)
                st_t0, st_frames, st_busy = time.monotonic(), 0, 0.0
                self.stat_tiles = self.stat_loads = 0
            if self.record and frame_no % max(1, int(fps / 4)) == 0:
                for s in self.screens:
                    pygame.image.save(s.ren.to_surface(),
                                      str(self.record / f"f{frame_no:05d}_s{s.index}.jpg"))
            frame_no += 1
            if self.duration and now >= self.duration:
                break
        else:
            self.user_exit()
        pygame.quit()
