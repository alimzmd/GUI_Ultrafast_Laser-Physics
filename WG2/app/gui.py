# -*- coding: utf-8 -*-
"""
Working Group 2 - Dispersion Compensation & CPA GUI
====================================================
PyQt6 - Ocean Breeze dark theme

Goal (from lecture):
  Optimise the grating compressor angle (gamcmp) and separation (lcomp) so that
  Psi2 (GDD) and Psi3 (TOD) are both zeroed -> bandwidth-limited compressed pulse.
  The residual Psi4 (FOD) sets the final pulse quality.

Programs:
  dispersion.for  -> input.dat               -> results.dat
  pulse.for       -> input.dat + results.dat  -> pulse.dat, phase.dat
  amp.for         -> ampinput.dat             -> summary.dat, intens.dat

Run:  py -3 app/gui.py   (from "Working Group 2/" folder)
"""

import sys, os, subprocess, traceback, math
import numpy as np

_APP_DIR  = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.dirname(_APP_DIR)
_DISP_DIR = os.path.join(_ROOT_DIR, "Dispersion Software")
_AMP_DIR  = os.path.join(_ROOT_DIR, "Amplification Software")
_OUT_DIR  = os.path.join(_ROOT_DIR, "output")

G77_PATH  = r"C:\MinGW\bin\g77.exe"

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QSlider, QDoubleSpinBox, QSpinBox,
    QPushButton, QGroupBox, QSplitter, QTextEdit,
    QFileDialog, QMessageBox, QProgressBar, QScrollArea,
    QSizePolicy, QComboBox, QFrame, QDialog,
)
from PyQt6.QtCore  import Qt, QThread, pyqtSignal
from PyQt6.QtGui   import QFont, QTextCursor, QColor

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

# =============================================================================
#  Ocean Breeze QSS
# =============================================================================
OCEAN_QSS = """
QMainWindow, QWidget          { background:#1a2332; color:#c8d8e8;
                                 font-family:"Segoe UI","Arial"; font-size:13px; }
QTabWidget::pane              { border:1px solid #2e4a6a; background:#1e2d40; border-radius:4px; }
QTabBar::tab                  { background:#162030; color:#7090b0; padding:8px 18px;
                                 border:1px solid #2e4a6a; border-bottom:none;
                                 border-radius:4px 4px 0 0; margin-right:2px;
                                 font-weight:bold; font-size:12px; }
QTabBar::tab:selected         { background:#1e2d40; color:#64c8ff; border-bottom:2px solid #64c8ff; }
QTabBar::tab:hover:!selected  { background:#1e3050; color:#90b8d8; }
QGroupBox                     { border:1px solid #2e4a6a; border-radius:6px; margin-top:10px;
                                 padding:8px 6px 6px 6px; color:#64c8ff; font-weight:bold; }
QGroupBox::title              { subcontrol-origin:margin; subcontrol-position:top left;
                                 left:10px; top:-2px; padding:0 6px; color:#64c8ff; }
QLabel                        { color:#c8d8e8; }
QDoubleSpinBox, QSpinBox      { background:#162030; color:#c8d8e8; border:1px solid #2e4a6a;
                                 border-radius:4px; padding:3px 5px; font-size:12px; }
QDoubleSpinBox:focus,
QSpinBox:focus                { border:1px solid #64c8ff; }
QSlider::groove:horizontal    { height:4px; background:#2e4a6a; border-radius:2px; }
QSlider::handle:horizontal    { background:#64c8ff; border:none; width:13px; height:13px;
                                 margin:-5px 0; border-radius:7px; }
QSlider::sub-page:horizontal  { background:#64c8ff; border-radius:2px; }
QPushButton                   { background:#1e3a5a; color:#c8d8e8; border:1px solid #2e5a8a;
                                 border-radius:5px; padding:6px 14px; font-weight:bold; }
QPushButton:hover             { background:#2a4a70; border-color:#64c8ff; color:#fff; }
QPushButton:pressed           { background:#1a2a40; }
QPushButton#run_btn           { background:#0a4a2a; border-color:#00c864; color:#00ff88;
                                 font-size:13px; padding:9px 22px; }
QPushButton#run_btn:hover     { background:#0a5a30; color:#fff; }
QPushButton#compile_btn       { background:#3a2a0a; border-color:#c88000; color:#ffb830;
                                 font-size:12px; padding:7px 16px; }
QPushButton#compile_btn:hover { background:#4a3a10; color:#fff; }
QPushButton#reset_btn         { background:#2a1a1a; border-color:#6a3030; color:#c86060; }
QPushButton#reset_btn:hover   { background:#3a2020; color:#ff8080; }
QPushButton#preset_btn        { background:#0a2030; border:1px solid #2e5a8a; color:#a8d8ff;
                                 font-size:10px; border-radius:6px; padding:6px 12px; text-align:left; }
QPushButton#preset_btn:hover  { background:#1e3a5a; color:#fff; border-color:#64c8ff; }
QTextEdit                     { background:#111c28; color:#c8d8e8; border:1px solid #2e4a6a;
                                 border-radius:4px; }
QProgressBar                  { border:1px solid #2e4a6a; border-radius:4px; background:#111c28;
                                 text-align:center; color:#c8d8e8; height:18px; }
QProgressBar::chunk           { background:#64c8ff; border-radius:3px; }
QScrollBar:vertical           { background:#1a2332; width:10px; border-radius:5px; }
QScrollBar::handle:vertical   { background:#2e4a6a; border-radius:5px; min-height:20px; }
QScrollBar::handle:vertical:hover { background:#64c8ff; }
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical { height:0; }
QSplitter::handle             { background:#2e4a6a; }
QComboBox                     { background:#162030; color:#c8d8e8; border:1px solid #2e4a6a;
                                 border-radius:4px; padding:3px 6px; }
QComboBox QAbstractItemView   { background:#1a2332; color:#c8d8e8;
                                 selection-background-color:#2e5a8a; border:1px solid #2e4a6a; }
"""

plt.rcParams.update({
    'figure.facecolor': '#1e2d40', 'axes.facecolor': '#111c28',
    'axes.edgecolor': '#2e4a6a', 'axes.labelcolor': '#c8d8e8',
    'axes.titlecolor': '#64c8ff', 'axes.grid': True,
    'grid.color': '#2e4a6a', 'grid.linewidth': 0.6,
    'xtick.color': '#7090b0', 'ytick.color': '#7090b0',
    'text.color': '#c8d8e8', 'legend.facecolor': '#1a2332',
    'legend.edgecolor': '#2e4a6a', 'legend.labelcolor': '#c8d8e8',
    'lines.linewidth': 1.5,
})

EDITOR_THEMES = {
    "Ocean Dark"    : ("background:#111c28; color:#c8d8e8;", "Consolas", 10),
    "Monokai"       : ("background:#272822; color:#f8f8f2;", "Consolas", 10),
    "Solarized Dark": ("background:#002b36; color:#839496;", "Courier New", 10),
    "GitHub Light"  : ("background:#ffffff; color:#24292e;", "Consolas", 10),
    "Nord"          : ("background:#2e3440; color:#d8dee9;", "Cascadia Code,Consolas", 10),
    "Dracula"       : ("background:#282a36; color:#f8f8f2;", "Consolas", 10),
}

# =============================================================================
#  Parameter definitions
# =============================================================================
DISP_PARAMS = [
    ("SEC", "Stretcher", None, None, None, None, None, None),
    ("gratingstr", "Lines/mm", 1200., 300., 3600., 0, "l/mm",
     "Groove density of the stretcher grating. Default: 1200 l/mm."),
    ("gamstr",     "Angle",     22.,   5.,   60.,  1, "deg",
     "Angle of incidence on the stretcher grating. Fixed during optimisation."),
    ("lstretch",   "Separation",50.,   1.,  300.,  1, "cm",
     "Distance between the two stretcher gratings (cm). Fixed."),
    ("SEC", "Compressor (optimised)", None, None, None, None, None, None),
    ("gratingcmp", "Lines/mm", 1200., 300., 3600., 0, "l/mm",
     "Groove density of the compressor grating."),
    ("gamcmp",     "Angle guess", 22.,  5.,   60.,  1, "deg",
     "Initial guess for compressor angle. Powell minimiser optimises this to zero Psi2+Psi3."),
    ("lcomp",      "Sep. guess", 50.,   1.,  300.,  1, "cm",
     "Initial guess for compressor grating separation. Powell minimiser optimises this."),
    ("SEC", "Passes", None, None, None, None, None, None),
    ("n1",  "Calc up to",  18,  1,  50,  0, "passes",
     "Number of regen passes for which the optimisation is run (n1)."),
    ("n2",  "Export at",   13,  1,  50,  0, "passes",
     "The pass number at which pulse.for exports the pulse shape (n2). Must be <= n1."),
]

AMP_PARAMS = [
    ("SEC", "Seed Pulse", None, None, None, None, None, None),
    ("central",    "Wavelength", 800.,  700.,  900.,  1, "nm",
     "Central wavelength of the seed pulse (nm)."),
    ("duration",   "Duration",   20.,   5.,   500.,  1, "fs",
     "FWHM pulse duration of the seed pulse (fs)."),
    ("energyseed", "Energy",     1.0, 0.001, 1000.,  3, "nJ",
     "Input pulse energy of the seed (nJ). Typical regen seed: 0.1–10 nJ."),
    ("areaseed",   "Area",      0.01, 0.001,  1.0,   4, "cm^2",
     "Beam area of the seed pulse (cm^2)."),
    ("SEC", "Pump / Crystal", None, None, None, None, None, None),
    ("energypump", "Stored E",  8e-3, 1e-4,  0.5,   4, "J/cm^2",
     "Stored energy density in the amplifier crystal (J/cm^2). = pump_energy / pump_area."),
    ("areapump",   "Pump area", 0.01, 0.001,  1.0,   4, "cm^2",
     "Area of the pump beam (cm^2)."),
    ("Nofpasses",  "Passes",     40,    1,   200,    0, "",
     "Number of amplification passes through the crystal."),
    ("loss",       "Loss/pass", 0.20,  0.0,  0.99,   3, "",
     "Fractional intensity loss per pass (0=lossless, 0.20=20% per pass)."),
]

# =============================================================================
#  Study presets (from lecture context)
# =============================================================================
PRESETS = [
    ("Default  (13 passes, 1200 l/mm)",
     "Baseline from input.dat",
     {"gratingstr":1200.,"gratingcmp":1200.,"gamstr":22.,"gamcmp":22.,
      "lstretch":50.,"lcomp":50.,"n1":18,"n2":13}),
    ("Fewer passes  (n2 = 5)",
     "Less material -> less dispersion",
     {"n1":18,"n2":5}),
    ("More passes  (n2 = 18)",
     "Maximum material -> hardest to compensate",
     {"n1":18,"n2":18}),
    ("Higher groove density  (1500 l/mm)",
     "More angular dispersion -> stronger GDD",
     {"gratingstr":1500.,"gratingcmp":1500.}),
    ("Lower groove density  (800 l/mm)",
     "Less angular dispersion -> weaker GDD",
     {"gratingstr":800.,"gratingcmp":800.}),
    ("Larger stretcher separation  (100 cm)",
     "Stretch factor ~2x -> larger Psi2 to compensate",
     {"lstretch":100.,"lcomp":100.}),
]

