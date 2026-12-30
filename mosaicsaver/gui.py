# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Interface graphique de configuration (Qt 6 : PySide6 ou PyQt6), multilingue."""
import copy
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

try:  # PySide6 (LGPL) de préférence, sinon PyQt6 (souvent fourni par la distribution)
    from PySide6 import QtCore, QtGui, QtWidgets
    Signal = QtCore.Signal
except ImportError:
    from PyQt6 import QtCore, QtGui, QtWidgets
    Signal = QtCore.pyqtSignal

QEvent, QObject, QProcess, QThread, Qt, QUrl = (
    QtCore.QEvent, QtCore.QObject, QtCore.QProcess, QtCore.QThread, QtCore.Qt, QtCore.QUrl)
QAction, QActionGroup, QDesktopServices, QIcon, QKeySequence = (
    QtGui.QAction, QtGui.QActionGroup, QtGui.QDesktopServices, QtGui.QIcon, QtGui.QKeySequence)
W = QtWidgets
(QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox,
 QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
 QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QSpinBox,
 QSplitter, QTabWidget, QTextBrowser, QVBoxLayout, QWidget) = (
    W.QApplication, W.QCheckBox, W.QComboBox, W.QDialog, W.QDialogButtonBox,
    W.QDoubleSpinBox, W.QFileDialog, W.QFormLayout, W.QGroupBox, W.QHBoxLayout,
    W.QLabel, W.QLineEdit, W.QListWidget, W.QMainWindow, W.QMessageBox,
    W.QPlainTextEdit, W.QProgressBar, W.QPushButton, W.QSpinBox, W.QSplitter,
    W.QTabWidget, W.QTextBrowser, W.QVBoxLayout, W.QWidget)
MB = QMessageBox.StandardButton

from . import __version__
from . import config as C
from . import i18n
from . import options as O
from . import idle, winsaver
from .i18n import tr
from .indexer import db_path, run_index

ROOT = C.app_root()
ICON = ROOT / "icon.png"
APP_NAME = "Mosaic Saver"
COPYRIGHT = "Copyright © 2026 Denis Grenier & Claude AI (Anthropic)"
SERVICE_NAME = "mosaicsaver.service"
SERVICE_FILE = Path.home() / ".config" / "systemd" / "user" / SERVICE_NAME
DESKTOP_FILE = Path.home() / ".local" / "share" / "applications" / "mosaicsaver-config.desktop"
ICON_FILE = Path.home() / ".local" / "share" / "icons" / "hicolor" / "256x256" / "apps" / "mosaicsaver.png"
IS_LINUX = sys.platform.startswith("linux")
IS_WIN = sys.platform == "win32"

# Œuvres et logiciels antérieurs (noms propres : non traduits)
PRIOR_ART = [
    "Leon Harmon &amp; Ken Knowlton (Bell Labs), <i>Studies in Perception I</i>, 1966",
    "Robert Silvers, <i>Photomosaic</i>®, 1995–1997",
    "Nikolaus Baumgarten, <a href='https://zoomquilt.org'><i>The Zoomquilt</i></a>, 2004",
    "Mark Probst, <a href='https://www.complang.tuwien.ac.at/schani/metapixel/'>Metapixel</a> (GPL)",
    "Andrea Denzler, <i>AndreaMosaic</i>",
    "Apple, Mac OS X 10.5 Leopard « Mosaic » screen saver, 2007",
    "Twins Software Solutions, <i>Animosaix</i>",
    "<i>MOSAICinfinite</i> screen saver",
    "vastunghia, <a href='https://github.com/vastunghia/mosaic-screensaver-revived'>mosaic-screensaver-revived</a> (MIT)",
    "MarAlons0, <a href='https://github.com/MarAlons0/photomosaic'>photomosaic</a>",
]


def _quote_exec(arg):
    """Argument pour Exec= / ExecStart= (guillemets si nécessaire)."""
    arg = str(arg).replace("%", "%%")       # % : spécificateur systemd et .desktop
    if re.fullmatch(r"[\w@%+=:,./-]+", arg):
        return arg
    return '"' + arg.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _systemctl(*args):
    try:
        r = subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True, timeout=20,
                           env=C.system_env())
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def _start_detached(prog, args):
    """Relance ce programme, détaché. L'environnement d'origine est rétabli : l'AppImage
    démarre par /bin/sh, qui planterait avec les bibliothèques embarquées."""
    env = QtCore.QProcessEnvironment()
    for k, v in C.system_env().items():
        env.insert(k, v)
    p = QProcess()
    p.setProgram(prog)
    p.setArguments(args)
    p.setWorkingDirectory(str(C.work_dir()))
    p.setProcessEnvironment(env)
    ok = p.startDetached()
    return ok[0] if isinstance(ok, tuple) else ok


