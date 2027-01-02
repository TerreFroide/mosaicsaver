# -*- mode: python ; coding: utf-8 -*-
# Mosaic Saver — Copyright (c) 2026 Denis Grenier — licence PolyForm Noncommercial 1.0.0
# PyInstaller (Linux) : pyinstaller --noconfirm --clean linux/MosaicSaver.spec
# Produit dist/MosaicSaver/, ensuite emballé en AppImage par linux/build-appimage.sh.
import importlib.util
from pathlib import Path

root = Path(SPECPATH).parent
datas = [(str(root / f), ".") for f in
         ("README.md", "README.en.md", "LICENSE", "PRIVACY.md", "PRIVACY.fr.md", "THIRD-PARTY-NOTICES.md", "icon.png") if (root / f).exists()]

# une seule liaison Qt : PySide6 si disponible (construction officielle), sinon PyQt6
qt = "PySide6" if importlib.util.find_spec("PySide6") else "PyQt6"
other = {"PySide6": "PyQt6", "PyQt6": "PySide6"}[qt]

a = Analysis(
    [str(root / "launcher.py")],
    pathex=[str(root)],
    datas=datas,
    hiddenimports=["pi_heif", f"{qt}.QtCore", f"{qt}.QtGui", f"{qt}.QtWidgets"],
    excludes=["pillow_heif", other, "PyQt5", "tkinter", "matplotlib", "IPython", "pytest", "readline",
              f"{qt}.QtWebEngineCore", f"{qt}.QtWebEngineWidgets", f"{qt}.QtQml",
              f"{qt}.QtQuick", f"{qt}.QtMultimedia", f"{qt}.Qt3DCore", f"{qt}.QtPdf"],
    noarchive=False,
)
# Bibliothèques laissées au système (comme la liste d'exclusion d'AppImage) :
# - pile des polices : la fontconfig de la machine de construction (Ubuntu 22.04)
#   ne sait pas lire la configuration des distributions récentes
#   (« Fontconfig error: … invalid attribute 'xsi:nil' »). Qt prend donc celles du système ;
# - module de thème GTK3 de Qt et la pile GTK qu'il entraîne. Qt utilise à la place
#   son style Fusion et le portail XDG pour les dialogues de fichiers ;
# - readline et tinfo : le /bin/sh des distributions récentes (bash 5.3) plante s'il
#   charge la version d'Ubuntu 22.04 (« undefined symbol: rl_full_quoting_desired »).
SYSTEM_LIBS = {
    "libfontconfig.so.1", "libfreetype.so.6", "libexpat.so.1", "libharfbuzz.so.0",
    "libgraphite2.so.3", "libpng16.so.16",
    "libqgtk3.so", "libgtk-3.so.0", "libgdk-3.so.0", "libgdk_pixbuf-2.0.so.0",
    "libpango-1.0.so.0", "libpangocairo-1.0.so.0", "libpangoft2-1.0.so.0",
    "libcairo.so.2", "libcairo-gobject.so.2", "libpixman-1.so.0", "libepoxy.so.0",
    "libatk-1.0.so.0", "libatk-bridge-2.0.so.0", "libatspi.so.0",
    "libreadline.so.8", "libtinfo.so.6",
    "libfribidi.so.0", "libthai.so.0", "libdatrie.so.1",
}
a.binaries = [b for b in a.binaries if Path(b[0]).name not in SYSTEM_LIBS]

pyz = PYZ(a.pure)
# ni strip ni UPX : ils corrompent les bibliothèques des roues manylinux (scipy, numpy…)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="MosaicSaver", console=True,
          strip=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="MosaicSaver")
