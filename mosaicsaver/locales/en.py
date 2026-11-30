# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# PolyForm Noncommercial 1.0.0 License — see the LICENSE file.
"""English (also the fallback language). Copy this file to add a new language."""

STRINGS = {
    "lang.name": "English",
    "lang.auto": "Automatic (system language)",

    # --- Tabs
    "tab.images.title": "Images",
    "tab.images.desc": "Image folders to use",
    "tab.display.title": "Display",
    "tab.display.desc": "Zoom timing and appearance",
    "tab.mosaic.title": "Mosaic",
    "tab.mosaic.desc": "Image selection and load limiting",
    "tab.color.title": "Colors",
    "tab.color.desc": "Color approximation and correction",
    "tab.index.title": "Indexing",
    "tab.index.desc": "Image analysis",
    "tab.startup.title": "Startup",
    "tab.startup.desc": "Automatic start after inactivity",
    "tab.about": "About",

    # --- Units
    "unit.s": "s", "unit.px": "px", "unit.cells": "cells", "unit.fps": "fps",
    "unit.min": "min", "unit.h": "h",

    # --- Options
    "opt.directories.label": "Folders",
    "opt.directories.help": (
        "Folders searched for images. Every image found is analyzed and stored in the "
        "database. The more images, the richer and more faithful the mosaic (ideally "
        "several hundred or thousand).<br>After a change, remember to click "
        "<b>Index now</b>."),
    "opt.recursive.label": "Include subfolders",
    "opt.recursive.help": (
        "When checked, subfolders are searched too (hidden folders, whose name starts "
        "with a dot, are skipped)."),
    "opt.extensions.label": "Accepted extensions",
    "opt.extensions.help": (
        "File types treated as images, separated by commas. HEIC (iPhone) requires the "
        "optional <i>pillow-heif</i> package."),
    "opt.display.hold_seconds.label": "Display time",
    "opt.display.hold_seconds.help": (
        "How long each image stays still on screen before the zoom starts."),
    "opt.display.zoom_seconds.label": "Zoom duration",
    "opt.display.zoom_seconds.help": (
        "Duration of the full zoom, from the whole image until the target cell fills "
        "the screen. The zoom is exponential, so its speed looks constant."),
    "opt.display.grid_size.label": "Mosaic size",
    "opt.display.grid_size.help": (
        "Number of mosaic \"pixels\" per side (each cell has the screen's aspect ratio). "
        "Higher values give a longer, more detailed zoom but need more computing power."),
    "opt.display.fps.label": "Frames per second",
    "opt.display.fps.help": (
        "Target frame rate. Also the reference for the adaptive mechanism: if this rate "
        "can't be sustained, fewer images are shown at once."),
    "opt.display.multi_monitor.label": 'Multiple screens',
    "opt.display.multi_monitor.help": 'Behavior with several monitors. <b>One mosaic per screen</b>: each screen has its own animation, offset in time (more computing). <b>Secondary screens black</b>: the mosaic on the primary screen, the others black. <b>Primary screen only</b>: other screens are left untouched.',
    "opt.display.multi_monitor.mosaic": 'One mosaic per screen',
    "opt.display.multi_monitor.black": 'Secondary screens black',
    "opt.display.multi_monitor.primary": 'Primary screen only',
    "opt.display.pixel_visible.label": "Pixels appear at",
    "opt.display.pixel_visible.help": (
        "On-screen height (in pixels) of a mosaic cell at which the image becomes "
        "clearly pixelated."),
    "opt.display.tiles_start.label": "Images start appearing at",
    "opt.display.tiles_start.help": (
        "Cell height at which images start replacing the pixels (fade-in). Must be lower "
        "than the end value."),
    "opt.display.tiles_full.label": "Images fully visible at",
    "opt.display.tiles_full.help": (
        "Cell height at which images have completely replaced the pixels."),
    "opt.mosaic.max_tiles.label": "Simultaneous images (max)",
    "opt.mosaic.max_tiles.help": (
        "Maximum number of images shown at once in place of pixels. They are always the "
        "cells closest to the zoom point; the others stay plain pixels. Lower it on a "
        "modest machine (e.g. 150), raise it with a good graphics card."),
    "opt.mosaic.adaptive.label": "Automatic adjustment",
    "opt.mosaic.adaptive.help": (
        "Continuously measures smoothness: if frames are dropped, the number of "
        "simultaneous images goes down automatically, then back up to the maximum when "
        "the machine keeps up."),
    "opt.mosaic.tile_resolution.label": "Thumbnail resolution",
    "opt.mosaic.tile_resolution.help": (
        "Width in pixels of the thumbnails loaded into graphics memory. Higher = sharper "
        "while zooming but more memory. Cannot exceed the index thumbnail size."),
    "opt.mosaic.candidates.label": "Variety",
    "opt.mosaic.candidates.help": (
        "For each cell, an image is picked at random among the N closest-colored images "
        "(favoring the best ones). 1 = always the best match (more faithful, more "
        "repetitive)."),
    "opt.mosaic.recent_exclusion.label": "Anti-repetition",
    "opt.mosaic.recent_exclusion.help": (
        "The image being zoomed into will not be one of the last N images already shown "
        "full screen."),
    "opt.mosaic.min_color_jump.label": 'Minimum color change',
    "opt.mosaic.min_color_jump.help": 'Minimum color difference (ΔE) between the image on screen and the next one. Keeps the zoom sequence from getting stuck in one hue (for example images growing whiter and whiter). 0 = no constraint.',
    "opt.mosaic.prefer_detail.label": 'Preference for contrasted images',
    "opt.mosaic.prefer_detail.help": 'Favors contrasted images over nearly uniform ones (sky, wall, haze…) as the next image; zooming in tends to converge toward those. 0 = no preference, 1 = strong preference.',
    "opt.mosaic.min_contrast.label": 'Minimum contrast',
    "opt.mosaic.min_contrast.help": 'Contrast (standard deviation of luminance, 0 to ~80) below which an image is never chosen as the next image: nearly uniform, overexposed or blurry images… They can still be used as small mosaic tiles. Guide: 5 = nearly uniform, 20 = low-contrast photo, 50 = high contrast.',
    "opt.mosaic.escape_stuck.label": 'Escape when stuck',
    "opt.mosaic.escape_stuck.help": 'If the sequence gets stuck (image too uniform, or several images in a row of the same hue), the zoom heads for a randomly picked contrasted image. Color correction smooths the transition, then the image gets its true colors back.',
    "opt.mosaic.loader_threads.label": "Loading threads",
    "opt.mosaic.loader_threads.help": "Number of threads decoding images in the background.",
    "opt.color.tolerance.label": "Tolerance (ΔE)",
    "opt.color.tolerance.help": (
        "Color difference accepted without retouching, measured in ΔE (CIE Lab space: "
        "≈ 2 barely noticeable, ≈ 10 clearly visible). If the best available image is "
        "further than this from the cell's color, it gets recolored."),
    "opt.color.correction.label": "Correction strength",
    "opt.color.correction.help": (
        "0 = never recolor (accept the approximation), 1 = fully correct the difference "
        "beyond the tolerance. Mostly useful when the database holds few images."),
    "opt.color.fade_seconds.label": "Return to original colors",
    "opt.color.fade_seconds.help": (
        "A recolored image that reaches full screen gradually gets its true colors back "
        "over this time."),
    "opt.index.workers.label": "Parallel processes",
    "opt.index.workers.help": "Number of CPU cores used to analyze images. 0 = all.",
    "opt.index.aspect.label": "Screen aspect ratio",
    "opt.index.aspect.help": (
        "Aspect ratio used to compute the color of the visible part of each image. "
        "\"auto\" detects it. Changing it triggers a full re-analysis."),
    "opt.index.thumb_size.label": "Cached thumbnail size",
    "opt.index.thumb_size.help": (
        "Longest side of the thumbnails stored on disk. A change only applies to "
        "re-analyzed images (use \"Re-analyze all\")."),
    "opt.index.auto_hours.label": "Automatic update",
    "opt.index.auto_hours.help": (
        "When the screen saver starts and the database is older than N hours, it is "
        "updated in the background at low priority (new photos show up from the next "
        "start). 0 = never."),
    "opt.daemon.idle_minutes.label": "Idle delay",
    'opt.daemon.idle_minutes.help': 'Time without keyboard/mouse activity before the screen saver starts. Linux: detected by Mosaic Saver itself. Windows: applied to the Windows screen saver timeout when Mosaic Saver is the active screen saver.',
    "opt.daemon.lock_on_exit.label": "Lock on exit",
    "opt.daemon.lock_on_exit.help": 'When the screen saver ends (mouse, keyboard), the session is locked: the password is asked by the system\'s usual lock screen. Linux: the mosaic stays on screen until the lock screen appears. Windows: sets the "On resume, display logon screen" box.',

    # --- Interface
    "gui.title": "{app} — Settings",
    "gui.file_status": "File: {path}",
    "btn.preview": "Preview",
    "tip.preview": ("Runs the screen saver in a window with the settings shown (even if "
                    "unsaved). Esc to close. (F5)"),
    "btn.defaults": "Defaults",
    "btn.revert": "Discard changes",
    "btn.save": "Save",
    "menu.file": "&File",
    "act.save": "&Save",
    "act.open_config": "Open the configuration file",
    "act.open_cache": "Open the cache folder",
    "act.quit": "&Quit",
    "menu.tools": "&Tools",
    "act.preview": "&Preview",
    "act.fullscreen": "Run &full screen",
    "act.index": "&Index now",
    "act.reindex": "&Re-analyze all",
    "act.desktop_entry": "Add to the applications menu",
    "menu.language": "&Language",
    "menu.help": "&Help",
    "act.help": "&Help",
    "act.options_ref": "&Options reference",
    "act.license": "&License",
    "act.about": "&About",
    "dirs.add": "Add…",
    "dirs.remove": "Remove",
    "dirs.choose": "Choose an image folder",
    "box.db": "Image database",
    "btn.index": "Index now",
    "tip.index": ("Analyzes new or modified images and removes those that disappeared "
                  "(the settings shown are saved first)."),
    "btn.reindex": "Re-analyze all",
    "tip.reindex": ("Recomputes every image (after changing the screen aspect ratio or "
                    "thumbnail size)."),
    "db.status": "<b>{n}</b> image(s) in the database — last update: {when}",
    "fmt.datetime": "%Y-%m-%d %H:%M",
    "db.never": "never",
    "box.autostart": "Automatic start",
    "auto.check": "Start the screen saver automatically after the idle delay (at every login)",
    'auto.linux_info': 'Mosaic Saver detects inactivity by itself (Wayland: KDE, Sway, Hyprland…; GNOME; X11) and starts with your session through a systemd user service. Status: <b>{state}</b>.',
    "auto.state_active": "enabled and running",
    "auto.state_stopped": "enabled but stopped",
    "auto.state_disabled": "disabled",
    'auto.no_swayidle': "<span style='color:#c00'>Inactivity cannot be detected in this session.</span> Installing swayidle may help: <code>{cmd}</code>.",
    "win.info": ("Windows starts the screen saver itself after the idle delay "
                 "(<i>Settings → Personalization → Lock screen → Screen saver</i>)."),
    "win.set_saver": "Set as screen saver",
    "win.open_settings": "Windows screen saver settings…",
    "win.state_active": "<b style='color:green'>Mosaic Saver is the active screen saver.</b>",
    "win.state_inactive": "Mosaic Saver is not the active screen saver.",
    "win.not_installed": ("Not an installed version: use the installer to register it as a "
                          "Windows screen saver."),
    "help.title": "Help — {app}",
    "help.guide": "User guide",
    "help.options": "Options reference",
    "help.license": "License",
    "help.ref_title": "Options reference",
    "help.hover_hint": 'Hover over an option to see its help here. F1: full help.',
    "about.title": "About {app}",
    "about.desc": ("An infinite-zoom photo mosaic screen saver: a photo becomes pixelated as "
                   "the zoom goes on, its pixels turn into other photos of matching color, "
                   "and one of them becomes the next image."),
    "about.license": 'Source-available software released under the <b>PolyForm Noncommercial License 1.0.0</b>: free to use, copy, modify and redistribute for any noncommercial purpose (personal use, hobby, study, research…) and for any charitable organization, educational institution, public research, public health or safety, environmental protection organization or government institution, whatever its funding. Any commercial use requires the authors\' permission. Provided "as is", without warranty.',
    "about.credits": "Designed by Denis Grenier, developed with Claude AI (Anthropic).",
    "about.components": 'Components: pygame-ce / SDL2 (LGPL / zlib), Pillow (HPND), NumPy and SciPy (BSD), Qt 6 through PySide6 (LGPL), or PyQt6 (GPL) when already installed on the system.',
    "err.invalid_title": "Invalid settings",
    "err.tiles_order": ("\"Images start appearing at\" must be lower than \"Images fully "
                        "visible at\"."),
    "err.aspect": "Invalid aspect ratio: \"{a}\" (example: 16:9).",
    "err.no_ext": "No file extension is accepted.",
    "err.save_failed": "Could not save:\n{e}",
    "info.no_dirs": "No image folder is set: the screen saver will have nothing to show.",
    "msg.saved": "Saved to {path}",
    "msg.preview_failed": "Could not start the preview.",
    "msg.index_done": "Indexing finished",
    "msg.index_error": "Indexing failed (see the log)",
    "msg.systemctl_failed": "systemctl failed:\n{out}",
    "msg.desktop_added": "\"Mosaic Saver\" was added to the applications menu.\n({path})",
    "q.reindex_dirs": "The folders changed. Update the image database now?",
    "q.defaults": ("Reset all options to their default values? (folders are kept; nothing "
                   "is saved until you click Save)"),
    "q.save_changes": "Save changes?",
    "desktop.comment": "Configure the photo mosaic screen saver",

    # --- Indexing
    "idx.missing_dir": "folder not found: {d}",
    "idx.locked": "Indexing is already running.",
    "idx.scanning": "Scanning {n} folder(s)…",
    "idx.found": "{found} images found, {todo} to analyze, {removed} removed.",
    "idx.scan_progress": "Looking for images… {n} found",
    "idx.progress": "{done} / {total} images analyzed",
    "idx.eta_wait": "estimating time remaining…",
    "idx.eta_soon": "less than a minute remaining",
    "idx.eta_min": "about {n} min remaining",
    "idx.eta_hours": "about {h} h {m} min remaining",
    "idx.errors": "{n} error(s).",
    "idx.done": "Index up to date in {t} s ({path}).",

    # --- Screen saver
    "saver.load_error": "could not load {key}: {e}",
    "saver.empty_title": "Mosaic Saver: no images in the database",
    "saver.empty_hint": "Open the settings to choose your image folders.",
    "saver.indexing": "Analyzing images… they will appear next time.",

    # --- Command line
    "cli.description": "Infinite-zoom photo mosaic screen saver.",
    "cli.config": "TOML configuration file",
    "cli.index": "scan the folders and update the database",
    "cli.force": "re-analyze everything",
    "cli.run": "run the screen saver full screen",
    "cli.window": "in a window (Esc to quit)",
    "cli.record": "(debug) save frames to this folder",
    "cli.duration": "(debug) duration in seconds",
    "cli.stats": '(debug) print measured load every 5 s',
    "cli.preview": "preview in a window",
    "cli.gui": "graphical settings",
    "cli.path": "only print the configuration file path",
    "cli.daemon": "(Linux) watch for inactivity and start the screen saver",
    "cli.screens": '(debug) simulate N screens in windows',
    "cli.idle": "idle minutes",
    "cli.gui_unavailable": "Graphical interface unavailable ({e}).\nFile: {path}",
    'daemon.need_swayidle': 'inactivity cannot be detected in this session; installing swayidle may help: {cmd}',
    "about.inspirations_title": 'Inspirations and prior works',
    "about.inspirations_intro": 'Photo mosaics and infinite zooms have a long history. Some works and programs that explored them before Mosaic Saver:',
    "about.independent": 'Mosaic Saver is an independent implementation: it reuses no code, images or assets from these works.',
    'btn.browse': 'Browse…',
    'act.welcome': 'Getting started…',
    'welcome.title': 'Welcome to {app}',
    'welcome.intro': '<b>Welcome!</b> Three steps and you are done: choose the folder with your photos, {app} analyzes them (a few minutes the first time), then the screen saver starts by itself when the computer is idle. Everything can be changed later in the settings.',
    'welcome.folder': 'Photo folder',
    'welcome.auto': 'Start the screen saver automatically when the computer is idle',
    'welcome.note': 'Tip: the more photos (and the more varied their colors), the better the mosaic. A few thousand is ideal; subfolders are included.',
    'welcome.start': 'Start',
    'welcome.later': 'Later',
    'welcome.bad_folder': 'This folder does not exist.',
    'welcome.done': 'Your photos are ready. A preview will now open in a window: press Space to zoom right away, Esc to close it.',
    'about.charity': '❤ If you enjoy this software, rather than buying me a beer, please donate something to a charity of your choice.',
}
