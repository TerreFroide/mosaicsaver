#!/bin/sh
# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic) — licence PolyForm Noncommercial 1.0.0
# Construit dist/MosaicSaver-<version>-x86_64.AppImage (un seul fichier, sans installation).
# Pour une compatibilité maximale, construire sur une distribution ancienne
# (ex. Ubuntu 22.04, comme le fait .github/workflows/build.yml) : l'AppImage
# fonctionne ensuite sur toutes les distributions plus récentes.
# Usage : sh linux/build-appimage.sh            (depuis la racine du projet)
#   PYTHON=python3.12 sh linux/build-appimage.sh  pour choisir l'interpréteur
#   QT=system sh linux/build-appimage.sh          pour utiliser le PyQt6 de la distribution
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY="${PYTHON:-python3}"
VENV="$ROOT/.venv-build"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"$/\1/p' mosaicsaver/__init__.py)"
ARCH="$(uname -m)"

if [ ! -x "$VENV/bin/python" ]; then
    if [ "${QT:-}" = system ]; then $PY -m venv --system-site-packages "$VENV"; else $PY -m venv "$VENV"; fi
fi
"$VENV/bin/python" -m pip install -q --upgrade pip
"$VENV/bin/python" -m pip install -q -r linux/requirements.txt
[ "${QT:-}" = system ] || "$VENV/bin/python" -m pip install -q "PySide6-Essentials>=6.6"

echo "== PyInstaller"
"$VENV/bin/python" -m PyInstaller --noconfirm --clean --distpath build/linux-dist \
    --workpath build/linux-work linux/MosaicSaver.spec

echo "== AppDir"
APPDIR="build/AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/lib"
cp -a build/linux-dist/MosaicSaver "$APPDIR/usr/lib/mosaicsaver"
cp icon.png "$APPDIR/mosaicsaver.png"
cat > "$APPDIR/AppRun" <<'RUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/lib/mosaicsaver/MosaicSaver" "$@"
RUN
chmod +x "$APPDIR/AppRun"
# identifiant AppStream (nom inversé, en minuscules) : nomme le .desktop et la fiche
APP_ID="io.github.terrefroide.mosaicsaver"
mkdir -p "$APPDIR/usr/share/applications"
cat > "$APPDIR/usr/share/applications/$APP_ID.desktop" <<'DESK'
[Desktop Entry]
Type=Application
Name=Mosaic Saver
Comment=Photo mosaic screen saver
Comment[fr]=Économiseur d'écran photomosaïque
Exec=MosaicSaver config
Icon=mosaicsaver
Categories=Settings;DesktopSettings;Graphics;
Terminal=false
DESK
ln -s "usr/share/applications/$APP_ID.desktop" "$APPDIR/$APP_ID.desktop"

# fiche AppStream (GITHUB_REPOSITORY est fourni par GitHub Actions)
mkdir -p "$APPDIR/usr/share/metainfo"
sed "s|@GITHUB_REPO@|${GITHUB_REPOSITORY:-@GITHUB_REPO@}|g" linux/mosaicsaver.metainfo.xml \
    > "$APPDIR/usr/share/metainfo/$APP_ID.appdata.xml"

echo "== appimagetool"
TOOL="$ROOT/build/tools/appimagetool-$ARCH.AppImage"
if [ ! -x "$TOOL" ]; then
    mkdir -p "$ROOT/build/tools"
    curl -fL -o "$TOOL" \
        "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-$ARCH.AppImage"
    chmod +x "$TOOL"
fi
# runtime fourni explicitement (sinon appimagetool le télécharge lui-même et peut rester bloqué)
RUNTIME="$ROOT/build/tools/runtime-$ARCH"
[ -s "$RUNTIME" ] || curl -fL -o "$RUNTIME" \
    "https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-$ARCH"
mkdir -p dist
OUT="dist/MosaicSaver-$VERSION-$ARCH.AppImage"
# --appimage-extract-and-run : fonctionne aussi sans FUSE (conteneurs de CI)
ARCH="$ARCH" "$TOOL" --appimage-extract-and-run --no-appstream --runtime-file "$RUNTIME" "$APPDIR" "$OUT" </dev/null
echo "== OK : $OUT"
