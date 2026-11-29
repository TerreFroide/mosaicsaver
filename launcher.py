# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Point d'entrée pour l'exécutable empaqueté (PyInstaller)."""
import multiprocessing

from mosaicsaver.__main__ import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