# =============================================================================
#  FortranWorker
# =============================================================================
class FortranWorker(QThread):
    log_line = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, source_path, work_dir, exe_name='a.exe'):
        super().__init__()
        self.source_path = source_path
        self.work_dir    = work_dir
        self.exe_name    = exe_name

    def run(self):
        try:
            exe_path = os.path.join(self.work_dir, self.exe_name)
            self.log_line.emit(f"[g77] Compiling {os.path.basename(self.source_path)} ...")
            proc = subprocess.run(
                [G77_PATH, self.source_path, '-o', exe_path],
                capture_output=True, text=True, cwd=self.work_dir)
            if proc.stdout: self.log_line.emit(proc.stdout)
            if proc.stderr: self.log_line.emit("[stderr] " + proc.stderr)
            if proc.returncode != 0:
                self.finished.emit(False, "Compilation failed."); return
            self.log_line.emit(f"[g77] OK -- running {self.exe_name} ...")
            proc2 = subprocess.run(
                [exe_path], capture_output=True, text=True,
                cwd=self.work_dir, timeout=300)
            if proc2.stdout: self.log_line.emit(proc2.stdout)
            if proc2.stderr: self.log_line.emit("[stderr] " + proc2.stderr)
            ok = proc2.returncode == 0
            self.finished.emit(ok, "Run complete." if ok
                               else f"Exited with code {proc2.returncode}")
        except FileNotFoundError:
            self.finished.emit(False,
                f"g77 not found at:\n{G77_PATH}\nCheck G77_PATH in app/gui.py")
        except subprocess.TimeoutExpired:
            self.finished.emit(False, "Timed out after 300 s.")
        except Exception:
            self.finished.emit(False, traceback.format_exc())


# =============================================================================
#  Dot icon helper (coloured tab indicators)
# =============================================================================
def _make_dot_icon(hex_color, size=9):
    """Return a small filled-circle QIcon in the given color."""
    from PyQt6.QtGui import QPixmap, QPainter, QIcon
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor(hex_color))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(0, 0, size - 1, size - 1)
    p.end()
    return QIcon(pix)


# =============================================================================
#  ParamRow
# =============================================================================
class ParamRow(QWidget):
    value_changed = pyqtSignal(str, float)

    def __init__(self, name, label, default, lo, hi, decimals, unit, tip,
                 is_int=False, parent=None):
        super().__init__(parent)
        self.name      = name
        self.lo        = float(lo)
        self.hi        = float(hi)
        self.decimals  = decimals
        self.is_int    = is_int
        self._updating = False

        h = QHBoxLayout(self)
        h.setContentsMargins(0, 1, 0, 1)
        h.setSpacing(5)

        lbl = QLabel(label)
        lbl.setFixedWidth(84)
        lbl.setToolTip(tip)
        lbl.setStyleSheet("color:#a0c8e8; font-size:12px; font-weight:bold;")
        h.addWidget(lbl)

        if is_int:
            self.spin = QSpinBox()
            self.spin.setRange(int(lo), int(hi))
            self.spin.setValue(int(default))
        else:
            self.spin = QDoubleSpinBox()
            self.spin.setRange(lo, hi)
            self.spin.setDecimals(decimals)
            self.spin.setValue(default)
            self.spin.setSingleStep((hi - lo) / 200.0)
        self.spin.setFixedWidth(100)
        self.spin.setFixedHeight(28)
        self.spin.setStyleSheet("font-size:12px;")
        h.addWidget(self.spin)

        ul = QLabel(unit)
        ul.setFixedWidth(44)
        ul.setStyleSheet("color:#5080a0; font-size:11px;")
        h.addWidget(ul)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 1000)
        self.slider.setValue(self._to_sl(float(default)))
        h.addWidget(self.slider, stretch=1)

        self.setMinimumHeight(36)
        self.spin.valueChanged.connect(self._spin_ch)
        self.slider.valueChanged.connect(self._sl_ch)

    def _to_sl(self, v):
        if self.hi == self.lo: return 0
        return int(round((v - self.lo) / (self.hi - self.lo) * 1000))

    def _from_sl(self, s):
        v = self.lo + s / 1000.0 * (self.hi - self.lo)
        return round(v) if self.is_int else v

    def _spin_ch(self, v):
        if self._updating: return
        self._updating = True
        self.slider.setValue(self._to_sl(float(v)))
        self._updating = False
        self.value_changed.emit(self.name, float(v))

    def _sl_ch(self, s):
        if self._updating: return
        self._updating = True
        v = self._from_sl(s)
        self.spin.setValue(int(v) if self.is_int else v)
        self._updating = False
        self.value_changed.emit(self.name, float(v))

    def get_value(self): return float(self.spin.value())

    def set_value(self, v):
        self._updating = True
        self.spin.setValue(int(v) if self.is_int else float(v))
        self.slider.setValue(self._to_sl(float(v)))
        self._updating = False


# =============================================================================
#  PlotCanvas
# =============================================================================
class PlotCanvas(QWidget):
    def __init__(self, n_rows=1, n_cols=1, parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        self.fig = Figure(tight_layout=True)
        self.fig.patch.set_facecolor('#1e2d40')
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding,
                                   QSizePolicy.Policy.Expanding)
        self.toolbar = NavToolbar(self.canvas, self)
        self.toolbar.setStyleSheet("background:#1a2332; color:#c8d8e8;")
        v.addWidget(self.toolbar)
        v.addWidget(self.canvas)
        self.axes = [self.fig.add_subplot(n_rows, n_cols, i + 1)
                     for i in range(n_rows * n_cols)]

    def clear_all(self):
        for ax in self.axes:
            ax.cla()
            ax.set_facecolor('#111c28')
            for sp in ax.spines.values():
                sp.set_edgecolor('#2e4a6a')

    def draw(self): self.canvas.draw_idle()


# =============================================================================
#  Fortran Editor
# =============================================================================
class FortranEditorPanel(QWidget):
    compile_requested = pyqtSignal(str)

    _sources = {
        "dispersion.for": os.path.join(_DISP_DIR, "dispersion.for"),
        "pulse.for"     : os.path.join(_DISP_DIR, "pulse.for"),
        "amp.for"       : os.path.join(_AMP_DIR,  "amp.for"),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        keys = list(self._sources.keys())
        self._current_path = self._sources[keys[0]]

        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        tb = QHBoxLayout()
        tb.setSpacing(6)

        load_btn = QPushButton("Load"); load_btn.clicked.connect(self._load); tb.addWidget(load_btn)
        save_btn = QPushButton("Save"); save_btn.clicked.connect(self._save); tb.addWidget(save_btn)
        tb.addSpacing(8)
        tb.addWidget(QLabel("Source:"))
        self.src_combo = QComboBox()
        self.src_combo.setFixedWidth(160)
        for name in self._sources: self.src_combo.addItem(name)
        self.src_combo.currentTextChanged.connect(self._switch_source)
        tb.addWidget(self.src_combo)
        tb.addSpacing(8)
        self.compile_btn = QPushButton("Compile & Run (g77)")
        self.compile_btn.setObjectName("compile_btn")
        self.compile_btn.clicked.connect(self._emit_compile)
        tb.addWidget(self.compile_btn)
        tb.addStretch()
        tb.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.setFixedWidth(120)
        for name in EDITOR_THEMES: self.theme_combo.addItem(name)
        self.theme_combo.currentTextChanged.connect(self._apply_theme)
        tb.addWidget(self.theme_combo)
        tb.addWidget(QLabel("Font:"))
        self.font_spin = QSpinBox()
        self.font_spin.setRange(7, 22); self.font_spin.setValue(11); self.font_spin.setFixedWidth(48)
        self.font_spin.valueChanged.connect(self._apply_theme)
        tb.addWidget(self.font_spin)
        v.addLayout(tb)

        self.path_lbl = QLabel("")
        self.path_lbl.setStyleSheet("color:#5080a0; font-size:9px; padding:0 2px;")
        v.addWidget(self.path_lbl)

        self.editor = QTextEdit(); self.editor.setAcceptRichText(False)
        v.addWidget(self.editor, stretch=1)

        self.status_lbl = QLabel("--")
        self.status_lbl.setStyleSheet("color:#7090b0; font-size:10px; padding:2px;")
        v.addWidget(self.status_lbl)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True); self.log_box.setFixedHeight(100)
        self.log_box.setFont(QFont("Consolas", 9))
        self.log_box.setStyleSheet(
            "background:#0a1520; color:#80b0c8; border:1px solid #2e4a6a; border-radius:4px;")
        v.addWidget(self.log_box)

        self._apply_theme("Ocean Dark")
        self._switch_source(self.src_combo.currentText())

    def _apply_theme(self, _=None):
        name = self.theme_combo.currentText()
        if name not in EDITOR_THEMES: return
        qss, font_family, _ = EDITOR_THEMES[name]
        chosen = font_family.split(',')[0].strip()
        self.editor.setStyleSheet(
            f"QTextEdit {{ {qss} border:1px solid #2e4a6a; border-radius:4px; }}")
        self.editor.setFont(QFont(chosen, self.font_spin.value()))

    def _switch_source(self, label):
        path = self._sources.get(label, "")
        self._current_path = path
        self.path_lbl.setText(path)
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                self.editor.setPlainText(f.read())
        except Exception:
            self.editor.setPlainText(f"(could not read {path})")

    def _load(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Fortran source", _ROOT_DIR,
            "Fortran files (*.for *.f *.f77 *.txt);;All files (*)")
        if path:
            try:
                with open(path, 'r', encoding='utf-8', errors='replace') as f:
                    self.editor.setPlainText(f.read())
                self._current_path = path; self.path_lbl.setText(path)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def _save(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save", self._current_path,
            "Fortran files (*.for *.f);;All files (*)")
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(self.editor.toPlainText())
                self._current_path = path; self.path_lbl.setText(path)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def _emit_compile(self): self.compile_requested.emit(self._current_path)
    def get_current_path(self): return self._current_path
    def append_log(self, line):
        self.log_box.append(line)
        self.log_box.moveCursor(QTextCursor.MoveOperation.End)
    def set_status(self, msg, ok=None):
        color = {True:"#00ff88", False:"#ff6060", None:"#7090b0"}[ok]
        self.status_lbl.setStyleSheet(f"color:{color}; font-size:10px; padding:2px;")
        self.status_lbl.setText(msg)
    def set_compiling(self, busy):
        self.compile_btn.setEnabled(not busy)
        self.compile_btn.setText("Compiling..." if busy else "Compile & Run (g77)")


class FortranDialog(QDialog):
    compile_requested = pyqtSignal(str)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Fortran Editor  --  Working Group 2")
        self.resize(920, 740); self.setStyleSheet(OCEAN_QSS)
        v = QVBoxLayout(self); v.setContentsMargins(0,0,0,0)
        self.panel = FortranEditorPanel(self)
        self.panel.compile_requested.connect(self.compile_requested)
        v.addWidget(self.panel)
    def append_log(self, l):        self.panel.append_log(l)
    def set_status(self, m, ok=None): self.panel.set_status(m, ok)
    def set_compiling(self, b):     self.panel.set_compiling(b)
    @property
    def log_box(self): return self.panel.log_box