def apply_direction():
    """Arabe, ourdou : interface de droite à gauche."""
    app = QApplication.instance()
    if app:
        app.setLayoutDirection(Qt.LayoutDirection.RightToLeft if i18n.is_rtl()
                               else Qt.LayoutDirection.LeftToRight)


def _readme():
    lang = i18n.language()
    names = [f"README.{lang}.md"] + (["README.md"] if lang == "fr" else ["README.en.md", "README.md"])
    for name in names:
        p = ROOT / name
        if p.exists():
            # captures d'écran du dépôt (docs/) : absentes de l'application installée
            return "\n".join(line for line in p.read_text(encoding="utf-8").splitlines()
                             if not line.startswith("!["))
    return ""


class IndexWorker(QThread):
    """Indexation dans le processus de l'interface (pas de console requise sous Windows)."""
    line = Signal(str)
    progress = Signal(int, int)

    def __init__(self, cfg, force):
        super().__init__()
        self.cfg, self.force, self.ok = cfg, force, False

    def run(self):
        try:
            run_index(self.cfg, force=self.force, log=self.line.emit,
                      progress=self.progress.emit)
            self.ok = True
        except Exception as e:
            self.line.emit(str(e))


class DirsEditor(QWidget):
    """Liste de répertoires avec boutons Ajouter / Retirer."""

    def __init__(self, on_change):
        super().__init__()
        self.on_change = on_change
        self.list = QListWidget()
        self.list.setMinimumHeight(110)
        add = QPushButton(tr("dirs.add"))
        rem = QPushButton(tr("dirs.remove"))
        add.clicked.connect(self.add)
        rem.clicked.connect(self.remove)
        col = QVBoxLayout()
        col.addWidget(add)
        col.addWidget(rem)
        col.addStretch()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.list, 1)
        lay.addLayout(col)

    def add(self):
        d = QFileDialog.getExistingDirectory(self, tr("dirs.choose"), str(Path.home()))
        if d and d not in self.value():
            self.list.addItem(d)
            self.on_change()

    def remove(self):
        for it in self.list.selectedItems():
            self.list.takeItem(self.list.row(it))
        self.on_change()

    def value(self):
        return [self.list.item(i).text() for i in range(self.list.count())]

    def set_value(self, dirs):
        self.list.clear()
        self.list.addItems(dirs)


class HelpHover(QObject):
    """Affiche l'aide d'une option quand la souris la survole ou qu'elle a le focus."""

    def __init__(self, window):
        super().__init__(window)
        self.window = window

    def eventFilter(self, obj, ev):
        if ev.type() in (QEvent.Type.Enter, QEvent.Type.FocusIn):
            opt = O.BY_ID.get(obj.property("optid") or "")
            if opt:
                self.window.show_help(opt)
        return False


class HelpDialog(QDialog):
    def __init__(self, parent, start=0):
        super().__init__(parent)
        self.setWindowTitle(tr("help.title", app=APP_NAME))
        self.resize(820, 680)
        tabs = QTabWidget()
        guide = QTextBrowser()
        guide.setOpenExternalLinks(True)
        guide.setMarkdown(_readme())
        ref = QTextBrowser()
        ref.setHtml(f"<h2>{tr('help.ref_title')}</h2>" + O.help_html())
        lic_file = ROOT / "LICENSE"
        lic = QPlainTextEdit(lic_file.read_text(encoding="utf-8") if lic_file.exists() else "PolyForm Noncommercial 1.0.0")
        lic.setReadOnly(True)
        tabs.addTab(guide, tr("help.guide"))
        tabs.addTab(ref, tr("help.options"))
        tabs.addTab(lic, tr("help.license"))
        tabs.setCurrentIndex(start)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        lay = QVBoxLayout(self)
        lay.addWidget(tabs)
        lay.addWidget(bb)


