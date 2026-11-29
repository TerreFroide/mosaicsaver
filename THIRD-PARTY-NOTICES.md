# Third-party components / Composants tiers

Mosaic Saver uses the following libraries. In the Windows build they are shipped
as separate, replaceable files (PyInstaller "one-folder" mode), as required by the
LGPL. Their own license texts are included with each package (`*.dist-info`).
Mosaic Saver utilise les bibliothèques suivantes ; dans la version Windows elles
sont livrées sous forme de fichiers séparés et remplaçables, comme l'exige la LGPL.

| Component | License | Source |
|---|---|---|
| Python | PSF License | https://www.python.org |
| pygame-ce | LGPL-2.1 | https://github.com/pygame-community/pygame-ce |
| SDL2, SDL_ttf, SDL_image | zlib | https://libsdl.org |
| Pillow | MIT-CMU (HPND) | https://python-pillow.org |
| NumPy | BSD-3-Clause | https://numpy.org |
| SciPy | BSD-3-Clause | https://scipy.org |
| PySide6 / Qt 6 | LGPL-3.0 | https://www.qt.io/qt-for-python |
| pi-heif (libheif, libde265) | BSD-3-Clause / LGPL-3.0 | https://github.com/bigcat88/pillow_heif |

`pillow-heif` is deliberately **not** used in distributed builds: its binary wheels
include the x265 encoder (GPL-2.0), which is incompatible with this software's
noncommercial license. `pi-heif` (decode only, no x265) is used instead.
PyQt6 (GPL) may be used on Linux when already installed by the user's
distribution, but it is never redistributed with Mosaic Saver.
