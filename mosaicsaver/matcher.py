# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Recherche des images de colorimétrie la plus proche (k plus proches voisins en Lab).

Note de conception : la correspondance repose uniquement sur la couleur moyenne de
chaque case et de chaque image. Ne pas la remplacer par des vecteurs de projection
horizontaux/verticaux compressés (DCT…) : c'est précisément ce que revendique le
brevet Apple US 8,159,550 « Presenting images as mosaics », en vigueur jusqu'en 2028."""
import numpy as np

from .colors import srgb_to_lab

try:
    from scipy.spatial import cKDTree
    SCIPY_ERROR = None
except ImportError as e:   # repli bien plus lent : à signaler
    cKDTree = None
    SCIPY_ERROR = e
    import sys
    print(f"scipy indisponible ({e}) : recherche lente par force brute", file=sys.stderr)


class Matcher:
    def __init__(self, rgb):
        self.rgb = np.asarray(rgb, dtype=np.float64)
        self.lab = srgb_to_lab(self.rgb)
        self.n = len(self.lab)
        self.tree = cKDTree(self.lab) if cKDTree is not None and self.n else None

    def query(self, lab_points, k):
        """-> (distances (M,k), indices (M,k)) triés du plus proche au plus lointain."""
        k = max(1, min(k, self.n))
        pts = np.asarray(lab_points, dtype=np.float64).reshape(-1, 3)
        if self.tree is not None:
            d, i = self.tree.query(pts, k=k)
            return d.reshape(-1, k), i.reshape(-1, k)
        # Repli sans scipy : force brute par blocs
        out_d, out_i = [], []
        step = max(1, int(2e7 // max(self.n, 1)))
        for s in range(0, len(pts), step):
            p = pts[s:s + step]
            d2 = ((p[:, None, :] - self.lab[None, :, :]) ** 2).sum(-1)
            idx = np.argpartition(d2, k - 1, axis=1)[:, :k] if k < self.n else \
                np.tile(np.arange(self.n), (len(p), 1))
            dd = np.take_along_axis(d2, idx, 1)
            order = np.argsort(dd, axis=1)
            out_i.append(np.take_along_axis(idx, order, 1))
            out_d.append(np.sqrt(np.take_along_axis(dd, order, 1)))
        return np.concatenate(out_d), np.concatenate(out_i)