class WelcomeDialog(QDialog):
    """Assistant du premier lancement : dossier d'images, délai, démarrage automatique."""

    def __init__(self, parent, cfg):
        super().__init__(parent)
        self.setWindowTitle(tr("welcome.title", app=APP_NAME))
        lay = QVBoxLayout(self)
        intro = QLabel(tr("welcome.intro", app=APP_NAME))
        intro.setWordWrap(True)
        intro.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(intro)
        form = QFormLayout()
        row = QHBoxLayout()
        dirs = [d for d in cfg["directories"] if Path(d).is_dir()]
        self.folder = QLineEdit(dirs[0] if dirs else C.pictures_dir())
        b = QPushButton(tr("btn.browse"))
        b.clicked.connect(self.browse)
        row.addWidget(self.folder, 1)
        row.addWidget(b)
        form.addRow(tr("welcome.folder"), row)
        self.minutes = QSpinBox()
        self.minutes.setRange(1, 240)
        self.minutes.setSuffix(" min")
        self.minutes.setValue(int(cfg["daemon"]["idle_minutes"]))
        form.addRow(tr("opt.daemon.idle_minutes.label"), self.minutes)
        lay.addLayout(form)
        self.auto = QCheckBox(tr("welcome.auto"))
        can_auto = (IS_LINUX and idle.available()) or (IS_WIN and bool(winsaver.scr_path()))
        self.auto.setChecked(can_auto)
        self.auto.setEnabled(can_auto)
        self.auto.setVisible(IS_LINUX or IS_WIN)
        lay.addWidget(self.auto)
        self.menu = QCheckBox(tr("act.desktop_entry"))
        self.menu.setChecked(not DESKTOP_FILE.exists())
        self.menu.setVisible(IS_LINUX)
        lay.addWidget(self.menu)
        note = QLabel(tr("welcome.note"))
        note.setWordWrap(True)
        lay.addWidget(note)
        bb = QDialogButtonBox()
        bb.addButton(tr("welcome.start"), QDialogButtonBox.ButtonRole.AcceptRole).setDefault(True)
        bb.addButton(tr("welcome.later"), QDialogButtonBox.ButtonRole.RejectRole)
        bb.accepted.connect(self.accept_if_valid)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)
        self.setMinimumWidth(600)
        self.adjustSize()

    def browse(self):
        d = QFileDialog.getExistingDirectory(self, tr("welcome.folder"), self.folder.text())
        if d:
            self.folder.setText(d)

    def accept_if_valid(self):
        if not Path(self.folder.text()).expanduser().is_dir():
            QMessageBox.warning(self, APP_NAME, tr("welcome.bad_folder"))
            return
        self.accept()