# =============================================================================
#  Main Window
# =============================================================================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Working Group 2  --  Dispersion Compensation & CPA")
        self.resize(1540, 960)
        self._fort_worker   = None
        self._running_which = ''
        self._param_rows    = {}
        self._loaded        = {}
        self._tab_inner_widgets = []
        self._tab_layouts       = []
        self._build_ui()
        self._reset_params()

    # -------------------------------------------------------------------------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        root.addWidget(self._make_header())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter, stretch=1)
        splitter.addWidget(self._make_left_panel())

        self.tabs = QTabWidget()
        splitter.addWidget(self.tabs)
        splitter.setSizes([480, 1040])

        self._build_tab_overview()
        self._build_tab_dispersion()
        self._build_tab_pulse()
        self._build_tab_phase()
        self._build_tab_amplification()
        self._build_tab_spectrum()
        self._build_tab_whatif()
        self._build_tab_presets()
        self._build_tab_info()
        self._build_tab_log()

        root.addWidget(self._make_status_bar())

    # -- Header ----------------------------------------------------------------
    def _make_header(self):
        w = QWidget()
        w.setFixedHeight(50)
        w.setStyleSheet("background:#111c28; border-radius:6px;")
        h = QHBoxLayout(w)
        h.setContentsMargins(16, 4, 16, 4)
        t = QLabel("Working Group 2  --  Dispersion Compensation & CPA Simulator")
        t.setStyleSheet("color:#64c8ff; font-size:15px; font-weight:bold;")
        h.addWidget(t)
        h.addStretch()
        s = QLabel("dispersion.for + pulse.for + amp.for  |  PyQt6 + Fortran (g77)  |  Ultrafast Laser Science")
        s.setStyleSheet("color:#7090b0; font-size:10px;")
        h.addWidget(s)
        return w

    # -- Left panel ------------------------------------------------------------
    def _make_left_panel(self):
        outer = QWidget()
        outer.setMinimumWidth(450)
        outer.setMaximumWidth(540)
        v = QVBoxLayout(outer)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        # ---- Run buttons ------------------------------------------------
        run_grp = QGroupBox("Step-by-step workflow")
        rg = QVBoxLayout(run_grp)
        rg.setSpacing(5)

        step_style = "color:#506880; font-size:9px; padding:0 2px 3px 2px;"

        # Step 1
        rg.addWidget(QLabel("Step 1 — Optimise compressor (Psi2=0, Psi3=0):").setStyleSheet
                     if False else self._step_label("1", "Optimise compressor (zero Psi2, Psi3)"))
        row1 = QHBoxLayout()
        self.run_disp_btn = QPushButton("Run dispersion.for")
        self.run_disp_btn.setObjectName("run_btn")
        self.run_disp_btn.setToolTip(
            "Writes input.dat, compiles and runs dispersion.for.\n"
            "Powell minimiser adjusts gamcmp and lcomp to zero Psi2+Psi3.\n"
            "Output: results.dat")
        self.run_disp_btn.clicked.connect(lambda: self._run_fortran("dispersion"))
        row1.addWidget(self.run_disp_btn)
        self.load_disp_btn = QPushButton("Load results.dat")
        self.load_disp_btn.clicked.connect(self._load_results)
        row1.addWidget(self.load_disp_btn)
        rg.addLayout(row1)

        # Step 2
        rg.addWidget(self._step_label("2", "Calculate compressed pulse shape"))
        row2 = QHBoxLayout()
        self.run_pulse_btn = QPushButton("Run pulse.for")
        self.run_pulse_btn.setObjectName("run_btn")
        self.run_pulse_btn.setStyleSheet(
            "QPushButton#run_btn { background:#2a1a4a; border-color:#9060ff; color:#c8a0ff; }"
            "QPushButton#run_btn:hover { background:#3a2060; color:#fff; }")
        self.run_pulse_btn.setToolTip(
            "Needs results.dat (run Step 1 first).\n"
            "Output: pulse.dat (time vs intensity), phase.dat (spectral phase)")
        self.run_pulse_btn.clicked.connect(lambda: self._run_fortran("pulse"))
        row2.addWidget(self.run_pulse_btn)
        self.load_pulse_btn = QPushButton("Load pulse.dat")
        self.load_pulse_btn.clicked.connect(self._load_pulse)
        row2.addWidget(self.load_pulse_btn)
        rg.addLayout(row2)

        # Step 3
        rg.addWidget(self._step_label("3", "Simulate CPA amplification"))
        row3 = QHBoxLayout()
        self.run_amp_btn = QPushButton("Run amp.for")
        self.run_amp_btn.setObjectName("run_btn")
        self.run_amp_btn.setStyleSheet(
            "QPushButton#run_btn { background:#0a3a4a; border-color:#00b8c8; color:#00e8f8; }"
            "QPushButton#run_btn:hover { background:#0a4a5a; color:#fff; }")
        self.run_amp_btn.setToolTip(
            "Writes ampinput.dat, compiles and runs amp.for.\n"
            "Output: summary.dat (energy/BW per pass), intens.dat (spectrum evolution)")
        self.run_amp_btn.clicked.connect(lambda: self._run_fortran("amp"))
        row3.addWidget(self.run_amp_btn)
        self.load_amp_btn = QPushButton("Load summary.dat")
        self.load_amp_btn.clicked.connect(self._load_amp)
        row3.addWidget(self.load_amp_btn)
        rg.addLayout(row3)

        rst = QPushButton("Reset Parameters")
        rst.setObjectName("reset_btn")
        rst.clicked.connect(self._reset_params)
        rg.addWidget(rst)

        v.addWidget(run_grp)

        # ---- Parameter sub-tabs (consolidated, WG3 style) ----------------
        self.param_tabs = QTabWidget()
        self.param_tabs.setTabPosition(QTabWidget.TabPosition.North)

        def _build_tab(title, defs, accent):
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            inner = QWidget()
            vl = QVBoxLayout(inner)
            vl.setContentsMargins(6, 8, 6, 6)
            vl.setSpacing(2)
            scroll.setWidget(inner)
            first_sec = True
            for d in defs:
                if d[0] == "SEC":
                    if not first_sec:
                        vl.addSpacing(10)
                    hdr = QLabel(d[1])
                    hdr.setStyleSheet(
                        f"color:{accent}; font-weight:bold; font-size:11px;"
                        " border-bottom:1px solid #2e4a6a;"
                        " padding:4px 0 3px 2px;")
                    vl.addWidget(hdr)
                    first_sec = False
                    continue
                _, label, default, lo, hi, dec, unit, tip = d
                is_int = isinstance(default, int)
                row = ParamRow(d[0], label, default, lo, hi, dec, unit, tip,
                               is_int)
                row.value_changed.connect(self._param_changed)
                self._param_rows[d[0]] = row
                vl.addWidget(row)
            vl.addStretch()
            self._tab_inner_widgets.append(inner)
            self._tab_layouts.append(vl)
            self.param_tabs.addTab(scroll, title)

        _build_tab("Dispersion",    DISP_PARAMS, '#40c070')
        _build_tab("Amplification", AMP_PARAMS,  '#00c8d8')

        # Coloured dot icons + styled tab bar
        for _i, _hex in enumerate(['#40c070', '#00c8d8']):
            self.param_tabs.setTabIcon(_i, _make_dot_icon(_hex, size=10))
        self.param_tabs.tabBar().setObjectName("ptb")
        self.param_tabs.tabBar().setStyleSheet("""
            QTabBar#ptb::tab {
                background: #162030; padding: 8px 14px;
                border: 1px solid #2e4a6a; border-bottom: none;
                border-radius: 4px 4px 0 0; margin-right: 2px;
                font-weight: bold; font-size: 12px;
            }
            QTabBar#ptb::tab:selected { background: #1e2d40; }
            QTabBar#ptb::tab:first        { color: #40c070; }
            QTabBar#ptb::tab:first:selected
                { color: #60e090; background: #1e2d40; border-top: 3px solid #60e090; }
            QTabBar#ptb::tab:last         { color: #00c8d8; }
            QTabBar#ptb::tab:last:selected
                { color: #20e8f8; background: #1e2d40; border-top: 3px solid #20e8f8; }
        """)

        v.addWidget(self.param_tabs, stretch=3)

        # ---- Optimisation status box ------------------------------------
        self.opt_box = QLabel("--")
        self.opt_box.setStyleSheet(
            "background:#0a2030; border:1px solid #2e4a6a; border-radius:4px;"
            "padding:10px 12px; color:#a8e8ff; font-family:Consolas; font-size:12px;")
        self.opt_box.setWordWrap(True)
        self.opt_box.setMinimumHeight(72)
        v.addWidget(self.opt_box)
        self._update_opt_box()

        # ---- Fortran editor button --------------------------------------
        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color:#2e4a6a;"); v.addWidget(sep)

        self._fort_dialog = FortranDialog(self)
        self._fort_dialog.compile_requested.connect(self._compile_editor)

        fort_btn = QPushButton("Open Fortran Editor")
        fort_btn.setObjectName("compile_btn"); fort_btn.setFixedHeight(36)
        fort_btn.setStyleSheet(
            "QPushButton { background:#1e2a4a; border:1px solid #4a6aaa; "
            "color:#a8c8ff; font-size:12px; font-weight:bold; border-radius:5px; }"
            "QPushButton:hover { background:#2a3a60; color:#fff; border-color:#64c8ff; }")
        fort_btn.clicked.connect(self._open_fort_dialog)
        v.addWidget(fort_btn)
        return outer

    def _step_label(self, num, text):
        lbl = QLabel(f"  Step {num}:  {text}")
        lbl.setStyleSheet(
            "color:#64c8ff; font-size:10px; font-weight:bold; "
            "padding:4px 0 1px 0; border-top:1px solid #2e4a6a;")
        return lbl

    def _open_fort_dialog(self):
        self._fort_dialog.show(); self._fort_dialog.raise_()
        self._fort_dialog.activateWindow()

    # -- Plot tabs ------------------------------------------------------------
    def _build_tab_overview(self):
        """CPA system diagram + current optimisation results at a glance."""
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(10, 10, 10, 10)
        v.setSpacing(8)

        # System diagram (text-art)
        diag = QLabel()
        diag.setStyleSheet(
            "background:#0a1520; border:1px solid #2e4a6a; border-radius:6px; "
            "padding:14px 18px; font-family:Consolas; font-size:12px; color:#a8e8ff;")
        diag.setText(
            "  Oscillator          Stretcher           Regen. Amplifier              Compressor\n"
            "\n"
            "  ~20 fs   ---->   ~200 000 fs   ---->   x passes through   ---->   compressed pulse\n"
            "  1 nJ             (stretched 10000x)     Ti:Sa + KDP + BK7            near BW-limit\n"
            "\n"
            "  Goal:  optimise  gamcmp  and  lcomp  so that  Psi2 = 0  and  Psi3 = 0\n"
            "  Residual:  Psi4 (4th order)  ->  sets final pulse quality\n"
            "\n"
            "  Regenerative amplifier per pass:   Ti:Sa 2 cm x 2  |  KDP 2 cm x 2  |  BK7 0.5 cm x 2\n"
            "  Grating dispersion:  phi''(omega) = -lambda^3 * L / (pi * c^2 * d^2) * [...]^(-3/2)"
        )
        diag.setWordWrap(False)
        v.addWidget(diag)

        # Live status panel (filled after run)
        self.overview_status = QLabel(
            "Run dispersion.for to see optimised gamcmp, lcomp and residual Psi values here.")
        self.overview_status.setStyleSheet(
            "background:#0a2030; border:1px solid #2e4a6a; border-radius:6px;"
            "padding:14px 18px; color:#c8d8e8; font-size:13px;")
        self.overview_status.setWordWrap(True)
        v.addWidget(self.overview_status)

        # Mini 2-plot: Psi2 and Psi3 vs passes (filled after run)
        self.plot_overview = PlotCanvas(n_rows=1, n_cols=2)
        v.addWidget(self.plot_overview, stretch=1)

        self.tabs.addTab(w, "Overview")

    def _build_tab_dispersion(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        ctrl = QWidget(); ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl); ch.setContentsMargins(12, 6, 12, 6)
        lbl = QLabel("Highlight column:")
        lbl.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl)
        self.disp_col = QComboBox()
        for s in ["Psi2 (GDD, fs^2)", "Psi3 (TOD, fs^3)", "Psi4 (FOD, fs^4)",
                  "gamcmp (deg)", "lcomp (cm)"]:
            self.disp_col.addItem(s)
        self.disp_col.setFixedWidth(210)
        self.disp_col.currentIndexChanged.connect(self._replot_dispersion)
        ch.addWidget(self.disp_col)
        ch.addStretch()
        hint = QLabel("Top: selected column vs passes  |  Bottom: all Psi terms vs passes")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ch.addWidget(hint)
        v.addWidget(ctrl)

        self.plot_disp = PlotCanvas(n_rows=2, n_cols=1)
        v.addWidget(self.plot_disp, stretch=1)

        note = QLabel(
            "Psi2 (GDD) -> broadens the pulse symmetrically.   "
            "Psi3 (TOD) -> creates asymmetry / satellite pulses.   "
            "Psi4 (FOD) -> residual after optimisation -> sets final pulse duration.")
        note.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        note.setWordWrap(True)
        v.addWidget(note)
        self.tabs.addTab(w, "Dispersion (results.dat)")

    def _build_tab_pulse(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        self.plot_pulse = PlotCanvas(n_rows=1, n_cols=1)
        v.addWidget(self.plot_pulse)
        info = QLabel(
            "pulse.dat  --  Temporal pulse intensity after optimal compression at pass n2.   "
            "The FWHM shown is the compressed pulse duration.   "
            "Ideally close to the bandwidth-limited value tau_BL = 0.44 / Delta_nu.")
        info.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        info.setWordWrap(True)
        v.addWidget(info)
        self.tabs.addTab(w, "Pulse Shape (pulse.dat)")

    def _build_tab_phase(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        ctrl = QWidget(); ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl); ch.setContentsMargins(12, 6, 12, 6)
        lbl = QLabel("Show:")
        lbl.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl)
        self.phase_col = QComboBox()
        for s in ["Spectral intensity only", "Phase (Taylor expansion)",
                  "Phase (exact dispersion)", "Both phases overlaid"]:
            self.phase_col.addItem(s)
        self.phase_col.setFixedWidth(220)
        self.phase_col.currentIndexChanged.connect(self._replot_phase)
        ch.addWidget(self.phase_col)
        ch.addStretch()
        hint = QLabel("phase.dat  col1:delta-omega  col2:intensity  col3:phi_Taylor  col4:phi_exact")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ch.addWidget(hint)
        v.addWidget(ctrl)

        self.plot_phase = PlotCanvas(n_rows=2, n_cols=1)
        v.addWidget(self.plot_phase, stretch=1)

        note = QLabel(
            "Taylor phase: phi = (1/2)*Psi2*omega^2 + (1/6)*Psi3*omega^3 + (1/24)*Psi4*omega^4   |   "
            "Exact phase: calculated from actual refractive index dispersion of each component.   "
            "Agreement between the two curves validates the Taylor expansion truncation.")
        note.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        note.setWordWrap(True)
        v.addWidget(note)
        self.tabs.addTab(w, "Spectral Phase (phase.dat)")

    def _build_tab_amplification(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        v.setSpacing(4)

        self.plot_amp = PlotCanvas(n_rows=2, n_cols=2)
        v.addWidget(self.plot_amp, stretch=1)

        self.tabs.addTab(w, "Amplification (summary.dat)")

    def _build_tab_spectrum(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        ctrl = QWidget(); ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl); ch.setContentsMargins(12, 6, 12, 6)
        lbl = QLabel("Highlight pass:")
        lbl.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl)
        self.intens_pass_spin = QSpinBox()
        self.intens_pass_spin.setRange(1, 50); self.intens_pass_spin.setValue(1)
        self.intens_pass_spin.setFixedWidth(64); self.intens_pass_spin.setFixedHeight(30)
        self.intens_pass_spin.setStyleSheet("font-size:13px; font-weight:bold; color:#64c8ff;")
        self.intens_pass_spin.valueChanged.connect(self._replot_spectrum)
        ch.addWidget(self.intens_pass_spin)
        ch.addStretch()
        hint = QLabel("intens.dat  -- spectral evolution across all amplification passes (gain narrowing visible)")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ch.addWidget(hint)
        v.addWidget(ctrl)

        self.plot_spec = PlotCanvas(n_rows=1, n_cols=1)
        v.addWidget(self.plot_spec, stretch=1)

        note = QLabel(
            "Gain narrowing: the Ti:Sa emission cross-section sigma(lambda) peaks near 800 nm "
            "and falls off at the wings. After many passes, the spectral bandwidth narrows, "
            "which increases the bandwidth-limited pulse duration.")
        note.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        note.setWordWrap(True)
        v.addWidget(note)
        self.tabs.addTab(w, "Spectrum Evolution (intens.dat)")

    # =========================================================================
    #  What-If / Explorer tab
    # =========================================================================
    def _build_tab_whatif(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        # ---- header ----------------------------------------------------------
        hdr = QWidget()
        hdr.setStyleSheet("background:#0a1520; border-radius:6px;")
        hh = QHBoxLayout(hdr); hh.setContentsMargins(14, 6, 14, 6)
        hl = QLabel("What-If Explorer  --  adjust parameters and see the pulse shape instantly (pure Python)")
        hl.setStyleSheet("color:#64c8ff; font-size:12px; font-weight:bold;")
        hh.addWidget(hl)
        hh.addStretch()
        sync_btn = QPushButton("Sync all from results.dat")
        sync_btn.setFixedHeight(28)
        sync_btn.setStyleSheet(
            "QPushButton { background:#0a2030; border:1px solid #2e5a8a; color:#a8d8ff; "
            "font-size:10px; border-radius:4px; padding:2px 12px; }"
            "QPushButton:hover { background:#1e3a5a; color:#fff; border-color:#64c8ff; }")
        sync_btn.setToolTip("Load Psi2, Psi3, Psi4 from results.dat at the current n2 pass.")
        sync_btn.clicked.connect(self._sync_whatif_from_results)
        hh.addWidget(sync_btn)
        rst_btn = QPushButton("Reset")
        rst_btn.setFixedHeight(28)
        rst_btn.setStyleSheet(
            "QPushButton { background:#2a1a1a; border:1px solid #6a3030; color:#c86060; "
            "font-size:10px; border-radius:4px; padding:2px 12px; }"
            "QPushButton:hover { background:#3a2020; color:#ff8080; }")
        rst_btn.clicked.connect(self._reset_whatif)
        hh.addWidget(rst_btn)
        v.addWidget(hdr)

        # ---- main splitter: left params | right plot -------------------------
        split = QSplitter(Qt.Orientation.Horizontal)
        v.addWidget(split, stretch=1)

        # -- left: parameter panels --
        left = QWidget()
        left.setMinimumWidth(320)
        left.setMaximumWidth(420)
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        lv.setSpacing(6)

        def _grp(title):
            g = QGroupBox(title)
            gl = QVBoxLayout(g)
            gl.setSpacing(3)
            lv.addWidget(g)
            return gl

        # Dispersion group
        dg = _grp("Spectral Phase  (Taylor expansion)")
        self.wi_psi2 = ParamRow("wi_psi2", "Psi2",      0.,   -3e7,  3e7, 0, "fs^2",
            "GDD: symmetric broadening. Optimizer zeros this -> should be 0.")
        self.wi_psi3 = ParamRow("wi_psi3", "Psi3",      0.,   -3e8,  3e8, 0, "fs^3",
            "TOD: asymmetric broadening + satellite pulse. Optimizer zeros this -> should be 0.")
        self.wi_psi4 = ParamRow("wi_psi4", "Psi4", 766650.,  -3e9,  3e9, 0, "fs^4",
            "FOD: residual after optimisation. Cannot be cancelled with 2 free parameters.")
        for row in (self.wi_psi2, self.wi_psi3, self.wi_psi4):
            dg.addWidget(row)
            row.value_changed.connect(lambda *_: self._update_whatif())
        dg.addStretch()

        # Compressor geometry group
        cg = _grp("Compressor Geometry")
        note_c = QLabel(
            "These sliders let you explore how the grating parameters affect the pulse.\n"
            "They compute an approximate GDD/TOD/FOD from grating equations\n"
            "and add it on top of the Psi values above.")
        note_c.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        note_c.setWordWrap(True)
        cg.addWidget(note_c)
        self.wi_gamcmp  = ParamRow("wi_gamcmp", "Angle",    23.0,  5., 60., 1, "deg",
            "Compressor grating incidence angle (gamcmp). Directly controls GDD and TOD.")
        self.wi_lcomp   = ParamRow("wi_lcomp",  "Sep.",     53.5,  1., 300., 1, "cm",
            "Compressor grating separation (lcomp). Scales GDD, TOD, FOD linearly.")
        self.wi_grooves = ParamRow("wi_grooves","Lines/mm",1200.,300.,3600., 0, "l/mm",
            "Compressor grating groove density. Higher = stronger dispersion per cm.")
        for row in (self.wi_gamcmp, self.wi_lcomp, self.wi_grooves):
            cg.addWidget(row)
            row.value_changed.connect(lambda *_: self._update_whatif_geom())
        cg.addStretch()

        # Pulse spectrum group
        sg = _grp("Seed Pulse")
        self.wi_bw = ParamRow("wi_bw", "BW", 20., 5., 50., 1, "nm",
            "Spectral bandwidth (FWHM, nm). Sets the bandwidth-limited pulse duration.")
        sg.addWidget(self.wi_bw)
        self.wi_bw.value_changed.connect(lambda *_: self._update_whatif())
        sg.addStretch()

        lv.addStretch()
        split.addWidget(left)

        # -- right: plot + info --
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.setSpacing(4)
        self.plot_whatif = PlotCanvas(n_rows=1, n_cols=1)
        rv.addWidget(self.plot_whatif, stretch=1)
        self.wi_info_lbl = QLabel("")
        self.wi_info_lbl.setStyleSheet(
            "background:#0a1520; color:#a8e8ff; font-size:10px; font-family:Consolas; "
            "padding:6px 10px; border-radius:4px;")
        self.wi_info_lbl.setWordWrap(True)
        rv.addWidget(self.wi_info_lbl)
        split.addWidget(right)
        split.setSizes([360, 900])

        self.tabs.addTab(w, "What-If")

        # initial draw
        self._update_whatif()

    def _build_tab_presets(self):
        w = QWidget()
        outer_v = QVBoxLayout(w)
        outer_v.setContentsMargins(10, 10, 10, 10)
        outer_v.setSpacing(8)

        hdr = QLabel("Quick Presets  --  Study Questions")
        hdr.setStyleSheet("color:#64c8ff; font-size:13px; font-weight:bold;")
        outer_v.addWidget(hdr)

        sub = QLabel(
            "Load a preset to change parameters, then click Run dispersion.for. "
            "Compare Psi2/3/4 and pulse duration across presets.")
        sub.setStyleSheet("color:#7090b0; font-size:10px;")
        outer_v.addWidget(sub)

        def _section(title):
            lbl = QLabel(title)
            lbl.setStyleSheet(
                "color:#64c8ff; font-size:11px; font-weight:bold; "
                "padding:6px 0 2px 0; border-bottom:1px solid #2e4a6a;")
            outer_v.addWidget(lbl)

        _section("Pass count variation  (how does Psi4 residual change?)")
        row_w = QWidget(); rh = QHBoxLayout(row_w); rh.setContentsMargins(0,0,0,0); rh.setSpacing(6)
        for title, detail, params in PRESETS[:3]:
            btn = QPushButton(f"{title}\n{detail}")
            btn.setObjectName("preset_btn"); btn.setFixedHeight(52)
            pc = dict(params)
            btn.clicked.connect(lambda _, p=pc: self._apply_preset(p))
            rh.addWidget(btn)
        rh.addStretch(); outer_v.addWidget(row_w)

        _section("Grating groove density  (stronger / weaker angular dispersion)")
        row_w2 = QWidget(); rh2 = QHBoxLayout(row_w2); rh2.setContentsMargins(0,0,0,0); rh2.setSpacing(6)
        for title, detail, params in PRESETS[3:5]:
            btn = QPushButton(f"{title}\n{detail}")
            btn.setObjectName("preset_btn"); btn.setFixedHeight(52)
            pc = dict(params)
            btn.clicked.connect(lambda _, p=pc: self._apply_preset(p))
            rh2.addWidget(btn)
        rh2.addStretch(); outer_v.addWidget(row_w2)

        _section("Stretcher separation  (pulse stretch factor)")
        row_w3 = QWidget(); rh3 = QHBoxLayout(row_w3); rh3.setContentsMargins(0,0,0,0); rh3.setSpacing(6)
        for title, detail, params in PRESETS[5:]:
            btn = QPushButton(f"{title}\n{detail}")
            btn.setObjectName("preset_btn"); btn.setFixedHeight(52)
            pc = dict(params)
            btn.clicked.connect(lambda _, p=pc: self._apply_preset(p))
            rh3.addWidget(btn)
        rh3.addStretch(); outer_v.addWidget(row_w3)

        note = QLabel(
            "After loading a preset, click Run dispersion.for (Step 1) on the left panel.  "
            "Then Run pulse.for (Step 2) to see the compressed pulse shape.  "
            "Compare FWHM across presets to understand how each parameter affects compression quality.")
        note.setStyleSheet("color:#506880; font-size:9px; padding:4px 2px;")
        note.setWordWrap(True)
        outer_v.addWidget(note)
        outer_v.addStretch()
        self.tabs.addTab(w, "Presets")

    def _build_tab_info(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        txt = QTextEdit(); txt.setReadOnly(True); txt.setFont(QFont("Segoe UI", 10))
        txt.setHtml(self._info_html()); v.addWidget(txt)
        self.tabs.addTab(w, "Info")

    def _build_tab_log(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 6, 6, 6)
        self.log_text = QTextEdit(); self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9)); v.addWidget(self.log_text)
        self.tabs.addTab(w, "Log")

    # -- Status bar -----------------------------------------------------------
    def _make_status_bar(self):
        bar = QWidget(); bar.setFixedHeight(32)
        bar.setStyleSheet("background:#111c28; border-radius:4px;")
        h = QHBoxLayout(bar); h.setContentsMargins(10, 2, 10, 2)
        self.status_lbl = QLabel("Ready.  Start with Step 1: Run dispersion.for.")
        self.status_lbl.setStyleSheet("color:#7090b0;")
        h.addWidget(self.status_lbl); h.addStretch()
        self.progress = QProgressBar(); self.progress.setFixedWidth(200); self.progress.setValue(0)
        h.addWidget(self.progress)
        return bar

    # =========================================================================
    #  Parameter logic
    # =========================================================================
    def _reset_params(self):
        for defs in (DISP_PARAMS, AMP_PARAMS):
            for d in defs:
                if d[0] == "SEC": continue
                if d[0] in self._param_rows:
                    self._param_rows[d[0]].set_value(d[2])
        self._update_opt_box()

    def _param_changed(self, name, value):
        self._update_opt_box()

    def _get(self, key):
        if key in self._param_rows:
            return self._param_rows[key].get_value()
        defaults = {d[0]: d[2] for d in DISP_PARAMS + AMP_PARAMS if d[0] != "SEC"}
        return defaults.get(key, 0.0)

    def _update_opt_box(self):
        try:
            gstr  = self._get('gratingstr')
            gcmp  = self._get('gratingcmp')
            gam   = self._get('gamstr')
            lstr  = self._get('lstretch')
            n1    = int(self._get('n1'))
            n2    = int(self._get('n2'))
            # grating equation diffraction angle at 800 nm
            lam   = 800e-7   # cm
            d_str = 0.1 / gstr if gstr > 0 else 1.0   # cm (grating period)
            d_cmp = 0.1 / gcmp if gcmp > 0 else 1.0
            sin_b_str = lam / d_str - math.sin(math.radians(gam))
            # GDD estimate: phi'' ~ lambda^3 * L / (pi * c^2 * d^2) (rough)
            c_cm  = 3e10  # cm/s
            lam_cm = lam
            gdd_rough = lam_cm**3 * lstr / (math.pi * c_cm**2 * d_str**2) * 1e28
            # crystal path per pass: Ti:Sa 4cm, KDP 4cm, BK7 1cm
            tisa_cm = 4.0 * n2
            kdp_cm  = 4.0 * n2
            bk7_cm  = 1.0 * n2
            self.opt_box.setText(
                f"<b>Stretcher GDD (rough)</b>: {gdd_rough:.0f} fs^2 for L={lstr:.0f} cm<br>"
                f"<b>Crystal path</b> at n2={n2}: Ti:Sa {tisa_cm:.0f} cm | "
                f"KDP {kdp_cm:.0f} cm | BK7 {bk7_cm:.0f} cm<br>"
                f"<b>Two free parameters</b>: gamcmp (deg) and lcomp (cm) "
                f"-> zero Psi2 and Psi3<br>"
                f"<b>Residual</b>: Psi4 sets final pulse quality"
            )
        except Exception:
            pass

    # =========================================================================
    #  Write input files
    # =========================================================================
    def _write_disp_input(self):
        path = os.path.join(_DISP_DIR, 'input.dat')
        lines = [
            f"{self._get('gratingstr'):.1f}\t\t% stretcher grating, lines/mm",
            f"{self._get('gratingcmp'):.1f}\t\t% compressor grating, lines/mm",
            f"{self._get('gamstr'):.1f}\t\t% angle of incidence, stretcher grating, degrees",
            f"{self._get('gamcmp'):.1f}\t\t% angle of incidence, compressor grating -- fit parameter",
            f"{self._get('lstretch'):.1f}\t \t% distance between stretcher gratings, cm",
            f"{self._get('lcomp'):.1f}\t\t% distance between compressor gratings -- fit parameter",
            f"{int(self._get('n1'))}\t\t% total number of passes",
            f"{int(self._get('n2'))}\t\t% number of passes for which pulse shape should be exported",
        ]
        with open(path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        self._log(f"Wrote {path}")

    def _write_amp_input(self):
        path = os.path.join(_AMP_DIR, 'ampinput.dat')
        central  = self._get('central')
        duration = self._get('duration')
        eseed    = self._get('energyseed') * 1e-9   # nJ → J
        aseed    = self._get('areaseed')
        epump    = self._get('energypump')
        apump    = self._get('areapump')
        npasses  = int(self._get('Nofpasses'))
        loss     = self._get('loss')
        lines = [
            f"   {central:.3f}    {duration:.3f}",
            f"  {eseed:.3e}    {aseed:.6f}",
            f"  {epump:.3e}    {apump:.6f}",
            f"   {npasses}",
            f"     {loss:.2f}",
            "",
            "Central wavelength & pulse duration (nm; fsec)",
            "Pulsenergy-in & area (J, cm**2)",
            "Stored energy & Number of passes   (J/cm**2, N)",
            "Loss per pass",
        ]
        with open(path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        self._log(f"Wrote {path}")

    # =========================================================================
    #  Fortran run logic
    # =========================================================================
    def _run_fortran(self, which):
        if self._fort_worker and self._fort_worker.isRunning():
            QMessageBox.information(self, "Busy", "A Fortran job is already running.")
            return
        os.makedirs(_OUT_DIR, exist_ok=True)

        if which == "dispersion":
            try: self._write_disp_input()
            except Exception as e:
                QMessageBox.warning(self, "Error writing input.dat", str(e)); return
            src = os.path.join(_DISP_DIR, "dispersion.for")
            work = _DISP_DIR; exe = "dispersion.exe"
            self._set_running(self.run_disp_btn, True)

        elif which == "pulse":
            if not os.path.exists(os.path.join(_DISP_DIR, 'results.dat')):
                QMessageBox.warning(self, "Missing file",
                    "results.dat not found in Dispersion Software/.\n"
                    "Run Step 1 (dispersion.for) first."); return
            src = os.path.join(_DISP_DIR, "pulse.for")
            work = _DISP_DIR; exe = "pulse.exe"
            self._set_running(self.run_pulse_btn, True)

        elif which == "amp":
            try: self._write_amp_input()
            except Exception as e:
                QMessageBox.warning(self, "Error writing ampinput.dat", str(e)); return
            src = os.path.join(_AMP_DIR, "amp.for")
            work = _AMP_DIR; exe = "amp.exe"
            self._set_running(self.run_amp_btn, True)
        else:
            return

        self._running_which = which
        self.progress.setValue(10)
        self.status_lbl.setText(f"Running {which}.for ...")
        self._log(f"--- Starting {which}.for ---")

        self._fort_worker = FortranWorker(src, work, exe_name=exe)
        self._fort_worker.log_line.connect(self._log)
        self._fort_worker.finished.connect(self._fort_done)
        self._fort_worker.start()

    def _compile_editor(self, source_path):
        if self._fort_worker and self._fort_worker.isRunning():
            QMessageBox.information(self, "Busy", "A Fortran job is already running."); return
        work = os.path.dirname(source_path)
        exe  = os.path.splitext(os.path.basename(source_path))[0] + ".exe"
        self._fort_dialog.log_box.clear()
        self._fort_dialog.set_compiling(True)
        self._fort_dialog.set_status("Compiling...")
        self._running_which = "editor"
        self._fort_worker = FortranWorker(source_path, work, exe_name=exe)
        self._fort_worker.log_line.connect(self._fort_dialog.append_log)
        self._fort_worker.log_line.connect(self._log)
        self._fort_worker.finished.connect(self._fort_done)
        self._fort_worker.start()

    def _fort_done(self, ok, msg):
        which = self._running_which
        self.progress.setValue(100 if ok else 0)
        self.status_lbl.setText(("Done: " if ok else "Error: ") + msg.split('\n')[0])
        self._log(("OK: " if ok else "FAIL: ") + msg)

        if which == "dispersion":
            self._set_running(self.run_disp_btn, False)
            if ok: self._auto_load("results")
        elif which == "pulse":
            self._set_running(self.run_pulse_btn, False)
            if ok: self._auto_load("pulse"); self._auto_load("phase")
        elif which == "amp":
            self._set_running(self.run_amp_btn, False)
            if ok: self._auto_load("summary"); self._auto_load("intens")
        elif which == "editor":
            self._fort_dialog.set_compiling(False)
            self._fort_dialog.set_status(
                ("OK: " if ok else "FAIL: ") + msg.split('\n')[0], ok)

        if not ok:
            for i in range(self.tabs.count()):
                if "Log" in self.tabs.tabText(i):
                    self.tabs.setCurrentIndex(i); break

    def _set_running(self, btn, busy):
        btn.setEnabled(not busy)
        if busy: btn._orig = btn.text(); btn.setText("Running...")
        else:    btn.setText(getattr(btn, '_orig', btn.text()))

    # =========================================================================
    #  Output loading
    # =========================================================================
    def _find(self, fname):
        for folder in (_DISP_DIR, _AMP_DIR, _OUT_DIR):
            p = os.path.join(folder, fname)
            if os.path.exists(p): return p
        return None

    def _auto_load(self, key):
        try: self._do_load(key)
        except Exception as e: self._log(f"Auto-load {key} failed: {e}")

    def _load_results(self):
        try: self._do_load("results")
        except Exception as e: QMessageBox.warning(self, "Load error", str(e))

    def _load_pulse(self):
        try: self._do_load("pulse"); self._do_load("phase")
        except Exception as e: QMessageBox.warning(self, "Load error", str(e))

    def _load_amp(self):
        try: self._do_load("summary"); self._do_load("intens")
        except Exception as e: QMessageBox.warning(self, "Load error", str(e))

    def _do_load(self, key):
        fname_map = {"results":"results.dat","pulse":"pulse.dat",
                     "phase":"phase.dat","summary":"summary.dat","intens":"intens.dat"}
        fname = fname_map.get(key, key + ".dat")
        path  = self._find(fname)
        if path is None:
            raise FileNotFoundError(f"{fname} not found")

        skip = 1 if key in ("results", "summary") else 0
        data = np.loadtxt(path, comments='#', skiprows=skip)
        self._loaded[key] = data
        self._log(f"Loaded {fname} from {path}  shape={data.shape}")

        if   key == "results": self._plot_dispersion(); self._plot_overview(); self._goto_tab("Dispersion")
        elif key == "pulse":   self._plot_pulse();      self._update_whatif(); self._goto_tab("Pulse Shape")
        elif key == "phase":   self._plot_phase()
        elif key == "summary": self._plot_amplification(); self._goto_tab("Amplification")
        elif key == "intens":  self._plot_spectrum();   self._goto_tab("Spectrum Evolution")

    # =========================================================================
    #  Plotting
    # =========================================================================
    def _goto_tab(self, name_fragment):
        """Switch to the first tab whose text contains name_fragment."""
        for i in range(self.tabs.count()):
            if name_fragment.lower() in self.tabs.tabText(i).lower():
                self.tabs.setCurrentIndex(i)
                return

    def _plot_overview(self):
        data = self._loaded.get('results')
        if data is None: return
        if data.ndim == 1: data = data.reshape(1, -1)
        passes = data[:, 0]

        # update status text
        last = data[-1]
        n2 = int(self._get('n2'))
        # find row closest to n2
        idx = int(np.argmin(np.abs(passes - n2)))
        row = data[idx]
        self.overview_status.setText(
            f"<b>Optimisation result at pass n2 = {int(row[0])}:</b><br>"
            f"  gamcmp = <b>{row[1]:.4f} deg</b>  |  "
            f"  lcomp  = <b>{row[2]:.4f} cm</b><br>"
            f"  Psi2 (GDD) = <b>{row[3]:.4f} fs^2</b>  (target: 0)  |  "
            f"  Psi3 (TOD) = <b>{row[4]:.4f} fs^3</b>  (target: 0)<br>"
            f"  Psi4 (FOD) = <b>{row[5]:.4f} fs^4</b>  (residual -- limits pulse quality)"
            if data.shape[1] > 5 else
            f"<b>At pass {int(row[0])}:</b>  gamcmp={row[1]:.4f} deg  lcomp={row[2]:.4f} cm  "
            f"Psi2={row[3]:.4f}  Psi3={row[4]:.4f}"
        )

        self.plot_overview.clear_all()
        ax_psi2, ax_psi3 = self.plot_overview.axes

        if data.shape[1] > 3:
            ax_psi2.plot(passes, data[:, 3], color='#64c8ff', lw=1.8, marker='o', ms=4)
            ax_psi2.axhline(0, color='#ffb830', lw=1.0, ls='--', label='target = 0')
            ax_psi2.set_xlabel('Number of passes', fontsize=10)
            ax_psi2.set_ylabel('Psi2 (fs^2)', fontsize=10)
            ax_psi2.set_title('GDD (Psi2) after optimisation', color='#64c8ff', fontsize=11)
            ax_psi2.legend(fontsize=8)

        if data.shape[1] > 4:
            ax_psi3.plot(passes, data[:, 4], color='#ff9040', lw=1.8, marker='s', ms=4)
            ax_psi3.axhline(0, color='#ffb830', lw=1.0, ls='--', label='target = 0')
            ax_psi3.set_xlabel('Number of passes', fontsize=10)
            ax_psi3.set_ylabel('Psi3 (fs^3)', fontsize=10)
            ax_psi3.set_title('TOD (Psi3) after optimisation', color='#ff9060', fontsize=11)
            ax_psi3.legend(fontsize=8)

        self.plot_overview.fig.tight_layout()
        self.plot_overview.draw()

    def _plot_dispersion(self):
        data = self._loaded.get('results')
        if data is None: return
        if data.ndim == 1: data = data.reshape(1, -1)
        passes = data[:, 0]
        self.plot_disp.clear_all()
        ax1, ax2 = self.plot_disp.axes

        col_idx = self.disp_col.currentIndex()
        col_map = {0:3, 1:4, 2:5, 3:1, 4:2}
        labels  = ["Psi2 (fs^2)", "Psi3 (fs^3)", "Psi4 (fs^4)", "gamcmp (deg)", "lcomp (cm)"]
        colors  = ['#64c8ff','#ff9040','#40ff90','#ffb830','#c080ff']
        ci = col_map.get(col_idx, 3)
        if ci < data.shape[1]:
            ax1.plot(passes, data[:, ci], color=colors[col_idx], lw=1.5, marker='o', ms=4)
            ax1.axhline(0, color='#506880', lw=0.8, ls='--')
            ax1.set_xlabel('Number of passes', fontsize=11)
            ax1.set_ylabel(labels[col_idx], fontsize=11)
            ax1.set_title(f'{labels[col_idx]} vs passes  (results.dat)', color='#64c8ff')
            # vertical line at n2
            n2 = self._get('n2')
            ax1.axvline(n2, color='#ffb830', lw=1.0, ls=':', label=f'n2 = {int(n2)}')
            ax1.legend(fontsize=8)

        if data.shape[1] > 4:
            ax2.plot(passes, data[:, 3], color='#64c8ff', lw=1.5, marker='o', ms=3, label='Psi2 (GDD)')
            ax2.plot(passes, data[:, 4], color='#ff9040', lw=1.5, marker='s', ms=3, label='Psi3 (TOD)')
            if data.shape[1] > 5:
                ax2.plot(passes, data[:, 5], color='#40ff90', lw=1.5, marker='^', ms=3, label='Psi4 (FOD)')
            ax2.axhline(0, color='#506880', lw=0.8, ls='--')
            ax2.axvline(self._get('n2'), color='#ffb830', lw=1.0, ls=':')
            ax2.set_xlabel('Number of passes', fontsize=11)
            ax2.set_ylabel('Spectral phase (fs^n)', fontsize=11)
            ax2.set_title('All dispersion terms  (orange line = export pass n2)', color='#64c8ff')
            ax2.legend(fontsize=9)

        self.plot_disp.fig.tight_layout()
        self.plot_disp.draw()

    def _replot_dispersion(self):
        if self._loaded.get('results') is not None: self._plot_dispersion()

    def _plot_pulse(self):
        data = self._loaded.get('pulse')
        if data is None: return
        if data.ndim == 1: data = data.reshape(1, -1)
        self.plot_pulse.clear_all()
        ax = self.plot_pulse.axes[0]
        t = data[:, 0]; I = data[:, 1]
        ax.plot(t, I, color='#64c8ff', lw=1.5)
        ax.fill_between(t, I, alpha=0.20, color='#64c8ff')
        ax.set_xlabel('Time (fs)', fontsize=11)
        ax.set_ylabel('Intensity (norm.)', fontsize=11)
        ax.set_title(f'Compressed pulse shape at pass n2 = {int(self._get("n2"))}  (pulse.dat)',
                     color='#64c8ff')
        # FWHM
        half = 0.5 * np.max(I)
        above = t[I >= half]
        if len(above) >= 2:
            fwhm = above[-1] - above[0]
            ax.axhline(half, color='#ffb830', lw=1.0, ls='--',
                       label=f'FWHM = {fwhm:.1f} fs')
            ax.axhspan(0, half, alpha=0.06, color='#ffb830')
            ax.legend(fontsize=10)
        # bandwidth-limited estimate (20 nm BW at 800 nm)
        bw_nm  = 20.0
        lam_nm = 800.0
        c_nm_fs = 3e-4      # nm/fs (speed of light)
        tau_bl  = 0.44 * lam_nm**2 / (c_nm_fs * bw_nm) / lam_nm
        # simpler: 0.44 / (BW in THz); BW ~ c*dl/l^2
        bw_THz = 3e5 * bw_nm / lam_nm**2   # THz
        tau_bl2 = 0.44 / bw_THz             # fs (Gaussian TBP)
        ax.text(0.98, 0.96, f'BW-limit (20 nm, Gaussian): {tau_bl2:.1f} fs',
                transform=ax.transAxes, fontsize=9, color='#7090b0',
                ha='right', va='top')
        self.plot_pulse.draw()

    # =========================================================================
    #  What-If Explorer (pure Python / numpy)
    # =========================================================================
    def _grating_psi(self, lam_nm, grooves_per_mm, gamma_deg, L_cm):
        """
        Compute double-pass grating compressor dispersion.
        Uses SI units internally, converts to fs^n at the end.
        Sign: compressor gives negative Psi2 (negative GDD).
        """
        c   = 3e8                       # m/s
        lam = lam_nm * 1e-9             # m
        d   = 1e-3 / grooves_per_mm     # m  (grating period)
        g   = math.radians(gamma_deg)
        L   = L_cm * 1e-2               # m

        sin_b = lam / d - math.sin(g)
        if abs(sin_b) >= 1.0:
            return 0.0, 0.0, 0.0        # invalid geometry
        cos_b = math.sqrt(1.0 - sin_b**2)
        om0   = 2.0 * math.pi * c / lam   # rad/s

        # GDD single pass [s^2]
        psi2_s = -(lam**3 * L) / (math.pi * c**2 * d**2 * cos_b**3)
        # TOD single pass [s^3]
        psi3_s = psi2_s * (3.0 / om0) * (sin_b + math.sin(g)) / cos_b**2
        # FOD single pass [s^4]
        psi4_s = psi3_s * (4.0 / om0) * (
            (sin_b + math.sin(g))**2 / cos_b**2 + 1.0) / 3.0

        # double pass, convert s^n -> fs^n
        return (2.0 * psi2_s * 1e30,
                2.0 * psi3_s * 1e45,
                2.0 * psi4_s * 1e60)

    def _compute_whatif_pulse(self, psi2, psi3, psi4, bw_nm, lam_nm=800.0):
        """
        Return (t_fs, I_norm) for a Gaussian spectrum with given spectral phase.
        Direct time-domain grid: dt=1 fs, N=8192 pts -> window +-4096 fs.
        c = 299.8 nm/fs (correct speed of light).
        """
        c     = 299.8                            # nm/fs
        N     = 8192
        dt    = 1.0                              # fs/sample
        t     = (np.arange(N) - N // 2) * dt    # centred time axis [fs]

        # Frequency axis (rad/fs), centred
        dw    = 2.0 * math.pi / (N * dt)        # rad/fs per bin
        omega = (np.arange(N) - N // 2) * dw

        # Gaussian amplitude spectrum — intensity FWHM = dom_fwhm
        dom_fwhm = 2.0 * math.pi * c * bw_nm / lam_nm**2
        sigma_w  = dom_fwhm / (2.0 * math.sqrt(2.0 * math.log(2.0)))
        E_w = np.exp(-omega**2 / (2.0 * sigma_w**2))

        # Spectral phase (Taylor expansion)
        phi = (0.5        * psi2 * omega**2
               + (1./6.)  * psi3 * omega**3
               + (1./24.) * psi4 * omega**4)

        # IFFT: ifftshift puts DC at index 0, fftshift re-centres the result
        E_t = np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(E_w * np.exp(1j * phi))))
        I_t = np.abs(E_t)**2
        if np.max(I_t) > 0:
            I_t /= np.max(I_t)

        mask = np.abs(t) <= 600.0
        return t[mask], I_t[mask]

    def _update_whatif_geom(self, *_):
        """Geometry slider changed: recompute Psi values and redraw — no signal cascade."""
        try:
            gam = self.wi_gamcmp.get_value()
            lc  = self.wi_lcomp.get_value()
            grv = self.wi_grooves.get_value()
            p2, p3, p4 = self._grating_psi(800.0, grv, gam, lc)
            # Block value_changed signals while updating Psi rows to avoid recursion
            for row in (self.wi_psi2, self.wi_psi3, self.wi_psi4):
                row.blockSignals(True)
            self.wi_psi2.set_value(max(-3e7, min(3e7, p2)))
            self.wi_psi3.set_value(max(-3e8, min(3e8, p3)))
            self.wi_psi4.set_value(max(-3e9, min(3e9, p4)))
            for row in (self.wi_psi2, self.wi_psi3, self.wi_psi4):
                row.blockSignals(False)
        except Exception:
            pass
        self._update_whatif()

    def _update_whatif(self, *_):
        """Recompute and redraw the what-if preview."""
        psi2 = self.wi_psi2.get_value()
        psi3 = self.wi_psi3.get_value()
        psi4 = self.wi_psi4.get_value()
        bw   = self.wi_bw.get_value()

        try:
            t, I = self._compute_whatif_pulse(psi2, psi3, psi4, bw)
        except Exception:
            return

        self.plot_whatif.clear_all()
        ax = self.plot_whatif.axes[0]

        # real pulse overlay (if loaded)
        real = self._loaded.get('pulse')
        if real is not None and real.ndim == 2:
            ax.plot(real[:, 0], real[:, 1], color='#3a6a9a', lw=1.4,
                    ls='--', alpha=0.7, label='pulse.dat (Fortran)')

        ax.plot(t, I, color='#64c8ff', lw=1.8, label='What-If (Python)')
        ax.fill_between(t, I, alpha=0.15, color='#64c8ff')

        # FWHM
        above = t[I >= 0.5]
        fwhm_str = "--"
        fwhm_val = None
        if len(above) >= 2:
            fwhm_val = above[-1] - above[0]
            fwhm_str = f"{fwhm_val:.1f} fs"
            ax.axhline(0.5, color='#ffb830', lw=0.9, ls='--',
                       label=f'FWHM = {fwhm_str}')

        bw_per_fs = 299.8 * bw / 800.0**2   # 1/fs  (c=299.8 nm/fs)
        tau_bl    = 0.44 / bw_per_fs         # fs

        ax.set_xlabel('Time (fs)', fontsize=11)
        ax.set_ylabel('Intensity (norm.)', fontsize=11)
        parts = []
        if abs(psi2) > 1:  parts.append(f"Psi2={psi2:.0f}")
        if abs(psi3) > 1:  parts.append(f"Psi3={psi3:.0f}")
        if abs(psi4) > 1:  parts.append(f"Psi4={psi4:.0f}")
        ax.set_title("What-If:  " + ("  ".join(parts) if parts else "BW-limited  (all Psi = 0)"),
                     color='#a8d8ff', fontsize=11)
        ax.legend(fontsize=9)

        ratio_str = f"{fwhm_val/tau_bl:.2f}x" if fwhm_val else "--"
        self.wi_info_lbl.setText(
            f"FWHM = {fwhm_str}   |   BW-limit ({bw:.0f} nm) = {tau_bl:.1f} fs   "
            f"|   Ratio = {ratio_str} BW-limit\n"
            f"Psi2 = {psi2:.0f} fs^2     Psi3 = {psi3:.0f} fs^3     Psi4 = {psi4:.0f} fs^4"
        )

        self.plot_whatif.fig.tight_layout()
        self.plot_whatif.draw()

    def _sync_whatif_from_results(self):
        """Sync Psi2, Psi3, Psi4 and gamcmp/lcomp from results.dat at pass n2."""
        data = self._loaded.get('results')
        if data is None:
            self.wi_info_lbl.setText("No results.dat loaded yet — run dispersion.for first.")
            return
        if data.ndim == 1:
            data = data.reshape(1, -1)
        n2     = int(self._get('n2'))
        passes = data[:, 0]
        idx    = int(np.argmin(np.abs(passes - n2)))
        row    = data[idx]
        if data.shape[1] > 5:
            self.wi_psi2.set_value(max(-3e7, min(3e7, float(row[3]))))
            self.wi_psi3.set_value(max(-3e8, min(3e8, float(row[4]))))
            self.wi_psi4.set_value(max(-3e9, min(3e9, float(row[5]))))
        if data.shape[1] > 2:
            self.wi_gamcmp.set_value(max(5., min(60., float(row[1]))))
            self.wi_lcomp.set_value( max(1., min(300., float(row[2]))))
        self._update_whatif()
        self.wi_info_lbl.setText(
            f"Synced from results.dat  pass {int(row[0])}:  "
            f"gamcmp={row[1]:.3f} deg  lcomp={row[2]:.3f} cm  "
            f"Psi2={row[3]:.1f}  Psi3={row[4]:.4f}  Psi4={row[5]:.0f} fs^n"
            if data.shape[1] > 5 else "Synced (partial data).")

    def _reset_whatif(self):
        self.wi_psi2.set_value(0.0)
        self.wi_psi3.set_value(0.0)
        self.wi_psi4.set_value(766650.0)
        self.wi_bw.set_value(20.0)
        self.wi_gamcmp.set_value(23.0)
        self.wi_lcomp.set_value(53.5)
        self.wi_grooves.set_value(1200.0)
        self._update_whatif()

    def _plot_phase(self):
        data = self._loaded.get('phase')
        if data is None: return
        if data.ndim == 1: data = data.reshape(1, -1)
        self.plot_phase.clear_all()
        ax1, ax2 = self.plot_phase.axes
        omega = data[:, 0]
        spec       = data[:, 1] if data.shape[1] > 1 else None
        ph_taylor  = data[:, 2] if data.shape[1] > 2 else None
        ph_exact   = data[:, 3] if data.shape[1] > 3 else None

        if spec is not None:
            smax = max(np.max(spec), 1e-30)
            ax1.plot(omega, spec / smax, color='#64c8ff', lw=1.5, label='Spectral intensity')
            ax1.set_xlabel('delta-omega (rad/fs)', fontsize=11)
            ax1.set_ylabel('Norm. intensity', fontsize=11)
            ax1.set_title('Spectral intensity  (Gaussian, 20 nm BW)', color='#64c8ff')
            ax1.legend(fontsize=9)

        col_idx = self.phase_col.currentIndex()
        if col_idx == 0:
            ax2.text(0.5, 0.5, 'Select a phase option above to display here',
                     ha='center', va='center', transform=ax2.transAxes, color='#506880', fontsize=10)
        elif col_idx == 1 and ph_taylor is not None:
            ax2.plot(omega, ph_taylor, color='#ff9040', lw=1.5, label='Phase (Taylor: Psi2,3,4)')
            ax2.axhline(0, color='#506880', lw=0.8, ls='--')
        elif col_idx == 2 and ph_exact is not None:
            ax2.plot(omega, ph_exact, color='#40ff90', lw=1.5, label='Phase (exact dispersion)')
            ax2.axhline(0, color='#506880', lw=0.8, ls='--')
        elif col_idx == 3:
            if ph_taylor is not None:
                ax2.plot(omega, ph_taylor, color='#ff9040', lw=1.5, label='Taylor')
            if ph_exact is not None:
                ax2.plot(omega, ph_exact,  color='#40ff90', lw=1.5, label='Exact')
            ax2.axhline(0, color='#506880', lw=0.8, ls='--')

        ax2.set_xlabel('delta-omega (rad/fs)', fontsize=11)
        ax2.set_ylabel('Spectral phase (rad)', fontsize=11)
        ax2.set_title('Spectral phase  (residual after compression)', color='#64c8ff')
        if col_idx > 0: ax2.legend(fontsize=9)
        self.plot_phase.fig.tight_layout()
        self.plot_phase.draw()

    def _replot_phase(self):
        if self._loaded.get('phase') is not None: self._plot_phase()

    def _plot_amplification(self):
        summary = self._loaded.get('summary')
        if summary is None: return
        if summary.ndim == 1: summary = summary.reshape(1, -1)
        self.plot_amp.clear_all()
        axes = self.plot_amp.axes
        ax_s, ax_o, ax_bw, ax_lam = axes
        passes = summary[:, 0]

        def _p(ax, col, color, ylabel, title):
            if summary.shape[1] > col:
                ax.plot(passes, summary[:, col], color=color, lw=1.5, marker='o', ms=4)
                ax.set_xlabel('Pass', fontsize=9); ax.set_ylabel(ylabel, fontsize=9)
                ax.set_title(title, color='#64c8ff', fontsize=10)

        _p(ax_s,   1, '#64c8ff', 'Stored E (J)',    'Stored energy depletion')
        _p(ax_o,   2, '#ff9040', 'Output E (J)',    'Output (seed) energy')
        _p(ax_bw,  3, '#40ff90', 'Bandwidth (nm)',  'Spectral bandwidth (gain narrowing)')
        _p(ax_lam, 4, '#ffb830', 'Peak lam (nm)',   'Peak wavelength')

        self.plot_amp.fig.tight_layout()
        self.plot_amp.draw()

    def _plot_spectrum(self):
        data = self._loaded.get('intens')
        if data is None or data.ndim == 1: return
        self.plot_spec.clear_all()
        ax = self.plot_spec.axes[0]
        lam = data[:, 0]; n_passes = data.shape[1] - 1
        self.intens_pass_spin.setRange(1, max(1, n_passes))
        cmap = plt.cm.plasma(np.linspace(0.1, 0.9, max(1, n_passes)))
        for j in range(n_passes):
            col_data = data[:, j + 1]
            mx = np.max(col_data)
            if mx > 0:
                ax.plot(lam, col_data / mx, color=cmap[j], lw=0.5, alpha=0.35)
        sel = min(self.intens_pass_spin.value(), n_passes)
        mx = np.max(data[:, sel]) if sel <= n_passes else 1.0
        if sel <= n_passes and mx > 0:
            ax.plot(lam, data[:, sel] / mx, color='#ffffff', lw=2.2,
                    label=f'Pass {sel} (highlighted)')
        ax.set_xlabel('Wavelength (nm)', fontsize=11)
        ax.set_ylabel('Spectral intensity (norm.)', fontsize=11)
        ax.set_title(f'Spectral evolution across {n_passes} passes  (intens.dat)', color='#64c8ff')
        ax.legend(fontsize=9)
        self.plot_spec.draw()

    def _replot_spectrum(self):
        if self._loaded.get('intens') is not None: self._plot_spectrum()

    # =========================================================================
    #  Presets
    # =========================================================================
    def _apply_preset(self, params):
        for k, v in params.items():
            if k in self._param_rows:
                self._param_rows[k].set_value(v)
        self._update_opt_box()
        self._log(f"Preset applied: {params}")

    # =========================================================================
    #  Info HTML
    # =========================================================================
    def _info_html(self):
        return """
<style>
body  { background:#111c28; color:#c8d8e8; font-family:'Segoe UI',Arial; font-size:10pt; margin:12px; }
h2    { color:#64c8ff; border-bottom:2px solid #2e4a6a; padding-bottom:4px; margin-top:16px; }
h3    { color:#64c8ff; margin-top:14px; margin-bottom:4px; }
table { border-collapse:collapse; width:100%; margin:6px 0 10px 0; font-size:9pt; }
th    { background:#162030; color:#64c8ff; padding:5px 10px; text-align:left; border:1px solid #2e4a6a; }
td    { padding:4px 10px; border:1px solid #2e4a6a; color:#c8d8e8; }
code  { background:#0a1520; color:#a8e8ff; padding:1px 5px; border-radius:3px; font-family:Consolas; }
.box  { background:#0a2030; border-left:3px solid #64c8ff; padding:8px 14px; margin:8px 0; }
.warn { background:#1a1000; border-left:3px solid #ffb830; padding:6px 14px; margin:8px 0; color:#ffb870; }
.eq   { color:#a8e8ff; font-family:Consolas; background:#0a1520; padding:4px 10px;
        border-radius:4px; display:block; margin:6px 0; }
</style>

<h2>Working Group 2 -- Dispersion Compensation in a Femtosecond CPA Laser</h2>

<div class="box">
<b>Central goal (from lecture):</b><br>
Starting with a short oscillator pulse (~20 fs), stretch it, amplify it in a regenerative
amplifier (many passes through Ti:Sa, KDP, BK7), then compress it back to near the
<b>bandwidth-limited duration</b>.<br><br>
The compressor has two free parameters: <b>gamcmp</b> (angle) and <b>lcomp</b> (separation).<br>
The optimiser zeros the two leading dispersive terms: <b>Psi2 (GDD) = 0</b> and <b>Psi3 (TOD) = 0</b>.<br>
The residual <b>Psi4 (FOD)</b> sets the final compressed pulse quality.
</div>

<h2>CPA System (Chirped Pulse Amplification)</h2>
<h3>Why stretch and compress?</h3>
<p>Direct amplification of a 20 fs pulse would destroy the gain medium.
Stretching by a factor of ~10,000 (e.g. 20 fs -> 200 ps) reduces peak intensity to safe levels.
After amplification, the compressor applies opposite GDD to restore the short pulse.</p>

<h3>Regenerative amplifier trapping (Pockels cell)</h3>
<p>A Pockels cell (electro-optic crystal with voltage-controlled polarization rotation) and two
polarizers P1, P2 act as a fast optical switch:
<ul>
<li>Pulse enters when a voltage pulse rotates its polarization 90 degrees -> P1 becomes a window</li>
<li>Pulse circulates in the cavity (both polarizers act as windows) and gets amplified each pass</li>
<li>A second voltage pulse rotates polarization again -> P2 acts as a mirror -> pulse is ejected</li>
</ul>
This allows ~15-25 round-trips through the gain medium before the pulse is extracted.</p>

<h2>dispersion.for</h2>
<h3>What it optimises</h3>
<p>Computes Psi2, Psi3, Psi4 from all materials in the cavity plus stretcher and compressor:</p>
<span class="eq">Psi_total = Psi_TiSa + Psi_KDP + Psi_BK7 + Psi_stretcher - Psi_compressor</span>
<p>Minimises <code>100*Psi2^2 + Psi3^2</code> (Powell nonlinear least-squares from Numerical Recipes)
by adjusting gamcmp and lcomp. The factor of 100 weights GDD correction more heavily.</p>

<h3>Materials per roundtrip (one pass = 2 crystal passes)</h3>
<table>
<tr><th>Material</th><th>Per roundtrip</th><th>For n passes</th></tr>
<tr><td>Ti:Sapphire</td><td>2 cm x 2 = 4 cm</td><td>4n cm</td></tr>
<tr><td>KDP (Pockels cell)</td><td>2 cm x 2 = 4 cm</td><td>4n cm</td></tr>
<tr><td>BK-7 glass window</td><td>0.5 cm x 2 = 1 cm</td><td>n cm</td></tr>
</table>

<h3>Grating dispersion formula (GDD)</h3>
<span class="eq">phi''(omega) = -lambda^3 * L / (pi * c^2 * d^2 * cos^3(beta))</span>
<p>where L = grating separation, d = grating period = 1/grooves, beta = diffraction angle,
gamma = incidence angle, sin(beta) = lambda/d - sin(gamma).</p>

<h2>Spectral phase and Taylor expansion</h2>
<table>
<tr><th>Term</th><th>Name</th><th>Effect on pulse</th></tr>
<tr><td>Psi2 = phi''(omega0)</td><td>GDD (Group Delay Dispersion)</td><td>Symmetric broadening</td></tr>
<tr><td>Psi3 = phi'''(omega0)</td><td>TOD (Third Order Dispersion)</td><td>Asymmetric broadening + satellite</td></tr>
<tr><td>Psi4 = phi''''(omega0)</td><td>FOD (Fourth Order Dispersion)</td><td>Residual after optimisation</td></tr>
</table>
<span class="eq">phi(omega) = (1/2)*Psi2*omega^2 + (1/6)*Psi3*omega^3 + (1/24)*Psi4*omega^4 + ...</span>

<h2>pulse.for</h2>
<p>Reads results.dat (optimal gamcmp, lcomp at pass n2).
Reconstructs the pulse via inverse Fourier transform of a Gaussian spectrum (20 nm BW at 800 nm)
multiplied by the spectral phase. Two phase calculations are compared:
<ul>
<li><b>Taylor phase</b>: phi(omega) = 0.5*Psi2*omega^2 + ... (truncated expansion)</li>
<li><b>Exact phase</b>: integrated from actual Sellmeier refractive index at each frequency</li>
</ul></p>
<p>Agreement between the two curves validates the Taylor truncation.</p>

<h2>amp.for</h2>
<p>Simulates Frantz-Nodvik amplification of a Gaussian seed in Ti:Sapphire.
For each spectral component, the output intensity is:</p>
<span class="eq">I_out = [exp(F_in/J_sat)*G*I_in + (exp(F_in/J_sat)-1)*J_sat*G'] / [1 + (exp(F_in/J_sat)-1)*G]</span>
<p>Key effects visible in the output:
<ul>
<li><b>Energy extraction</b>: stored energy decreases as passes increase</li>
<li><b>Gain narrowing</b>: Ti:Sa emission cross-section sigma(lambda) peaks at ~800 nm;
    after many passes the spectrum narrows -> longer bandwidth-limited pulse</li>
<li><b>Saturation</b>: output energy saturates when stored energy is depleted</li>
</ul></p>

<h2>Bandwidth-limited pulse duration</h2>
<p>For a Gaussian pulse with bandwidth Delta_lambda at central wavelength lambda0:
<span class="eq">tau_BL = 0.44 * lambda0^2 / (c * Delta_lambda)</span>
For 20 nm at 800 nm: Delta_nu ~ 9.4 THz, tau_BL ~ 47 fs (Gaussian TBP = 0.44).</p>

<div class="warn">Note: in dispersion.for, one pass through the regenerative amplifier corresponds to
2 passes through the amplifier crystal. So n2=13 regen passes = 26 crystal passes = 52 cm Ti:Sa total.</div>
"""

    # =========================================================================
    #  Log
    # =========================================================================
    def _log(self, msg):
        self.log_text.append(msg)
        self.log_text.moveCursor(QTextCursor.MoveOperation.End)


# =============================================================================
#  Entry point
# =============================================================================
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("WG2 Dispersion & CPA")
    app.setStyleSheet(OCEAN_QSS)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
