# Mosaic Saver

*[Version française](README.md)*

A screen saver with an infinite photo-mosaic zoom, made from your own photos. A photo is shown, then the zoom moves into it: it becomes pixelated and each "pixel" turns into another of your photos with a matching color. One of them ends up filling the screen, and the journey goes on.

Linux and Windows 10 / 11 · interface in 10 languages · multi-monitor · free for non-commercial use.

![A photo of autumn trees, rebuilt from hundreds of other photos](docs/screenshot-1.jpg)
![Closer: each cell is a photo with a matching color](docs/screenshot-2.jpg)
![The settings window](docs/screenshot-3.png)

## Installation

Python, the libraries and the interface are included: there is nothing else to install. Download the files from the [*Releases*](https://github.com/TerreFroide/mosaicsaver/releases) page.

**Windows 10 / 11**
1. Download `MosaicSaver-Setup-<version>.exe` and double-click it.
2. If Windows shows "Windows protected your PC", click *More info*, then *Run anyway*: the installer is not digitally signed.
3. Follow the installer. No administrator rights are required.

**Linux** (recent distributions: Ubuntu 22.04+, Debian 12+, Fedora, openSUSE, Mint, Arch…)
1. Download `MosaicSaver-<version>-x86_64.AppImage` and put it in a stable place, for example `~/Applications`.
2. Make it executable: right-click → *Properties* → *Permissions* → *Executable* (or `chmod +x MosaicSaver-*.AppImage`).
3. Double-click it.

**On first launch**, an assistant asks for:
- the photo folder (the Pictures folder is suggested);
- the idle delay;
- whether the screen saver should start automatically.

It then analyzes the photos and opens a preview. On Linux, it also adds Mosaic Saver to the applications menu. You can run the assistant again at any time, for example after moving the AppImage, from *Help → Getting started*.

## Usage

The settings window opens from the applications menu or the Start menu. Its tabs are: Images, Display, Mosaic, Colors, Indexing, Startup and About.
- **Help**: hovering over an option shows its explanation in the bottom panel. **F1** opens this guide, the option reference and the license.
- **Preview (F5)**: tries the displayed settings in a window. In the preview, *Space* zooms right away and *Esc* closes it.
- **Index now**: updates the image database right away (see *Database updates* below).
- **Startup**: turns the automatic start on or off.

The larger the photo collection (tens of thousands of photos), the more beautiful the mosaics. Subfolders are included, and JPEG, PNG, WebP, BMP, TIFF, GIF and HEIC files are supported.

### Database updates

There is nothing to do by hand: the database updates itself, and only for what has changed.
- **Automatically**: when the screen saver starts, if the database is older than 24 hours (*Automatic update* option, `index.auto_hours`; 0 = never), it is updated in the background at low priority. New photos appear the next time the screen saver starts.
- **Incrementally**: folders are scanned quickly, then only new or modified photos (different date or size) are analyzed. Deleted photos are removed from the database along with their thumbnails.
- **Index now** runs the same update right away, for example after adding photos.
- **Re-analyze all** is only useful after changing the thumbnail size, or if the database seems damaged. The text under the bar shows the progress and the time remaining.

**Changing screens**: each photo's average color is computed over the part that is visible at the primary screen's aspect ratio (16:9, 16:10…). If this ratio changes, for example with a new monitor, the next update (automatic or *Index now*) detects it and re-analyzes the whole database by itself. A new resolution with the same ratio (1920×1080 → 2560×1440) needs nothing. The ratio can also be fixed with the *Screen aspect ratio* option (`index.aspect`, for example `16:9`) instead of `auto`.

Settings are stored in a text file, `config.toml`, which can be edited by hand:
- Linux: `~/.config/mosaicsaver/`;
- Windows: `%APPDATA%\mosaicsaver\`.

The image database and thumbnails are stored in another folder:
- Linux: `~/.cache/mosaicsaver/`;
- Windows: `%LOCALAPPDATA%\mosaicsaver\`.

## Automatic start

**Windows** manages the screen saver itself. The installer sets Mosaic Saver as the screen saver, and the delay set in Mosaic Saver becomes the Windows delay. The `.scr` accepts the standard `/s`, `/c` and `/p` arguments. The small preview in the Windows settings panel stays black.

**Linux**: a user service starts the screen saver after the idle delay. Mosaic Saver detects inactivity by itself:
- on Wayland, with compositors that support `ext-idle-notify` (KDE Plasma, Sway, Hyprland, niri, COSMIC…);
- on GNOME;
- on X11;
- or, failing that, through `swayidle` if it is installed.

Nothing starts while a video is playing, and the desktop's screen lock and sleep work normally.

**Lock on exit** (Startup tab, off by default): when the mouse moves or a key is pressed, the session is locked and the password is asked by the system's usual lock screen. Mosaic Saver never handles the password itself.
- Linux: the request goes through logind (`loginctl lock-session`), otherwise `org.freedesktop.ScreenSaver` or `xdg-screensaver`. The mosaic stays on screen until the lock screen appears, and the session is also locked if the screen saver stops abnormally.
- Windows: the option sets the Windows "On resume, display logon screen" box.

In both cases, the database is updated in the background at low priority when it is older than `index.auto_hours` hours (24 by default; see *Database updates*).

## How it works

| Step | Principle |
|---|---|
| Indexing | Each photo is summarized by its **mean color** (over the area visible at the screen's aspect ratio) and its **contrast**. A thumbnail is also cached. Analysis runs in parallel and is incremental. |
| Matching | Colors are compared in the CIE L\*a\*b\* space, which is close to human perception. A nearest-neighbor search (k-d tree) finds photos of a similar color. |
| Zoom | The zoom is exponential, so its speed looks constant. It is computed so that the target cell exactly fills the screen at the end, which makes the transition invisible. Rendering is done on the graphics card. |
| Choosing the next image | The target cell is chosen to keep the sequence varied: the next image must have enough contrast and a clearly different color, without going back to recent hues. If the sequence goes round in circles, the zoom heads for a randomly chosen image. |
| Color correction | When no photo has exactly the right color, the closest one is slightly recolored. The image that fills the screen then gently returns to its true colors. |
| Load | Only the cells near the target point show a photo, up to `mosaic.max_tiles`. The limit adapts to the measured smoothness, and nothing is redrawn during pauses. The screen saver runs at low priority. |

**Multiple monitors** (`display.multi_monitor`):
- `mosaic`: an independent mosaic on each screen;
- `black`: secondary screens stay black;
- `primary`: only the primary screen is used.

## Languages

English, Chinese (simplified), Hindi, Spanish, Arabic, French, Bengali, Portuguese, Russian and Urdu. Arabic and Urdu are displayed right to left. The language follows the system's; the **Language** menu can force one. This guide exists in English and French.

Translations other than English and French were produced by AI, and reviews by native speakers are welcome. On Linux, displaying some scripts (Chinese, Hindi, Bengali, Urdu) requires the matching Noto fonts.

## Development

**Running from source** (Linux, Python 3.11+):
```sh
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
./mosaicsaver.sh config     # or index, preview, run, daemon
```
The interface uses PySide6, or the distribution's PyQt6 if PySide6 is unavailable.

**Building the installers**: each `v*` tag pushed to GitHub builds the Windows installer and the AppImage (`.github/workflows/build.yml`), then publishes them in a *Release*. By hand:
- Windows: `windows\build.ps1`, with PyInstaller and Inno Setup 6;
- Linux: `linux/build-appimage.sh`.

`packaging/prepare_release.py` updates the version number everywhere and generates the submission files for winget and AppImageHub (see `packaging/PUBLIER.md`, in French).

**Code layout** (`mosaicsaver/`):

| File | Role |
|---|---|
| `indexer.py`, `db.py`, `imaging.py` | photo analysis and SQLite database |
| `matcher.py`, `colors.py` | color matching and correction |
| `chooser.py` | choosing the next image |
| `saver.py` | display |
| `gui.py`, `options.py` | settings interface |
| `i18n.py`, `locales/` | translations |
| `idle.py` | Linux idle detection |
| `winsaver.py` | Windows integration |
| `config.py` | default settings and paths |
| `__main__.py` | command line |

Matching must remain based on mean colors only: Apple patent US 8,159,550, in force until 2028, covers a method based on projection vectors.

## Inspirations

Photo mosaics and infinite zooms have a long history:
- Leon Harmon and Ken Knowlton, *Studies in Perception I* (1966);
- Robert Silvers, *Photomosaic*® (1990s);
- *The Zoomquilt* (2004);
- the Metapixel and AndreaMosaic generators;
- the Mac OS X 10.5 "Mosaic" screen saver and its re-implementations;
- the Animosaix and MOSAICinfinite Windows screen savers.

Mosaic Saver is an independent implementation that reuses no code or assets from these works. The licenses of the libraries used are listed in `THIRD-PARTY-NOTICES.md`.

## Support

If you enjoy this software, rather than buying me a beer, please donate something to a charity of your choice. ❤

## Privacy

Everything stays on your computer: Mosaic Saver sends nothing over the network. See the [privacy policy](https://github.com/TerreFroide/mosaicsaver/blob/main/PRIVACY.md).

## License

Copyright © 2026 Denis Grenier. Mosaic Saver is distributed under the **PolyForm Noncommercial 1.0.0 license** (`LICENSE` file).
- **Free for any non-commercial use**: personal use, hobby, study, research…
- **Free for charitable organizations**, as well as for educational institutions, public research and health organizations, and government institutions.
- Copying, modifying and redistributing are allowed within the same scope, provided the license and the `Required Notice:` line are kept.
- Any commercial use requires a separate license granted by the author.

Designed by Denis Grenier, developed with the assistance of Claude AI (Anthropic).

The source code is available, but this is not an "open source" license in the OSI sense, since commercial use is restricted.