class ConfigWindow(QMainWindow):
    def __init__(self, path=None):
        super().__init__()
        self.path = Path(path) if path else C.config_path()
        self.first_run = not self.path.exists()
        self.preview_after_index = False
        self.cfg = C.load(self.path)
        if IS_WIN and winsaver.is_ours():
            # la case peut aussi avoir été changée dans le panneau de Windows
            self.cfg["daemon"]["lock_on_exit"] = winsaver.is_secure()
        i18n.set_language(self.cfg.get("language"))
        apply_direction()
        self.dirty = False
        self.loading = False
        self.worker = None
        self.eta_start = None   # (instant, nombre traité) du premier résultat d'indexation
        self.hover = HelpHover(self)
        if ICON.exists():
            self.setWindowIcon(QIcon(str(ICON)))
        self.resize(900, 720)
        self.build_ui()
        self.fill(self.cfg)

    # ------------------------------------------------------------ construction
    def build_ui(self):
        """(Re)construit toute l'interface dans la langue courante."""
        self.widgets = {}          # id -> (Opt, widget)
        self.tabs = QTabWidget()
        for name, opts in O.TABS:
            self.tabs.addTab(self.build_tab(name, opts), tr(f"tab.{name}.title"))
        self.tabs.addTab(self.build_about(), tr("tab.about"))
        self.tabs.currentChanged.connect(self.tab_changed)

        self.help = QTextBrowser()
        self.help.setOpenExternalLinks(True)
        split = QSplitter(Qt.Orientation.Vertical)
        split.addWidget(self.tabs)
        split.addWidget(self.help)
        split.setStretchFactor(0, 4)
        split.setStretchFactor(1, 1)

        b_preview = QPushButton(tr("btn.preview"))
        b_preview.setToolTip(tr("tip.preview"))
        b_preview.clicked.connect(self.preview)
        b_defaults = QPushButton(tr("btn.defaults"))
        b_defaults.clicked.connect(self.restore_defaults)
        self.b_revert = QPushButton(tr("btn.revert"))
        self.b_revert.clicked.connect(self.revert)
        self.b_save = QPushButton(tr("btn.save"))
        self.b_save.setDefault(True)
        self.b_save.clicked.connect(self.save)
        bar = QHBoxLayout()
        bar.addWidget(b_preview)
        bar.addWidget(b_defaults)
        bar.addStretch()
        bar.addWidget(self.b_revert)
        bar.addWidget(self.b_save)

        central = QWidget()
        lay = QVBoxLayout(central)
        lay.addWidget(split)
        lay.addLayout(bar)
        self.setCentralWidget(central)
        self.build_menu()
        self.statusBar().showMessage(tr("gui.file_status", path=self.path))
        self.tab_changed(0)
        self.refresh_db_status()
        self.refresh_autostart()

    def build_menu(self):
        self.menuBar().clear()

        def act(menu, text, slot, shortcut=None):
            a = QAction(text, self)
            if shortcut:
                a.setShortcut(QKeySequence(shortcut))
            a.triggered.connect(slot)
            menu.addAction(a)
            return a

        m = self.menuBar().addMenu(tr("menu.file"))
        act(m, tr("act.save"), self.save, QKeySequence.StandardKey.Save)
        act(m, tr("act.open_config"), lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(self.path))))
        act(m, tr("act.open_cache"), lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(C.cache_dir()))))
        m.addSeparator()
        act(m, tr("act.quit"), self.close, QKeySequence.StandardKey.Quit)

        m = self.menuBar().addMenu(tr("menu.tools"))
        act(m, tr("act.preview"), self.preview, "F5")
        act(m, tr("act.fullscreen"), self.fullscreen)
        act(m, tr("act.index"), lambda: self.run_index(False), "Ctrl+I")
        act(m, tr("act.reindex"), lambda: self.run_index(True))
        if IS_LINUX:
            m.addSeparator()
            act(m, tr("act.desktop_entry"), self.install_desktop_entry)

        m = self.menuBar().addMenu(tr("menu.language"))
        group = QActionGroup(self)
        current = self.cfg.get("language", "auto")
        for code, name in [("auto", tr("lang.auto"))] + list(i18n.NAMES.items()):
            a = act(m, name, lambda _=False, c=code: self.change_language(c))
            a.setCheckable(True)
            a.setChecked(code == current)
            group.addAction(a)

        m = self.menuBar().addMenu(tr("menu.help"))
        act(m, tr("act.help"), lambda: HelpDialog(self, 0).exec(),
            QKeySequence.StandardKey.HelpContents)
        act(m, tr("act.options_ref"), lambda: HelpDialog(self, 1).exec())
        act(m, tr("act.license"), lambda: HelpDialog(self, 2).exec())
        act(m, tr("act.welcome"), self.welcome)
        act(m, tr("act.about"), self.about)

    def make_widget(self, opt):
        k = opt.kind
        if k == "dirs":
            w = DirsEditor(self.mark_dirty)
        elif k == "bool":
            w = QCheckBox()
            w.toggled.connect(self.mark_dirty)
        elif k == "int":
            w = QSpinBox()
            w.setRange(int(opt.min), int(opt.max))
            w.setSingleStep(int(opt.step))
            w.setSuffix(opt.suffix)
            w.valueChanged.connect(self.mark_dirty)
        elif k == "float":
            w = QDoubleSpinBox()
            w.setDecimals(2 if opt.step < 0.5 else 1)
            w.setRange(float(opt.min), float(opt.max))
            w.setSingleStep(float(opt.step))
            w.setSuffix(opt.suffix)
            w.valueChanged.connect(self.mark_dirty)
        elif k == "enum":
            w = QComboBox()
            for v in opt.choices:
                w.addItem(opt.choice_label(v), v)
            w.currentIndexChanged.connect(self.mark_dirty)
        elif k == "choice":
            w = QComboBox()
            w.setEditable(True)
            w.addItems(opt.choices)
            w.currentTextChanged.connect(self.mark_dirty)
        else:
            w = QLineEdit()
            w.textChanged.connect(self.mark_dirty)
        if k in ("int", "float"):
            w.setMinimumWidth(140)
        return w

    def build_tab(self, name, opts):
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.addWidget(QLabel(f"<b>{tr(f'tab.{name}.desc')}</b>"))
        form = QFormLayout()
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        for opt in opts:
            w = self.make_widget(opt)
            lab = QLabel(opt.label)
            plain = re.sub(r"<[^>]+>", "", opt.help)
            # l'aide s'affiche dans le panneau du bas au survol ou au focus clavier
            for obj in (w, lab):
                obj.setProperty("optid", opt.id)
                obj.installEventFilter(self.hover)
            w.setToolTip(plain)
            lab.setToolTip(plain)
            row = QHBoxLayout()
            wide = opt.kind in ("dirs", "list")
            row.addWidget(w, 1 if wide else 0)
            if not wide:
                row.addStretch()
            form.addRow(lab, row)
            self.widgets[opt.id] = (opt, w)
        lay.addLayout(form)
        if name == "images":
            lay.addWidget(self.build_index_box())
        elif name == "startup":
            lay.addWidget(self.build_autostart_box())
        lay.addStretch()
        return page

    def build_index_box(self):
        box = QGroupBox(tr("box.db"))
        self.db_label = QLabel()
        b1 = QPushButton(tr("btn.index"))
        b1.setToolTip(tr("tip.index"))
        b1.clicked.connect(lambda: self.run_index(False))
        b2 = QPushButton(tr("btn.reindex"))
        b2.setToolTip(tr("tip.reindex"))
        b2.clicked.connect(lambda: self.run_index(True))
        self.index_buttons = (b1, b2)
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(False)   # le détail est dans progress_label
        self.progress_label = QLabel()
        self.progress_label.setVisible(False)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(110)
        self.log.setVisible(False)
        row = QHBoxLayout()
        row.addWidget(self.db_label, 1)
        row.addWidget(b1)
        row.addWidget(b2)
        lay = QVBoxLayout(box)
        lay.addLayout(row)
        lay.addWidget(self.progress)
        lay.addWidget(self.progress_label)
        lay.addWidget(self.log)
        return box

    def build_autostart_box(self):
        box = QGroupBox(tr("box.autostart"))
        lay = QVBoxLayout(box)
        self.auto_label = QLabel()
        self.auto_label.setWordWrap(True)
        self.auto_label.setTextFormat(Qt.TextFormat.RichText)
        lay.addWidget(self.auto_label)
        self.auto_check = None
        if IS_LINUX:
            self.auto_check = QCheckBox(tr("auto.check"))
            self.auto_check.clicked.connect(self.toggle_autostart)
            lay.addWidget(self.auto_check)
        elif IS_WIN:
            row = QHBoxLayout()
            self.win_set = QPushButton(tr("win.set_saver"))
            self.win_set.clicked.connect(self.set_windows_saver)
            b = QPushButton(tr("win.open_settings"))
            b.clicked.connect(winsaver.open_settings)
            row.addWidget(self.win_set)
            row.addWidget(b)
            row.addStretch()
            lay.addLayout(row)
        return box

    def build_about(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        txt = QTextBrowser()
        txt.setOpenExternalLinks(True)
        txt.setHtml(self.about_html())
        lay.addWidget(txt)
        row = QHBoxLayout()
        for key, idx in (("help.guide", 0), ("help.options", 1), ("help.license", 2)):
            b = QPushButton(tr(key))
            b.clicked.connect(lambda _=False, i=idx: HelpDialog(self, i).exec())
            row.addWidget(b)
        row.addStretch()
        lay.addLayout(row)
        return page

    def about_html(self, full=True):
        html = (f"<h2>{APP_NAME} {__version__}</h2>"
                f"<p>{tr('about.desc')}</p>"
                f"<p><b>{COPYRIGHT}</b></p>"
                f"<p>{tr('about.license')}</p>"
                f"<p>{tr('about.credits')}</p>"
                f"<p style='color:#b03060'><b>{tr('about.charity')}</b></p>"
                f"<p>{tr('about.components')}</p>")
        if full:
            items = "".join(f"<li>{x}</li>" for x in PRIOR_ART)
            html += (f"<h3>{tr('about.inspirations_title')}</h3>"
                     f"<p>{tr('about.inspirations_intro')}</p><ul>{items}</ul>"
                     f"<p><i>{tr('about.independent')}</i></p>")
        return html

    # ------------------------------------------------------------ valeurs
    def _get(self, cfg, opt):
        return cfg[opt.key] if opt.section is None else cfg[opt.section][opt.key]

    def fill(self, cfg, dirty=False):
        self.loading = True
        for opt, w in self.widgets.values():
            v = self._get(cfg, opt)
            if opt.kind == "dirs":
                w.set_value(v)
            elif opt.kind == "bool":
                w.setChecked(bool(v))
            elif opt.kind in ("int", "float"):
                w.setValue(v)
            elif opt.kind == "enum":
                w.setCurrentIndex(max(0, w.findData(v)))
            elif opt.kind == "choice":
                w.setCurrentText(str(v))
            else:
                w.setText(", ".join(v))
        self.loading = False
        self.set_dirty(dirty)

    def collect(self):
        cfg = copy.deepcopy(self.cfg)
        for opt, w in self.widgets.values():
            if opt.kind == "dirs":
                v = w.value()
            elif opt.kind == "bool":
                v = w.isChecked()
            elif opt.kind == "int":
                v = int(w.value())
            elif opt.kind == "float":
                v = round(float(w.value()), 3)
            elif opt.kind == "enum":
                v = w.currentData()
            elif opt.kind == "choice":
                v = w.currentText().strip() or "auto"
            else:
                v = [("." + e.strip().lstrip(".")).lower()
                     for e in w.text().split(",") if e.strip()]
            if opt.section is None:
                cfg[opt.key] = v
            else:
                cfg[opt.section][opt.key] = v
        return cfg

    def validate(self, cfg):
        errs = []
        d = cfg["display"]
        if d["tiles_start"] >= d["tiles_full"]:
            errs.append(tr("err.tiles_order"))
        a = cfg["index"]["aspect"]
        if a != "auto":
            try:
                if not C.parse_aspect(a):
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                errs.append(tr("err.aspect", a=a))
        if not cfg["extensions"]:
            errs.append(tr("err.no_ext"))
        if errs:
            QMessageBox.warning(self, tr("err.invalid_title"), "\n\n".join(errs))
            return False
        if not cfg["directories"]:
            QMessageBox.information(self, APP_NAME, tr("info.no_dirs"))
        return True

    def mark_dirty(self, *_):
        if not self.loading:
            self.set_dirty(True)

    def set_dirty(self, dirty):
        self.dirty = dirty
        self.setWindowTitle(tr("gui.title", app=APP_NAME) + (" *" if dirty else ""))
        self.b_save.setEnabled(dirty)
        self.b_revert.setEnabled(dirty)

    def save(self, ask_reindex=True):
        cfg = self.collect()
        if not self.validate(cfg):
            return False
        old_dirs = self.saved_dirs()
        try:
            C.save(cfg, self.path)
        except Exception as e:
            QMessageBox.critical(self, APP_NAME, tr("err.save_failed", e=e))
            return False
        self.cfg = cfg
        self.set_dirty(False)
        self.statusBar().showMessage(tr("msg.saved", path=self.path), 5000)
        if IS_LINUX and self.autostart_enabled():
            _systemctl("try-restart", SERVICE_NAME)  # prise en compte du nouveau délai
        if IS_WIN and winsaver.is_ours():
            winsaver.set_timeout(cfg["daemon"]["idle_minutes"])
            winsaver.set_secure(cfg["daemon"]["lock_on_exit"])
        if ask_reindex and cfg["directories"] != old_dirs and self.worker is None:
            if QMessageBox.question(self, APP_NAME, tr("q.reindex_dirs")) == MB.Yes:
                self.run_index(False)
        return True

    def saved_dirs(self):
        try:
            return C.load(self.path)["directories"]
        except Exception:
            return []

    def revert(self):
        saved = C.load(self.path)
        self.cfg = saved
        self.change_language(saved.get("language", "auto"), values=saved, dirty=False)

    def restore_defaults(self):
        if QMessageBox.question(self, APP_NAME, tr("q.defaults")) != MB.Yes:
            return
        d = copy.deepcopy(C.DEFAULTS)
        d["directories"] = self.collect()["directories"]
        d["language"] = self.cfg.get("language", "auto")
        self.fill(d, dirty=True)

    def change_language(self, code, values=None, dirty=None):
        """Change la langue de l'interface en conservant les valeurs saisies."""
        if values is None:
            values = self.collect()
        if dirty is None:
            dirty = self.dirty or code != self.cfg.get("language", "auto")
        tab = self.tabs.currentIndex()
        self.cfg["language"] = values["language"] = code
        i18n.set_language(code)
        apply_direction()
        self.build_ui()
        self.fill(values, dirty=dirty)
        self.tabs.setCurrentIndex(tab)

    # ------------------------------------------------------------ aide
    def show_help(self, opt):
        self.help.setHtml(f"<b>{opt.label}</b> &nbsp;<small><code>{opt.id}</code></small>"
                          f"<p>{opt.help}</p>")

    def tab_changed(self, i):
        if i < len(O.TABS):
            name = O.TABS[i][0]
            self.help.setHtml(f"<b>{tr(f'tab.{name}.title')}</b> — {tr(f'tab.{name}.desc')}"
                              f"<p><i>{tr('help.hover_hint')}</i></p>")
        else:
            self.help.setHtml(f"<small>{COPYRIGHT} — PolyForm Noncommercial 1.0.0</small>")

    def about(self):
        box = QMessageBox(self)
        box.setWindowTitle(tr("about.title", app=APP_NAME))
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setText(self.about_html(full=False))
        if ICON.exists():
            box.setIconPixmap(QIcon(str(ICON)).pixmap(96, 96))
        box.exec()

    # ------------------------------------------------------------ actions
    def preview(self):
        cfg = self.collect()
        if not self.validate(cfg):
            return
        tmp = C.cache_dir() / "preview.toml"   # aperçu avec les réglages non enregistrés
        C.save(cfg, tmp)
        prog, args = C.self_cmd("preview", config=tmp)
        if not _start_detached(prog, args):
            QMessageBox.warning(self, APP_NAME, tr("msg.preview_failed"))

    def fullscreen(self):
        if self.dirty and not self.save():
            return
        prog, args = C.self_cmd("run", config=self.path)
        _start_detached(prog, args)

    def refresh_db_status(self):
        p = db_path()
        n = 0
        if p.exists():
            try:
                con = sqlite3.connect(str(p))
                n = con.execute("SELECT COUNT(*) FROM images").fetchone()[0]
                con.close()
            except sqlite3.Error:
                pass
        when = (time.strftime(tr("fmt.datetime"), time.localtime(p.stat().st_mtime))
                if p.exists() else tr("db.never"))
        self.db_label.setText(tr("db.status", n=n, when=when))

    def run_index(self, force):
        if self.worker is not None:
            return
        if self.dirty and not self.save():
            return
        self.tabs.setCurrentIndex(0)
        self.log.clear()
        self.log.setVisible(True)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self.progress_label.setText(tr("idx.scan_progress", n=0))
        self.progress_label.setVisible(True)
        self.eta_start = None
        for b in self.index_buttons:
            b.setEnabled(False)
        self.worker = IndexWorker(copy.deepcopy(self.cfg), force)
        self.worker.line.connect(self.log.appendPlainText)
        self.worker.progress.connect(self.index_progress)
        self.worker.finished.connect(self.index_done)
        self.worker.start()

    def index_progress(self, done, total):
        if not total:   # exploration des répertoires : total encore inconnu
            self.progress.setRange(0, 0)
            self.progress_label.setText(tr("idx.scan_progress", n=done))
            return
        self.progress.setRange(0, total)
        self.progress.setValue(done)
        now = time.monotonic()
        if self.eta_start is None and done:   # mesure après le démarrage des processus
            self.eta_start = (now, done)
        self.progress_label.setText(tr("idx.progress", done=done, total=total)
                                    + " — " + self.eta_text(now, done, total))

    def eta_text(self, now, done, total):
        """Temps restant, d'après la vitesse moyenne depuis le premier résultat."""
        if self.eta_start is None:
            return tr("idx.eta_wait")
        t0, d0 = self.eta_start
        if now - t0 < 3 or done <= d0:
            return tr("idx.eta_wait")
        left = (total - done) * (now - t0) / (done - d0)
        if left < 60:
            return tr("idx.eta_soon")
        minutes = round(left / 60)
        if minutes < 60:
            return tr("idx.eta_min", n=minutes)
        return tr("idx.eta_hours", h=minutes // 60, m=f"{minutes % 60:02d}")

    def index_done(self):
        ok = self.worker.ok
        self.worker = None
        self.progress.setVisible(False)
        self.progress_label.setVisible(False)
        for b in self.index_buttons:
            b.setEnabled(True)
        self.refresh_db_status()
        self.statusBar().showMessage(tr("msg.index_done") if ok else tr("msg.index_error"), 8000)
        if self.preview_after_index:
            self.preview_after_index = False
            if ok:
                QMessageBox.information(self, APP_NAME, tr("welcome.done"))
                self.preview()

    # ------------------------------------------------------------ démarrage auto
    def autostart_enabled(self):
        return IS_LINUX and _systemctl("is-enabled", SERVICE_NAME)[1].startswith("enabled")

    def refresh_autostart(self):
        if IS_WIN:
            if not winsaver.scr_path():
                msg = tr("win.not_installed")
            elif winsaver.is_ours():
                msg = tr("win.state_active")
            else:
                msg = tr("win.state_inactive")
            self.auto_label.setText(tr("win.info") + "<br>" + msg)
            self.win_set.setEnabled(bool(winsaver.scr_path()))
            return
        if not IS_LINUX:
            return
        can = idle.available()
        enabled = self.autostart_enabled()
        active = _systemctl("is-active", SERVICE_NAME)[1] == "active"
        state = (f"<span style='color:green'>{tr('auto.state_active')}</span>" if active else
                 f"<span style='color:orange'>{tr('auto.state_stopped')}</span>" if enabled
                 else tr("auto.state_disabled"))
        msg = tr("auto.linux_info", state=state)
        if not can:
            msg += "<br>" + tr("auto.no_swayidle", cmd=C.install_cmd("swayidle"))
        self.auto_label.setText(msg)
        self.auto_check.setChecked(enabled)
        self.auto_check.setEnabled(can or enabled)

    def set_windows_saver(self):
        try:
            d = self.collect()["daemon"]
            winsaver.activate(d["idle_minutes"], secure=d["lock_on_exit"])
        except Exception as e:
            QMessageBox.warning(self, APP_NAME, str(e))
        self.refresh_autostart()

    def toggle_autostart(self, on, quiet=False):
        if on:
            if self.dirty and not self.save():
                self.refresh_autostart()
                return
            conf = [] if self.path == C.config_path() else ["--config", str(self.path)]
            exec_line = " ".join(_quote_exec(a) for a in C.launcher_cmd(*conf, "daemon"))
            SERVICE_FILE.parent.mkdir(parents=True, exist_ok=True)
            SERVICE_FILE.write_text(
                "# Mosaic Saver\n[Unit]\nDescription=Mosaic Saver\n"
                "PartOf=graphical-session.target\nAfter=graphical-session.target\n\n"
                f"[Service]\nExecStart={exec_line}\n"
                "Restart=on-failure\nRestartSec=10\n\n[Install]\n"
                "WantedBy=graphical-session.target\n", encoding="utf-8")
            _systemctl("daemon-reload")
            code, out = _systemctl("enable", "--now", SERVICE_NAME)
        else:
            code, out = _systemctl("disable", "--now", SERVICE_NAME)
        if code != 0:
            QMessageBox.warning(self, APP_NAME, tr("msg.systemctl_failed", out=out))
        self.refresh_autostart()
        return code == 0

    def install_desktop_entry(self, quiet=False):
        DESKTOP_FILE.parent.mkdir(parents=True, exist_ok=True)
        icon = str(ICON)
        try:   # copie de l'icône : l'AppImage ou le dossier du programme peuvent bouger
            ICON_FILE.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ICON, ICON_FILE)
            icon = "mosaicsaver"
        except OSError:
            pass
        exec_line = " ".join(_quote_exec(a) for a in C.launcher_cmd("config"))
        comments = "".join(f"Comment[{c}]={cat['desktop.comment']}\n"
                           for c, cat in i18n.CATALOGS.items())
        DESKTOP_FILE.write_text(
            "[Desktop Entry]\nType=Application\nName=Mosaic Saver\n"
            f"Comment={i18n.CATALOGS['en']['desktop.comment']}\n{comments}"
            f"Exec={exec_line}\nIcon={icon}\n"
            "Categories=Settings;DesktopSettings;Graphics;\nTerminal=false\n", encoding="utf-8")
        if not quiet:
            QMessageBox.information(self, APP_NAME, tr("msg.desktop_added", path=DESKTOP_FILE))

    # ------------------------------------------------------------ assistant
    def welcome(self):
        dlg = WelcomeDialog(self, self.collect())
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        cfg = self.collect()
        cfg["directories"] = [str(Path(dlg.folder.text()).expanduser())]
        cfg["daemon"]["idle_minutes"] = dlg.minutes.value()
        self.fill(cfg, dirty=True)
        if not self.save(ask_reindex=False):
            return
        if IS_LINUX and dlg.menu.isChecked():
            self.install_desktop_entry(quiet=True)
        self.preview_after_index = True
        self.run_index(False)          # avant le service : son indexation attendra le verrou
        if dlg.auto.isChecked():
            if IS_LINUX and not self.autostart_enabled():
                self.toggle_autostart(True)
            elif IS_WIN:
                self.set_windows_saver()

    def closeEvent(self, ev):
        if self.dirty:
            r = QMessageBox.question(self, APP_NAME, tr("q.save_changes"),
                                     MB.Save | MB.Discard | MB.Cancel)
            if r == MB.Cancel or (r == MB.Save and not self.save()):
                ev.ignore()
                return
        if self.worker is not None:
            self.worker.wait(30000)
        ev.accept()


def main(path=None):
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setDesktopFileName("mosaicsaver-config")
    w = ConfigWindow(path)
    w.show()
    if w.first_run:
        QtCore.QTimer.singleShot(0, w.welcome)
    return app.exec()
