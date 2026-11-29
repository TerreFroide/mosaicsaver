# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Conversions de couleur (sRGB -> CIE L*a*b*) et correction colorimétrique."""
import numpy as np

_M = np.array([[0.4124564, 0.3575761, 0.1804375],
               [0.2126729, 0.7151522, 0.0721750],
               [0.0193339, 0.1191920, 0.9503041]])
_WHITE = np.array([0.95047, 1.0, 1.08883])


def srgb_to_lab(rgb):
    """rgb: tableau (..., 3) en 0..255 -> Lab (..., 3). La distance euclidienne
    en Lab (ΔE76) approxime la différence perçue par l'œil."""
    c = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = (lin @ _M.T) / _WHITE
    eps, k = 216 / 24389, 24389 / 27
    f = np.where(xyz > eps, np.cbrt(xyz), (k * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16,
                     500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], axis=-1)


def correct_towards(arr, target_rgb, strength, tolerance):
    """Décale la colorimétrie moyenne de `arr` (H,W,3 uint8) vers `target_rgb`.
    Seul l'écart au-delà de `tolerance` (ΔE) est corrigé, multiplié par
    `strength` (0..1). Retourne None si aucune correction n'est nécessaire."""
    target = np.asarray(target_rgb, dtype=np.float32)
    mean = arr.reshape(-1, 3).mean(axis=0)
    de = float(np.linalg.norm(srgb_to_lab(mean) - srgb_to_lab(target)))
    if de <= tolerance or strength <= 0:
        return None
    f = strength * (1.0 - tolerance / de)
    out = arr.astype(np.float32) + (target - mean) * f
    return np.clip(out, 0, 255).astype(np.uint8)
