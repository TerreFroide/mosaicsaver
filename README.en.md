# Mosaic Saver

*[Version française](README.md)*

A screen saver with an infinite photo-mosaic zoom. It shows a photo and zooms into it. The photo becomes pixelated, and the "pixels" around the target point turn into other photos of similar color. One of them fills the screen at the end of the zoom, and the cycle starts again.

## Installation (the easy way)

Nothing else to install: Python, the libraries and the interface are included.

**Windows 10 / 11**
1. Download `MosaicSaver-Setup-<version>.exe` (the project's [*Releases*](https://github.com/TerreFroide/mosaicsaver/releases) page).
2. Double-click it. If Windows shows "Windows protected your PC", click *More info* then *Run anyway*: the installer is not digitally signed yet.
3. Follow the installer (no administrator rights needed). At the end, the getting-started assistant opens.

**Linux** (any recent distribution: Ubuntu 22.04+, Debian 12+, Fedora, openSUSE, Mint, Arch…)
1. Download `MosaicSaver-<version>-x86_64.AppImage`.
2. Make it executable: right-click → *Properties* → *Permissions* → check *Executable* (or `chmod +x MosaicSaver-*.AppImage`).
3. Double-click it: the getting-started assistant opens.

Keep the AppImage file in a stable place (for example `~/Applications`): the menu entry and the automatic start point to it. If you move it, run the assistant again (*Help → Getting started*).

**The getting-started assistant** (on first launch, then in the *Help* menu) only asks for:
- the photo folder (the user's Pictures folder is suggested);
- the idle delay;
- whether to start the screen saver automatically (on Linux it also adds Mosaic Saver to the applications menu).

It then analyzes the photos and opens a preview. That's all.

## Installation from source (Linux, advanced users)

Python 3.11 or later is required. From the project folder:
```sh
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
```
If PySide6 does not work on your distribution (missing system library), the interface automatically uses the distribution's PyQt6 package when installed (`python3-pyqt6`, `python313-PyQt6`…).

## Quick start (Linux)

```sh
./mosaicsaver.sh config      # graphical settings (see below)
./mosaicsaver.sh index       # analyze images (incremental: only new ones are processed)
./mosaicsaver.sh preview     # preview in a window (Space = zoom now, Esc = quit)
./mosaicsaver.sh run         # full screen, exits on any mouse movement / key press
```

## Settings window

`./mosaicsaver.sh config` opens a window with tabs: Images, Display, Mosaic, Colors, Indexing, Startup and About.
- **Help**: hover over an option (or give it keyboard focus) to see its explanation in the bottom panel. **F1** opens this guide, the reference of all options and the license.
- **Preview (F5)**: tries the settings shown in a window, even if they are not saved.
- **Index now / Re-analyze all**: updates the image database, with a progress bar.
- **Startup**: a checkbox installs or removes the automatic start service.
- **Tools → Add to the applications menu**: adds a shortcut to the desktop's applications menu.

The `config.toml` file can still be edited by hand; `./mosaicsaver.sh config --path` prints its location. The interface uses PySide6 when installed, otherwise the PyQt6 provided by the distribution.

## Languages

The interface, help, screen saver messages and command line are translated into the 10 most spoken languages in the world: English, Chinese (Simplified), Hindi, Spanish, Arabic, French, Bengali, Portuguese, Russian and Urdu. The language follows the system, with English as the fallback. The **Language** menu in the settings can force one (`language` key: `"auto"`, `"en"`, `"zh"`, `"hi"`, `"es"`, `"ar"`, `"fr"`, `"bn"`, `"pt"`, `"ru"` or `"ur"`).
- Arabic and Urdu are displayed right to left.
- If no installed font covers a script, the screen saver's on-screen message falls back to English. Windows ships all the needed fonts; on Linux, install the Noto fonts (e.g. `google-noto-sans-sc-fonts` for Chinese).
- Translations other than French and English were produced by AI; a review by native speakers is recommended before distribution.
- This help guide exists in French and English; other languages show the English version.

To add a language: copy `mosaicsaver/locales/en.py` to `mosaicsaver/locales/<code>.py`, translate the texts, then add it to `CATALOGS` in `mosaicsaver/i18n.py`.

## Automatic start (Linux)

On Linux, Mosaic Saver detects inactivity by itself, with nothing to install:
- Wayland sessions whose compositor supports the standard `ext-idle-notify` protocol (KDE Plasma, Sway, Hyprland, niri, COSMIC…);
- GNOME, through its D-Bus interface;
- X11 sessions (MIT-SCREEN-SAVER extension);
- as a last resort, `swayidle` if it is installed.

Just check the box in the *Startup* tab (or in the assistant): a systemd user service is created and enabled.

To do the same manually, from the project folder:
```sh
sed "s|@INSTALL_DIR@|$PWD|g" mosaicsaver.service > ~/.config/systemd/user/mosaicsaver.service
systemctl --user enable --now mosaicsaver
```

The daemon updates the index each time it starts, then starts the screen saver after `daemon.idle_minutes` minutes of inactivity. Inhibitors are honored, so nothing starts while a video is playing. The desktop's screen lock and sleep keep working normally. `python -m mosaicsaver.idle` shows which detection method is used.

## How it works

| Step | Details |
|---|---|
| Indexing (`indexer.py`) | Folders are scanned in parallel on all cores. For each image, its **overall color** is computed: the mean RGB of the area visible at the screen's aspect ratio. This is exactly the DC component of each channel's FFT, without the cost of the FFT. A thumbnail is cached too. Everything is stored in an SQLite database. |
| Matching (`matcher.py`) | Colors are compared in CIE L\*a\*b\*, where distance matches the difference perceived by the eye. The k-nearest-neighbor search uses a KD-tree (scipy). Without scipy, a brute-force search takes over. |
| Zoom (`saver.py`) | The zoom is exponential, so its perceived speed is constant. Its fixed point is computed so that the target cell exactly fills the screen at the end. The image then goes full screen with no visible seam. Rendering runs on the GPU (SDL2), and images load in the background. |

### Multiple screens
The `display.multi_monitor` option (*Display* tab) sets the behavior with several screens:
- `mosaic` (default): every screen has its own mosaic. Screens are offset in time and never show the same image at the same moment.
- `black`: the mosaic stays on the primary screen and the other screens are black.
- `primary`: only the primary screen is used; the others are left untouched.

The adaptive mechanism accounts for the total load. To test without several screens: `./mosaicsaver.sh run --window --screens 3`.

### Load limiting (modest machines)
- `mosaic.max_tiles` sets the maximum number of images shown at once. They are always the cells closest to the target point; the others stay plain pixels.
- `mosaic.adaptive = true` measures smoothness continuously. If frames are dropped, the limit goes down, then back up when the machine keeps up.
- Thumbnails are sent to the GPU in small batches to avoid stutter.

### Keeping the zoom from getting stuck
When zooming in, the next image must match the color of the targeted cell. Simply picking the best-matching cell makes the sequence converge toward the most frequent colors and the most uniform images (white sky, walls, haze…), where it then stays stuck. A simulation of 300 zooms over a collection with 32% dull images picked 97% dull images with the old method, versus 0% with the current one (`chooser.py`):
- **minimum contrast** (`mosaic.min_contrast`, 10 by default): a nearly uniform image (overexposed, sky, haze…) is never chosen as the next image. It can still be used as a tile in the mosaic. Contrast is measured during indexing; when unknown, it is computed on the fly;
- **minimum color change** (`mosaic.min_color_jump`, 20 ΔE by default) between an image and the next one, and no return toward the colors of the last 4 targets;
- **preference for contrasted images** (`mosaic.prefer_detail`): each image's contrast is measured during indexing. This is the main lever: at 0, the convergence comes back;
- to escape a uniform image, the target image may deviate slightly from the cell's color. Color correction hides the difference during the transition (5 ΔE on average in the simulation).

- **escape when stuck** (`mosaic.escape_stuck`): if the current image is too uniform, or the last 3 images share the same hue, the zoom heads for a randomly picked contrasted image. Color correction smooths the transition.

Each constraint is relaxed step by step when no cell satisfies it (small collections).

### Few images / poor matches
- Each cell always gets the closest image, even if the difference is large.
- If the difference exceeds `color.tolerance` (ΔE), the image is recolored toward the cell's color. Only the excess difference is corrected, with strength `color.correction`.
- The target image keeps this correction when it fills the screen, so the transition stays invisible. It then smoothly returns to its true colors (`color.fade_seconds`).
- Two neighboring cells never show the same image, and the target image is never one seen recently.

## Windows 10 / 11 version

Windows handles inactivity itself, so the screen saver only needs to be installed; no daemon is required.

**Building the installers**

*Automatically (recommended)*: the repository contains `.github/workflows/build.yml`. On GitHub, each `v*` tag (`git tag v0.1.0 && git push --tags`) builds the Windows installer and the Linux AppImage, then publishes them in a *Release*. No Windows PC is needed.

*By hand, on Windows*:
1. Install Python 3.11 or later (`winget install Python.Python.3.13`) and, for the installer, Inno Setup 6 (`winget install JRSoftware.InnoSetup`).
2. Copy the project folder to the PC, then run in PowerShell:
   ```powershell
   powershell -ExecutionPolicy Bypass -File windows\build.ps1
   ```
3. The script produces `dist\MosaicSaver\` (containing `MosaicSaver.exe` and `MosaicSaver.scr`) and `dist\MosaicSaver-Setup-0.1.0.exe`.

**Install**: run `MosaicSaver-Setup-0.1.0.exe`. No administrator rights are needed: it installs into `%LOCALAPPDATA%\Programs\MosaicSaver`. The installer, in English or French:
- registers Mosaic Saver as the screen saver (checked by default);
- adds "Mosaic Saver" (settings) to the Start menu;
- opens the settings at the end so you can pick your image folders.

Uninstalling removes the screen saver if it was active.

**How it behaves on Windows**
- The `.scr` understands the standard arguments: `/s` (full screen), `/c` (settings, also opened with no argument) and `/p` (small preview in the Windows dialog, ignored).
- The idle delay in the *Startup* tab is applied to the Windows screen saver timeout. The *Set as screen saver* and *Windows screen saver settings…* buttons are in the same tab.
- The database is updated automatically in the background, at low priority, when the screen saver starts and the index is older than `index.auto_hours` hours. If the database is empty, a message is shown on screen and the analysis starts.
- Settings live in `%APPDATA%\mosaicsaver\config.toml`, the cache in `%LOCALAPPDATA%\mosaicsaver\`.
- Display honors Windows scaling (125 %, 150 %…), so it renders at native resolution.

Current limitation: the small preview in the Windows dialog stays black.

## macOS
A small `.saver` bundle in Swift (ScreenSaverView) that launches this program will be needed. The rest of the code (paths, language, interface) already handles macOS.

## Inspirations and prior art

Photo mosaics and infinite zooms have a long history:
- **Leon Harmon & Ken Knowlton** (Bell Labs), *Studies in Perception I* (1966), one of the first pictures made of pictures.
- **Robert Silvers**, *Photomosaic*® (1995–1997).
- **Nikolaus Baumgarten**, *The Zoomquilt* (2004), a collaborative hand-drawn infinite zoom.
- **Metapixel** (Mark Probst, GPL) and **AndreaMosaic** (Andrea Denzler), photo mosaic generators.
- **Apple**, the "Mosaic" screen saver of Mac OS X 10.5 Leopard (2007–2012), the closest to Mosaic Saver. It has since been reimplemented by *mosaic-screensaver-revived* (MIT) and *MarAlons0/photomosaic*.
- **Animosaix** and **MOSAICinfinite**, Windows screen savers of the same kind.

Mosaic Saver is an independent implementation. It reuses no code, images or assets from these works. The list is also shown in the *About* tab.

### Licenses, patents and trademarks (checked November 2026, not legal advice)
- **Copyright**: no third-party code was copied, and an idea or visual principle cannot be protected by copyright. There is no conflict with the licenses of the projects above.
- **Silvers patent US 6,137,498** (photo mosaic composition): expired on 2017-10-27.
- **Apple patent US 8,159,550** "Presenting images as mosaics": in force until 2028 (indicative date from Google Patents). Its three independent claims (1, 32, 35) all require scoring tiles with **compressed horizontal/vertical projection vectors**. Mosaic Saver only compares **average colors** (Lab space, nearest-neighbor search), so it does not practice those claims. This difference must be kept: a note in `matcher.py` says so.
- **"Photomosaic" trademark**: registered in the US (Reg. No. 2,750,625). The software does not use that name; English texts say "photo mosaic".
- **Libraries**: `pillow-heif` was dropped because its binaries contain the x265 encoder (GPL), which is incompatible with the noncommercial license. It is replaced by `pi-heif`. See `THIRD-PARTY-NOTICES.md`.

## Support

If you enjoy this software, rather than buying me a beer, please donate something to a charity of your choice. ❤

## License

Copyright © 2026 Denis Grenier & Claude AI (Anthropic). Released under the **PolyForm Noncommercial License 1.0.0** (see `LICENSE`):
- **free for any noncommercial purpose**: personal use, hobby, study, research, testing…;
- **free for any charitable organization**, and for educational institutions, public research, public health or safety and environmental protection organizations and government institutions, whatever their funding;
- copying, modifying and redistributing are allowed within these same limits, provided the license text and the `Required Notice:` line are kept;
- **any commercial use requires a separate license** from the authors.

The source code remains open and available. However, this is not an "open source" license as defined by the Open Source Initiative, since commercial use is restricted.

## Files
`mosaicsaver/` contains `config.py`, `colors.py`, `imaging.py`, `db.py`, `indexer.py`, `matcher.py`, `chooser.py`, `saver.py`, `options.py` (option structure), `i18n.py` and `locales/` (translations, 10 languages), `gui.py` (interface), `winsaver.py` (Windows integration) and `__main__.py` (command line). `idle.py` detects inactivity on Linux. `launcher.py`, `windows/` (PyInstaller, Inno Setup), `linux/` (AppImage, AppStream metadata) and `.github/workflows/` (automatic builds) are used to make the installers; `packaging/` holds the versioning tool and the publishing guide (`packaging/PUBLIER.md`, in French: GitHub, winget, AppImageHub). The project also contains `mosaicsaver.sh` (the launcher, which uses `.venv`), `mosaicsaver.service` (the systemd user service), `mosaicsaver-config.desktop` (the menu entry), `icon.png` / `icon.ico`, `requirements.txt`, `LICENSE` and `THIRD-PARTY-NOTICES.md`.
