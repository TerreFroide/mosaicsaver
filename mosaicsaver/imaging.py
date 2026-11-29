# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Chargement et recadrage d'images (Pillow)."""
import numpy as np
from PIL import Image, ImageFile, ImageOps

Image.MAX_IMAGE_PIXELS = 300_000_000
# photos dont la fin du fichier manque (transfert interrompu…) : lues quand même
ImageFile.LOAD_TRUNCATED_IMAGES = True
# Support HEIC (photos iPhone). pi-heif (décodage seul, bibliothèques LGPL) est
# préféré à pillow-heif, dont les binaires embarquent l'encodeur x265 sous GPL,
# incompatible avec la licence de ce logiciel en cas de redistribution.
try:
    from pi_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    try:
        from pillow_heif import register_heif_opener
        register_heif_opener()
    except ImportError:
        pass


def open_rgb(path, min_size=None):
    """Ouvre une image en RGB, orientation EXIF appliquée. `min_size` permet au
    décodeur JPEG de décoder directement en basse résolution (beaucoup plus rapide)."""
    im = Image.open(path)
    if min_size and im.format == "JPEG":
        im.draft("RGB", min_size)
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (0, 0, 0))
        bg.paste(im, mask=im.getchannel("A"))
        return bg
    return im.convert("RGB")


def cover_box(size, aspect):
    """Rectangle centré de rapport `aspect` (w/h) inscrit dans `size`."""
    w, h = size
    if w / h > aspect:
        cw = h * aspect
        x = (w - cw) / 2
        return (x, 0, x + cw, h)
    ch = w / aspect
    y = (h - ch) / 2
    return (0, y, w, y + ch)


def cover(im, size, resample=Image.LANCZOS):
    """Recadre au format de `size` puis redimensionne (comme un fond d'écran 'remplir')."""
    box = cover_box(im.size, size[0] / size[1])
    return im.resize(size, resample, box=box, reducing_gap=3.0)


def image_stats(im, aspect):
    """-> (moyenne RGB, contraste) de la zone visible à l'écran. Le contraste est
    l'écart-type de la luminance (0 = image uniforme) ; il sert à éviter que
    l'enchaînement des zooms ne converge vers des images ternes."""
    crop = im.crop(tuple(round(v) for v in cover_box(im.size, aspect)))
    arr = np.asarray(crop, dtype=np.float64)
    lum = arr @ np.array([0.299, 0.587, 0.114])
    return arr.reshape(-1, 3).mean(axis=0), float(lum.std())


def mean_rgb(im, aspect):
    """Colorimétrie globale : moyenne RGB de la zone visible à l'écran.
    (C'est exactement la composante continue / DC de la FFT de chaque canal.)"""
    crop = im.crop(tuple(round(v) for v in cover_box(im.size, aspect)))
    return np.asarray(crop, dtype=np.float64).reshape(-1, 3).mean(axis=0)
