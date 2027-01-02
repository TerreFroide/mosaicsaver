# -*- mode: python ; coding: utf-8 -*-
# Mosaic Saver — Copyright (c) 2026 Denis Grenier — licence PolyForm Noncommercial 1.0.0
# PyInstaller : pyinstaller --noconfirm --clean windows/MosaicSaver.spec
# Produit dist/MosaicSaver/ (mode « dossier » : démarrage rapide, indispensable
# pour un économiseur d'écran lancé souvent).
import sys
from pathlib import Path

root = Path(SPECPATH).parent
datas = [(str(root / f), ".") for f in
         ("README.md", "README.en.md", "LICENSE", "PRIVACY.md", "PRIVACY.fr.md", "THIRD-PARTY-NOTICES.md", "icon.png") if (root / f).exists()]

a = Analysis(
    [str(root / "launcher.py")],
    pathex=[str(root)],
    datas=datas,
    hiddenimports=["pi_heif"],
    excludes=["pillow_heif", "PyQt5", "PyQt6", "tkinter", "matplotlib", "IPython", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="MosaicSaver",
    console=False,                      # pas de fenêtre console
    upx=False,                          # UPX corrompt des DLL (scipy, Qt)
    icon=str(root / "icon.ico"),
    version=str(root / "windows" / "version_info.txt") if sys.platform == "win32" else None,
)
coll = COLLECT(exe, a.binaries, a.datas, upx=False, name="MosaicSaver")
