"""
ULTRAFAST — Br2 Vibrational Wavepacket GUI
==========================================
PyQt6 · Ocean Breeze dark theme
Run:  py -3 ultrafast_gui.py
"""

import sys, os, subprocess, traceback, math
import numpy as np

# ── Base directories (relative to this script) ────────────────
# app/ultrafast_gui.py  →  parent is ULTRAFAST/
_APP_DIR   = os.path.dirname(os.path.abspath(__file__))   # ULTRAFAST/app/
_ROOT_DIR  = os.path.dirname(_APP_DIR)                    # ULTRAFAST/
_OUT_DIR   = os.path.join(_ROOT_DIR, 'output')            # ULTRAFAST/output/
_MATERIALS = os.path.join(_ROOT_DIR, 'course_materials')  # ULTRAFAST/course_materials/

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QSlider, QDoubleSpinBox, QSpinBox,
    QPushButton, QGroupBox, QSplitter, QTextEdit, QGridLayout,
    QFileDialog, QMessageBox, QProgressBar, QScrollArea,
    QSizePolicy, QComboBox, QFrame, QDialog,
)
from PyQt6.QtCore  import Qt, QThread, pyqtSignal
from PyQt6.QtGui   import QFont, QTextCursor

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

G77_PATH = r"C:\MinGW\bin\g77.exe"
WORK_DIR = _ROOT_DIR   # compiler runs here so output .dat files land in root

# ══════════════════════════════════════════════════════════════
#  Ocean Breeze QSS
# ══════════════════════════════════════════════════════════════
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

# ── matplotlib style ──────────────────────────────────────────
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

# ══════════════════════════════════════════════════════════════
#  Editor themes  (background, foreground, font)
# ══════════════════════════════════════════════════════════════
EDITOR_THEMES = {
    "Ocean Dark"    : ("background:#111c28; color:#c8d8e8;",   "Consolas", 10),
    "Monokai"       : ("background:#272822; color:#f8f8f2;",   "Consolas", 10),
    "Solarized Dark": ("background:#002b36; color:#839496;",   "Courier New", 10),
    "GitHub Light"  : ("background:#ffffff; color:#24292e;",   "Consolas", 10),
    "Nord"          : ("background:#2e3440; color:#d8dee9;",   "Cascadia Code,Consolas", 10),
    "Dracula"       : ("background:#282a36; color:#f8f8f2;",   "Consolas", 10),
    "One Dark"      : ("background:#282c34; color:#abb2bf;",   "Consolas", 10),
}

# ══════════════════════════════════════════════════════════════
#  Parameters definition
#  (section_key, label, default, min, max, decimals, unit, tip)
# ══════════════════════════════════════════════════════════════
PARAM_DEFS = [
    # ─── Laser ───────────────────────────────────────────────
    ("SEC", "Laser Parameters", None, None, None, None, None, None),
    ("WAVEB", "WAVEB",    581.0,  500.0, 650.0, 1, "nm",
     "WAVEB — pump laser wavelength (nm). Selects which B-state vibrational levels are populated via Franck-Condon overlap. Default: 581 nm."),
    ("BANDB", "BANDB",    500.0,   50.0,1000.0, 0, "cm⁻¹",
     "BANDB — pump laser bandwidth (cm⁻¹). Wider bandwidth → more vibrational levels excited → richer wavepacket."),
    ("WAVEI", "WAVEI",    345.0,  290.0, 420.0, 1, "nm",
     "WAVEI — probe laser wavelength (nm). Two-photon ionization probe. Default: 345 nm."),
    ("BANDI", "BANDI",    500.0,   50.0,1000.0, 0, "cm⁻¹",
     "BANDI — probe laser bandwidth (cm⁻¹). Controls which ionic-state levels are reached from the B-state."),
    ("TEMP",  "TEMP",     100.0,   10.0, 500.0, 0, "fs",
     "TEMP — laser pulse duration 1/e Gaussian (fs). Convolves the beat signal; longer TEMP → smoother envelope."),
    # ─── Timing / FFT ────────────────────────────────────────
    ("SEC", "Timing & FFT", None, None, None, None, None, None),
    ("TMAX",  "TMAX",  60000.0, 5000.0,400000.0, 0, "fs",
     "TMAX — maximum pump-probe delay (fs). Δν resolution = 1/(NFOUR·3×10⁻⁵·TSTEP). Longer TMAX → finer FFT resolution. Use 400k fs for full revival (~33ps for I₂)."),
    ("NSTEP", "NSTEP",  10000,   4096,   8192,   0, "",
     "NSTEP — number of time steps. TSTEP = TMAX/NSTEP. NFOUR = largest power-of-2 ≤ NSTEP; must equal 8192 for correct FFT."),
    # ─── B-state Morse ───────────────────────────────────────
    ("SEC", "Lower State Morse  (B-state)", None, None, None, None, None, None),
    ("DISSB",  "DISSB",  4381.5, 2000.0, 7000.0, 1, "cm⁻¹",
     "DISSB — dissociation energy De of the B-state Morse potential (cm⁻¹)."),
    ("ALPHAB", "ALPHAB", 1.8431,    1.2,    3.0, 4, "Å⁻¹",
     "ALPHAB — Morse α parameter for the B-state. Controls curvature: α = ωe√(2μ/De·ħ)."),
    ("REB",    "REB",    3.0247,    2.5,    3.8, 4, "Å",
     "REB — equilibrium bond length Re of the B-state (Å)."),
    ("TEB",    "TEB",  15769.01,13000.0,19000.0, 1, "cm⁻¹",
     "TEB — electronic energy Te of the B-state minimum above ground state (cm⁻¹)."),
    # ─── Ionic state Morse ───────────────────────────────────
    ("SEC", "Upper State Morse  (Ionic)", None, None, None, None, None, None),
    ("DISSI",  "DISSI",  11210.5, 6000.0,16000.0, 1, "cm⁻¹",
     "DISSI — dissociation energy De of the ionic-state Morse potential (cm⁻¹)."),
    ("ALPHAI", "ALPHAI", 2.0808,    1.5,    3.0, 4, "Å⁻¹",
     "ALPHAI — Morse α parameter for the ionic state."),
    ("REI",    "REI",    2.591,    2.2,    3.2, 4, "Å",
     "REI — equilibrium bond length Re of the ionic state (Å)."),
    ("TEI",    "TEI",  75097.87,68000.0,82000.0, 1, "cm⁻¹",
     "TEI — electronic energy Te of the ionic-state minimum (cm⁻¹)."),
    # ─── Numerical ───────────────────────────────────────────
    ("SEC", "Numerical", None, None, None, None, None, None),
    ("VML", "VML",   25,  5, 40, 0, "", "VML — number of B-state vibrational wavefunctions to calculate (Cooley-Numerov)."),
    ("VMU", "VMU",   25,  5, 40, 0, "", "VMU — number of ionic-state vibrational wavefunctions to calculate."),
]

# ══════════════════════════════════════════════════════════════
#  Molecule presets
#  Keys match PARAM keys + special 'MURED' and '_desc'
# ══════════════════════════════════════════════════════════════
MOLECULE_PRESETS = {
    "I₂  (Iodine — default)": {
        'DISSB': 4381.5, 'ALPHAB': 1.8431, 'REB': 3.0247, 'TEB': 15769.01,
        'DISSI': 11210.5, 'ALPHAI': 2.0808, 'REI': 2.591, 'TEI': 75097.87,
        'WAVEB': 581.0, 'BANDB': 500.0, 'WAVEI': 345.0, 'BANDI': 500.0,
        'TMAX': 60000.0, 'NSTEP': 10000, 'VML': 25, 'VMU': 25,
        'MURED': 126.9044 / 2.0,
        '_desc': ('Original wp.for parameters. I₂ B←X state pump-probe.\n'
                  'MURED = 126.9044/2 = 63.45 u  (iodine reduced mass)\n'
                  'ωe(B) ≈ 125.7 cm⁻¹  |  beating period ≈ 267 fs'),
    },
    "Br₂  (Bromine — approx.)": {
        'DISSB': 3520.0, 'ALPHAB': 1.760, 'REB': 2.678, 'TEB': 15836.0,
        'DISSI': 9500.0, 'ALPHAI': 2.10,  'REI': 2.320, 'TEI': 84000.0,
        'WAVEB': 543.0, 'BANDB': 500.0, 'WAVEI': 355.0, 'BANDI': 500.0,
        'TMAX': 60000.0, 'NSTEP': 10000, 'VML': 25, 'VMU': 25,
        'MURED': 79.904 / 2.0,
        '_desc': ('Approximate Br₂ B-state parameters.\n'
                  'MURED = 79.904/2 = 39.95 u  (bromine reduced mass)\n'
                  'ωe(B) ≈ 166 cm⁻¹  |  Verify against literature before use!'),
    },
    "Na₂  (Sodium — approx.)": {
        'DISSB': 5770.0, 'ALPHAB': 0.840, 'REB': 3.565, 'TEB': 14681.0,
        'DISSI': 8000.0, 'ALPHAI': 1.150, 'REI': 3.100, 'TEI': 33200.0,
        'WAVEB': 617.0, 'BANDB': 300.0, 'WAVEI': 340.0, 'BANDI': 300.0,
        'TMAX': 60000.0, 'NSTEP': 10000, 'VML': 25, 'VMU': 25,
        'MURED': 22.9898 / 2.0,
        '_desc': ('Approximate Na₂ B-state parameters.\n'
                  'MURED = 22.99/2 = 11.5 u  (sodium reduced mass)\n'
                  'ωe much larger → faster oscillation. Approximate only.'),
    },
}

# ══════════════════════════════════════════════════════════════
#  Worker threads
# ══════════════════════════════════════════════════════════════
class SimWorker(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(dict)
    error    = pyqtSignal(str)

    def __init__(self, params):
        super().__init__()
        self.params = params

    def run(self):
        try:
            from physics_engine import run_simulation
            results = run_simulation(
                self.params,
                progress_callback=lambda p, m: self.progress.emit(p, m))
            self.finished.emit(results)
        except Exception:
            self.error.emit(traceback.format_exc())


class FortranWorker(QThread):
    log_line = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, source_path, work_dir):
        super().__init__()
        self.source_path = source_path
        self.work_dir    = work_dir

    def run(self):
        try:
            self.log_line.emit(f"[g77] Compiling {os.path.basename(self.source_path)} ...")
            proc = subprocess.run(
                [G77_PATH, self.source_path, '-o',
                 os.path.join(self.work_dir, 'a.exe')],
                capture_output=True, text=True, cwd=self.work_dir)
            if proc.stdout: self.log_line.emit(proc.stdout)
            if proc.stderr: self.log_line.emit("[stderr] " + proc.stderr)
            if proc.returncode != 0:
                self.finished.emit(False, "Compilation failed."); return
            self.log_line.emit("[g77] OK — running a.exe ...")
            proc2 = subprocess.run(
                [os.path.join(self.work_dir, 'a.exe')],
                capture_output=True, text=True,
                cwd=self.work_dir, timeout=300)
            if proc2.stdout: self.log_line.emit(proc2.stdout)
            if proc2.stderr: self.log_line.emit("[stderr] " + proc2.stderr)
            ok = proc2.returncode == 0
            self.finished.emit(ok,
                "Fortran run complete." if ok
                else f"a.exe exited with code {proc2.returncode}")
        except FileNotFoundError:
            self.finished.emit(False,
                f"g77 not found at:\n{G77_PATH}\nCheck G77_PATH in ultrafast_gui.py")
        except Exception:
            self.finished.emit(False, traceback.format_exc())


# ══════════════════════════════════════════════════════════════
#  ParamRow  — label | spinbox | slider | unit
# ══════════════════════════════════════════════════════════════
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

        # label — fixed width so columns align
        lbl = QLabel(label)
        lbl.setFixedWidth(72)
        lbl.setToolTip(tip)
        lbl.setStyleSheet("color:#a0c8e8; font-size:12px; font-weight:bold;")
        h.addWidget(lbl)

        # spinbox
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
        self.spin.setFixedWidth(90)
        self.spin.setFixedHeight(28)
        self.spin.setStyleSheet("font-size:12px;")
        h.addWidget(self.spin)

        # unit label
        ul = QLabel(unit)
        ul.setFixedWidth(40)
        ul.setStyleSheet("color:#5080a0; font-size:11px;")
        h.addWidget(ul)

        # slider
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


# ══════════════════════════════════════════════════════════════
#  PlotCanvas
# ══════════════════════════════════════════════════════════════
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


# ══════════════════════════════════════════════════════════════
#  FortranEditorPanel  — the actual editor content (used inside dialog)
# ══════════════════════════════════════════════════════════════
class FortranEditorPanel(QWidget):
    compile_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_path = os.path.join(_MATERIALS, "wp.for.txt")

        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        # ── toolbar ───────────────────────────────────────────
        tb = QHBoxLayout()
        tb.setSpacing(6)

        load_btn = QPushButton("📂  Load")
        load_btn.setToolTip("Load .for file")
        load_btn.clicked.connect(self._load)
        tb.addWidget(load_btn)

        save_btn = QPushButton("💾  Save")
        save_btn.setToolTip("Save .for file")
        save_btn.clicked.connect(self._save)
        tb.addWidget(save_btn)

        tb.addSpacing(12)

        self.compile_btn = QPushButton("⚙  Compile & Run (g77)")
        self.compile_btn.setObjectName("compile_btn")
        self.compile_btn.clicked.connect(self.compile_requested)
        tb.addWidget(self.compile_btn)

        tb.addStretch()

        tb.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.setFixedWidth(120)
        for name in EDITOR_THEMES:
            self.theme_combo.addItem(name)
        self.theme_combo.currentTextChanged.connect(self._apply_theme)
        tb.addWidget(self.theme_combo)

        tb.addWidget(QLabel("Font size:"))
        self.font_spin = QSpinBox()
        self.font_spin.setRange(7, 22)
        self.font_spin.setValue(11)
        self.font_spin.setFixedWidth(48)
        self.font_spin.valueChanged.connect(self._apply_theme)
        tb.addWidget(self.font_spin)

        v.addLayout(tb)

        # ── path label ────────────────────────────────────────
        self.path_lbl = QLabel("wp.for.txt")
        self.path_lbl.setStyleSheet("color:#5080a0; font-size:9px; padding:0 2px;")
        v.addWidget(self.path_lbl)

        # ── editor ────────────────────────────────────────────
        self.editor = QTextEdit()
        self.editor.setAcceptRichText(False)
        v.addWidget(self.editor, stretch=1)

        # ── status + log ──────────────────────────────────────
        self.status_lbl = QLabel("—")
        self.status_lbl.setStyleSheet("color:#7090b0; font-size:10px; padding:2px;")
        v.addWidget(self.status_lbl)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setFixedHeight(100)
        self.log_box.setFont(QFont("Consolas", 9))
        self.log_box.setStyleSheet(
            "background:#0a1520; color:#80b0c8; border:1px solid #2e4a6a; border-radius:4px;")
        v.addWidget(self.log_box)

        self._apply_theme("Ocean Dark")
        self._try_load_default()

    def _apply_theme(self, _ignored=None):
        # always read current values from widgets — ignore any signal argument
        name = self.theme_combo.currentText()
        if name not in EDITOR_THEMES:
            return
        qss, font_family, _ = EDITOR_THEMES[name]
        size = self.font_spin.value()
        chosen = font_family.split(',')[0].strip()
        self.editor.setStyleSheet(
            f"QTextEdit {{ {qss} border:1px solid #2e4a6a; border-radius:4px; }}")
        self.editor.setFont(QFont(chosen, size))

    def _try_load_default(self):
        try:
            with open(self._current_path, 'r') as f:
                self.editor.setPlainText(f.read())
            self.path_lbl.setText(os.path.basename(self._current_path))
        except Exception:
            pass

    def _load(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Fortran source", WORK_DIR,
            "Fortran files (*.for *.f *.f77 *.txt);;All files (*)")
        if path:
            try:
                with open(path, 'r') as f:
                    self.editor.setPlainText(f.read())
                self._current_path = path
                self.path_lbl.setText(os.path.basename(path))
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def _save(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Fortran source", self._current_path,
            "Fortran files (*.for *.f);;All files (*)")
        if path:
            try:
                with open(path, 'w') as f:
                    f.write(self.editor.toPlainText())
                self._current_path = path
                self.path_lbl.setText(os.path.basename(path))
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def get_text(self): return self.editor.toPlainText()

    def append_log(self, line):
        self.log_box.append(line)
        self.log_box.moveCursor(QTextCursor.MoveOperation.End)

    def set_status(self, msg, ok=None):
        color = {True: "#00ff88", False: "#ff6060", None: "#7090b0"}[ok]
        self.status_lbl.setStyleSheet(f"color:{color}; font-size:10px; padding:2px;")
        self.status_lbl.setText(msg)

    def set_compiling(self, busy):
        self.compile_btn.setEnabled(not busy)
        self.compile_btn.setText(
            "⏳  Compiling..." if busy else "⚙  Compile & Run (g77)")


# ══════════════════════════════════════════════════════════════
#  FortranDialog  — non-modal window opened by button click
# ══════════════════════════════════════════════════════════════
class FortranDialog(QDialog):
    compile_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Fortran Editor  —  ULTRAFAST")
        self.resize(900, 720)
        self.setStyleSheet(OCEAN_QSS)

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)

        self.panel = FortranEditorPanel(self)
        self.panel.compile_requested.connect(self.compile_requested)
        v.addWidget(self.panel)

    # proxy helpers so MainWindow can call the same interface
    def get_text(self):        return self.panel.get_text()
    def append_log(self, l):   self.panel.append_log(l)
    def set_status(self, m, ok=None): self.panel.set_status(m, ok)
    def set_compiling(self, b): self.panel.set_compiling(b)

    @property
    def log_box(self):  return self.panel.log_box


# ══════════════════════════════════════════════════════════════
#  Main Window
# ══════════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ULTRAFAST — Br₂ Wavepacket Simulator")
        self.resize(1440, 900)
        self._params      = {}
        self._results     = None
        self._sim_worker  = None
        self._fort_worker = None
        self._param_rows  = {}
        self._build_ui()
        self._apply_defaults()

    # ──────────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        # header
        root.addWidget(self._make_header())

        # main splitter  left | right
        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter, stretch=1)

        splitter.addWidget(self._make_left_panel())

        # right: plot tabs
        self.tabs = QTabWidget()
        splitter.addWidget(self.tabs)
        splitter.setSizes([440, 980])

        self._build_tab_overview()
        self._build_tab_wavefunctions()
        self._build_tab_populations()
        self._build_tab_spectrogram()
        self._build_tab_questions()
        self._build_tab_info()
        self._build_tab_log()

        # status bar
        root.addWidget(self._make_status_bar())

    # ── Header ────────────────────────────────────────────────
    def _make_header(self):
        w = QWidget()
        w.setFixedHeight(50)
        w.setStyleSheet("background:#111c28; border-radius:6px;")
        h = QHBoxLayout(w)
        h.setContentsMargins(16, 4, 16, 4)
        t = QLabel("⚡  ULTRAFAST  —  Br₂ Vibrational Wavepacket Simulator")
        t.setStyleSheet("color:#64c8ff; font-size:15px; font-weight:bold;")
        h.addWidget(t)
        h.addStretch()
        s = QLabel("Ultrafast Laser Science  |  PyQt6 + NumPy")
        s.setStyleSheet("color:#7090b0; font-size:10px;")
        h.addWidget(s)
        return w

    # ── Left panel ────────────────────────────────────────────
    def _make_left_panel(self):
        """
        Layout (top→bottom):
          [Run] [Reset]
          ── parameter scroll area (stretches) ──
          ── FFT info box ──
          ── Fortran editor (fixed height, resizable) ──
        """
        outer = QWidget()
        outer.setMinimumWidth(400)
        outer.setMaximumWidth(500)
        v = QVBoxLayout(outer)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        # ── Molecule preset ───────────────────────────────────
        mol_row = QHBoxLayout()
        mol_lbl = QLabel("Molecule:")
        mol_lbl.setFixedWidth(70)
        mol_lbl.setStyleSheet("color:#a0c8e8; font-size:11px; font-weight:bold;")
        mol_row.addWidget(mol_lbl)
        self.mol_combo = QComboBox()
        for mol in MOLECULE_PRESETS:
            self.mol_combo.addItem(mol)
        self.mol_combo.setToolTip("Load Morse + laser parameters for a known molecule")
        self.mol_combo.currentTextChanged.connect(self._apply_preset)
        mol_row.addWidget(self.mol_combo, stretch=1)
        v.addLayout(mol_row)

        self.mol_note = QLabel("")
        self.mol_note.setStyleSheet(
            "color:#506880; font-size:9px; font-style:italic; padding:0 2px;")
        self.mol_note.setWordWrap(True)
        v.addWidget(self.mol_note)

        # ── buttons ───────────────────────────────────────────
        br = QHBoxLayout()
        self.run_btn = QPushButton("▶  Run Simulation")
        self.run_btn.setObjectName("run_btn")
        self.run_btn.clicked.connect(self._run_sim)
        br.addWidget(self.run_btn)
        rst = QPushButton("↺  Reset")
        rst.setObjectName("reset_btn")
        rst.clicked.connect(self._apply_defaults)
        br.addWidget(rst)
        v.addLayout(br)

        # ── parameter sub-tabs ────────────────────────────────
        self.param_tabs = QTabWidget()
        self.param_tabs.setTabPosition(QTabWidget.TabPosition.North)

        # short tab names for each SEC section
        _tab_short = {
            "Laser Parameters": "Laser",
            "Timing & FFT": "Timing",
            "Lower State Morse  (B-state)": "B-state",
            "Upper State Morse  (Ionic)": "Ionic",
            "Numerical": "Num",
        }
        # GC guard: keep Python wrappers alive so PyQt6 doesn't
        # destroy the C++ layout objects when local refs are rebound
        self._tab_inner_widgets = []
        self._tab_layouts       = []

        current_vl = None

        for d in PARAM_DEFS:
            key = d[0]
            if key == "SEC":
                title = d[1]
                if current_vl is not None:
                    current_vl.addStretch()
                # new scroll area + inner widget for this tab
                scroll = QScrollArea()
                scroll.setWidgetResizable(True)
                scroll.setHorizontalScrollBarPolicy(
                    Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                inner = QWidget()
                vl    = QVBoxLayout(inner)
                vl.setContentsMargins(6, 8, 6, 6)
                vl.setSpacing(4)
                scroll.setWidget(inner)
                short = _tab_short.get(title, title[:8])
                self.param_tabs.addTab(scroll, short)
                # keep Python wrappers alive (prevent GC)
                self._tab_inner_widgets.append(inner)
                self._tab_layouts.append(vl)
                current_vl = vl
                continue

            _, label, default, lo, hi, dec, unit, tip = d
            is_int = isinstance(default, int)
            row = ParamRow(key, label, default, lo, hi, dec, unit, tip, is_int)
            row.value_changed.connect(self._param_changed)
            self._param_rows[key] = row
            if current_vl is not None:
                current_vl.addWidget(row)

        if current_vl is not None:
            current_vl.addStretch()

        v.addWidget(self.param_tabs, stretch=3)

        # ── FFT info ──────────────────────────────────────────
        self.fft_info = QLabel("FFT info: —")
        self.fft_info.setStyleSheet(
            "background:#0a2030; border:1px solid #2e4a6a; border-radius:4px;"
            "padding:10px 12px; color:#a8e8ff; font-family:Consolas; font-size:13px;")
        self.fft_info.setWordWrap(True)
        self.fft_info.setMinimumHeight(56)
        v.addWidget(self.fft_info)

        # ── Fortran editor button ─────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color:#2e4a6a;")
        v.addWidget(sep)

        self._fort_dialog = FortranDialog(self)
        self._fort_dialog.compile_requested.connect(self._compile_and_run)

        fort_open_btn = QPushButton("📝  Open Fortran Editor")
        fort_open_btn.setObjectName("compile_btn")
        fort_open_btn.setFixedHeight(36)
        fort_open_btn.setStyleSheet(
            "QPushButton { background:#1e2a4a; border:1px solid #4a6aaa; "
            "color:#a8c8ff; font-size:12px; font-weight:bold; border-radius:5px; }"
            "QPushButton:hover { background:#2a3a60; color:#ffffff; border-color:#64c8ff; }")
        fort_open_btn.clicked.connect(self._open_fort_dialog)
        v.addWidget(fort_open_btn)

        return outer

    # ── Plot tabs ─────────────────────────────────────────────
    def _open_fort_dialog(self):
        """Show the Fortran editor as a non-modal window."""
        self._fort_dialog.show()
        self._fort_dialog.raise_()
        self._fort_dialog.activateWindow()

    def _build_tab_overview(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        self.plot_overview = PlotCanvas(n_rows=2, n_cols=1)
        v.addWidget(self.plot_overview)
        self.tabs.addTab(w, "📊  Overview")

    def _build_tab_wavefunctions(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        # ── controls bar ──────────────────────────────────────
        ctrl_box = QWidget()
        ctrl_box.setStyleSheet(
            "background:#111c28; border-radius:6px; padding:4px;")
        ctrl_h = QHBoxLayout(ctrl_box)
        ctrl_h.setContentsMargins(12, 6, 12, 6)
        ctrl_h.setSpacing(10)

        lbl = QLabel("Vibrational levels to display:")
        lbl.setStyleSheet("color:#a0c8e8; font-size:12px; font-weight:bold;")
        ctrl_h.addWidget(lbl)

        self.wf_spin = QSpinBox()
        self.wf_spin.setRange(1, 25)
        self.wf_spin.setValue(5)
        self.wf_spin.setFixedWidth(64)
        self.wf_spin.setFixedHeight(30)
        self.wf_spin.setStyleSheet(
            "font-size:14px; font-weight:bold; color:#64c8ff;")
        self.wf_spin.valueChanged.connect(self._replot_wf)
        ctrl_h.addWidget(self.wf_spin)

        hint = QLabel("Top: B-state  |  Bottom: Ionic  —  dashed = potential,  solid = wavefunction")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ctrl_h.addWidget(hint)
        ctrl_h.addStretch()
        v.addWidget(ctrl_box)

        # two stacked subplots — B-state on top, Ionic on bottom
        self.plot_wf = PlotCanvas(n_rows=2, n_cols=1)
        v.addWidget(self.plot_wf)
        self.tabs.addTab(w, "〰  Wavefunctions")

    def _build_tab_populations(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        v.setSpacing(4)

        # plots (top 60%)
        self.plot_pop = PlotCanvas(n_rows=1, n_cols=3)
        v.addWidget(self.plot_pop, stretch=3)

        # INFORM1 table (bottom 40%)
        lbl = QLabel("INFORM1.DAT  —  vibrational level table  (run simulation to populate)")
        lbl.setStyleSheet("color:#64c8ff; font-size:10px; font-weight:bold; padding:2px 4px;")
        v.addWidget(lbl)
        self.inform1_table = QTextEdit()
        self.inform1_table.setReadOnly(True)
        self.inform1_table.setFont(QFont("Consolas", 9))
        self.inform1_table.setMaximumHeight(220)
        v.addWidget(self.inform1_table, stretch=2)

        self.tabs.addTab(w, "📈  Populations")

    # ── Spectrogram tab ───────────────────────────────────────
    def _build_tab_spectrogram(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        # controls bar
        ctrl = QWidget()
        ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl)
        ch.setContentsMargins(12, 6, 12, 6)
        ch.setSpacing(10)

        lbl1 = QLabel("Window σ:")
        lbl1.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl1)

        self.spec_sigma = QSpinBox()
        self.spec_sigma.setRange(500, 20000)
        self.spec_sigma.setValue(3000)
        self.spec_sigma.setSingleStep(500)
        self.spec_sigma.setFixedWidth(120)
        self.spec_sigma.setFixedHeight(34)
        self.spec_sigma.setSuffix(" fs")
        self.spec_sigma.setStyleSheet("font-size:13px; padding:4px 6px;")
        self.spec_sigma.valueChanged.connect(self._replot_spectrogram)
        ch.addWidget(self.spec_sigma)

        lbl2 = QLabel("Max freq:")
        lbl2.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl2)

        self.spec_maxfreq = QSpinBox()
        self.spec_maxfreq.setRange(50, 1000)
        self.spec_maxfreq.setValue(400)
        self.spec_maxfreq.setSingleStep(50)
        self.spec_maxfreq.setFixedWidth(120)
        self.spec_maxfreq.setFixedHeight(34)
        self.spec_maxfreq.setSuffix(" cm⁻¹")
        self.spec_maxfreq.setStyleSheet("font-size:13px; padding:4px 6px;")
        self.spec_maxfreq.valueChanged.connect(self._replot_spectrogram)
        ch.addWidget(self.spec_maxfreq)

        hint = QLabel(
            "Narrow σ → better time resolution, worse Δν  |  "
            "Wide σ → better Δν, worse time  |  "
            "Reveals revivals & dephasing as frequency content changes with time")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ch.addWidget(hint, stretch=1)

        v.addWidget(ctrl)

        self.plot_spec = PlotCanvas(n_rows=1, n_cols=1)
        v.addWidget(self.plot_spec, stretch=1)

        info_lbl = QLabel(
            "Run simulation first. Spectrogram shows how the frequency content of the beat "
            "signal evolves over time. Look for frequency doubling at half-revival (T_rev/2) "
            "and the collapse-revival pattern. For I₂: T_vib ≈ 267 fs, T_rev ≈ 18–22 ps.")
        info_lbl.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        info_lbl.setWordWrap(True)
        v.addWidget(info_lbl)

        self.tabs.addTab(w, "🌊  Spectrogram")

    def _build_tab_log(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 6, 6, 6)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9))
        v.addWidget(self.log_text)
        self.tabs.addTab(w, "📋  Log")

    # ── Info tab ──────────────────────────────────────────────
    def _build_tab_info(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setFont(QFont("Segoe UI", 10))
        txt.setHtml(self._info_html())
        v.addWidget(txt)
        self.tabs.addTab(w, "ℹ️  Info")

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

<h2>⚡ ULTRAFAST — Vibrational Wavepacket Simulator</h2>

<div class="box">
Based on <b>wp.for</b> (Marc Vrakking, MBI Berlin) — Modern Methods in Experimental Physics.<br>
Original Fortran code reimplemented in Python/NumPy with interactive GUI.
</div>

<h2>Physics Background</h2>

<h3>What does the simulation calculate?</h3>
<p>A femtosecond pump pulse creates a coherent superposition of vibrational eigenstates in the
B-state — a <b>vibrational wavepacket</b>. After delay <i>t</i>, a probe pulse ionizes the molecule.
The ionization probability oscillates as the wavepacket moves back and forth in the potential well.</p>

<p>The <b>beat signal</b> is:
<span class="eq">S(t) = [ Σ<sub>i</sub> PREF(i)·cos(ω<sub>i</sub>·t) ]² + [ Σ<sub>i</sub> PREF(i)·sin(ω<sub>i</sub>·t) ]²</span>
where ω<sub>i</sub> = E(v<sub>i</sub>) / ħ  and  PREF(i) = POPB(i) × COEF(i).</p>

<p>The <b>FFT power spectrum</b> of S(t) gives peaks at the <b>vibrational frequency differences</b>
Δν = E(v+1) − E(v) — directly readable as cm⁻¹.</p>

<h3>Morse Potential</h3>
<p>Both the B-state and ionic state are modelled as Morse potentials:
<span class="eq">U(R) = Te + De · (1 − e<sup>−α(R−Re)</sup>)²</span>
Parameters: <code>TEB</code>, <code>DISSB</code>, <code>ALPHAB</code>, <code>REB</code> (B-state)
and <code>TEI</code>, <code>DISSI</code>, <code>ALPHAI</code>, <code>REI</code> (ionic).</p>

<h3>Franck-Condon Factors</h3>
<p>The overlap integrals between B-state and ionic-state wavefunctions:
<span class="eq">FCF(i,j) = ⟨ψ<sub>i</sub><sup>B</sup> | ψ<sub>j</sub><sup>ion</sup>⟩</span>
determine which transitions are allowed. Calculated by the Cooley-Numerov algorithm (BWAVE subroutine).</p>

<h2>All Parameters (Fortran Names)</h2>
<table>
<tr><th>Name</th><th>Unit</th><th>Default</th><th>Description</th></tr>
<tr><td><code>WAVEB</code></td><td>nm</td><td>581</td><td>Pump wavelength. Selects which B-state levels are excited via Franck-Condon overlap.</td></tr>
<tr><td><code>BANDB</code></td><td>cm⁻¹</td><td>500</td><td>Pump bandwidth. Wider → more levels → richer wavepacket.</td></tr>
<tr><td><code>WAVEI</code></td><td>nm</td><td>345</td><td>Probe wavelength. Two-photon ionization probe.</td></tr>
<tr><td><code>BANDI</code></td><td>cm⁻¹</td><td>500</td><td>Probe bandwidth. Controls which ionic levels are reached.</td></tr>
<tr><td><code>TEMP</code></td><td>fs</td><td>100</td><td>Laser pulse duration (1/e Gaussian). Convolves the beat signal.</td></tr>
<tr><td><code>TMAX</code></td><td>fs</td><td>60 000</td><td>Maximum delay. Determines FFT resolution: Δν ≈ 1/(NFOUR·3×10⁻⁵·TSTEP).</td></tr>
<tr><td><code>NSTEP</code></td><td>—</td><td>10 000</td><td>Time steps. TSTEP = TMAX/NSTEP. NFOUR = largest 2<sup>n</sup> ≤ NSTEP, must = 8192.</td></tr>
<tr><td><code>DISSB</code></td><td>cm⁻¹</td><td>4381.5</td><td>B-state dissociation energy De.</td></tr>
<tr><td><code>ALPHAB</code></td><td>Å⁻¹</td><td>1.8431</td><td>B-state Morse curvature α.</td></tr>
<tr><td><code>REB</code></td><td>Å</td><td>3.0247</td><td>B-state equilibrium bond length Re.</td></tr>
<tr><td><code>TEB</code></td><td>cm⁻¹</td><td>15 769</td><td>B-state electronic energy Te.</td></tr>
<tr><td><code>DISSI</code></td><td>cm⁻¹</td><td>11 210.5</td><td>Ionic state De.</td></tr>
<tr><td><code>ALPHAI</code></td><td>Å⁻¹</td><td>2.0808</td><td>Ionic state α.</td></tr>
<tr><td><code>REI</code></td><td>Å</td><td>2.591</td><td>Ionic state Re.</td></tr>
<tr><td><code>TEI</code></td><td>cm⁻¹</td><td>75 098</td><td>Ionic state Te.</td></tr>
<tr><td><code>VML</code></td><td>—</td><td>25</td><td>Number of B-state vibrational levels to compute.</td></tr>
<tr><td><code>VMU</code></td><td>—</td><td>25</td><td>Number of ionic-state vibrational levels to compute.</td></tr>
<tr><td><code>MURED</code></td><td>u</td><td>63.45</td><td>Reduced mass = M/2 for homonuclear diatomic. Set via Molecule selector.</td></tr>
</table>

<h2>How to Read the Plots</h2>
<h3>📊 Overview tab</h3>
<ul>
<li><b>Top — Ionization Yield (wave.dat)</b>: Oscillating pump-probe signal vs delay in ps.
    Envelope decays due to TEMP convolution. Period ≈ 1/ωe.</li>
<li><b>Bottom — FFT Power Spectrum (fft.dat)</b>: Peaks at vibrational spacing Δν(v,v+1).
    For I₂ B-state: Δν ≈ 125 cm⁻¹ (fundamental), ≈ 250 cm⁻¹ (overtone) etc.</li>
</ul>
<h3>〰 Wavefunctions tab</h3>
<p>Left panel: B-state Morse potential + wavefunctions ψ(v) plotted at their eigeneneregy E(v).
Right panel: Ionic-state Morse + ionic wavefunctions. Adjust number of displayed levels with the spinner.</p>
<h3>📈 Populations tab</h3>
<p>Bar charts of POPB(v), COEF(v), PREF(v) — the weights in the beat signal — followed by a
table showing exact values (equivalent to INFORM1.DAT from Fortran).</p>

<h2>Other Molecules</h2>
<div class="box">
<b>This code works for any diatomic molecule</b> with:<br>
• A bound, optically accessible excited state (B-state)<br>
• An ionic state reachable by 1+n photon ionization (probe)<br>
• Known Morse parameters (Te, De, Re, α) from spectroscopy literature<br>
• A known reduced mass MURED = M₁·M₂/(M₁+M₂)
</div>

<table>
<tr><th>Molecule</th><th>MURED (u)</th><th>ωe B-state (cm⁻¹)</th><th>Notes</th></tr>
<tr><td>I₂ (default)</td><td>63.45</td><td>~126</td><td>Original wp.for parameters. Well-characterized.</td></tr>
<tr><td>Br₂</td><td>39.95</td><td>~166</td><td>Similar experiment. Change WAVEB ≈ 543 nm.</td></tr>
<tr><td>Na₂</td><td>11.50</td><td>~159</td><td>Cold molecule experiments. Lower TEI.</td></tr>
<tr><td>K₂</td><td>19.55</td><td>~92</td><td>Even slower oscillation than I₂.</td></tr>
<tr><td>ICl</td><td>~18.0</td><td>~384</td><td>Heteronuclear. MURED = m(I)·m(Cl)/(m(I)+m(Cl)).</td></tr>
</table>

<div class="warn">⚠ The molecule presets (Br₂, Na₂) use <b>approximate</b> parameters.
Always verify Morse constants against peer-reviewed spectroscopy literature before using in a report.</div>

<h2>Important: Note on Default Molecule</h2>
<div class="warn">
The default parameters (DISSB=4381.5, REB=3.0247, MURED=126.9044/2) match <b>I₂ (iodine)</b>,
consistent with the original Fortran comment: "quantum beats for <i>iodine</i> pump-probe spectra."<br>
The GUI window title says "Br₂" by convention of the course — the physics is I₂.
</div>

<h2>Wavepacket Dynamics — Lecture 1 (Vrakking 2026)</h2>

<h3>Signal formula — derivation</h3>
<p>After the pump pulse excites a superposition of vibrational eigenstates |ψᵥ⟩ with amplitudes bᵥ,
the time-dependent state is:
<span class="eq">Ψ(t) = Σᵥ bᵥ · e<sup>−iEᵥt/ℏ</sup> |ψᵥ⟩</span>
The probe samples the ionization probability, yielding the <b>quantum beat signal</b>:
<span class="eq">S(t) = [ Σᵢ PREF(i)·cos(ωᵢt) ]² + [ Σᵢ PREF(i)·sin(ωᵢt) ]²</span>
where ωᵢ = Eᵢ/ℏ and PREF(i) = POPB(i) × COEF(i).
The Fourier transform of S(t) gives peaks at energy differences Δν = E(v+1)−E(v) in cm⁻¹.</p>

<h3>Anharmonic oscillator — energy levels</h3>
<p>The Morse potential gives <b>anharmonic</b> vibrational levels:
<span class="eq">E(v) = ωe(v + ½) − ωexe(v + ½)²</span>
Spacing between consecutive levels:
<span class="eq">ΔE(v,v+1) = ωe − 2ωexe(v+1)</span>
Decreasing spacing → the wavepacket <b>dephases</b> over time (the different beat frequencies go out of phase).
</p>

<h3>Wavepacket revival times</h3>
<p>After dephasing, the wavepacket <b>revives</b> periodically.
The revival time depends on the anharmonicity ωexe:
<span class="eq">T_rev = 1 / (2 · ωexe · c) &nbsp;&nbsp; [ωexe in cm⁻¹, c in cm/fs → T in fs]</span>
<span class="eq">T_half = T_rev / 2</span>
At T_half: wavepacket reconstitutes at the <b>outer turning point</b> with double frequency.
</p>

<table>
<tr><th>I₂ quantity</th><th>Value</th><th>Relation</th></tr>
<tr><td>ωe (B-state)</td><td>125.7 cm⁻¹</td><td>ΔE(0→1) from Morse</td></tr>
<tr><td>ωexe (B-state)</td><td>~0.8 cm⁻¹</td><td>= ωe²/(4·De) for Morse</td></tr>
<tr><td>T_vib</td><td>≈ 267 fs</td><td>= 1/(ωe·c) = 1/(125.7×3e-5)</td></tr>
<tr><td>T_half_rev</td><td>≈ 17–22 ps</td><td>= 1/(4·ωexe·c)</td></tr>
<tr><td>T_rev</td><td>≈ 34–44 ps</td><td>= 1/(2·ωexe·c)</td></tr>
</table>

<div class="box">
<b>Revival markers</b> (T/2, T, 3T/2, …) are shown as dashed orange lines in the Overview
and green lines in the Spectrogram tab whenever simulation results are available.
Use the <b>Presets → Wavepacket Revivals</b> section to load TMAX large enough to see them.
</div>

<h3>Spectrogram (time-frequency analysis)</h3>
<p>The windowed STFT (Gabor transform):
<span class="eq">F(ω,τ) = ∫ S(t) · g(t−τ) · e<sup>−iωt</sup> dt</span>
where g(t−τ) = exp(−(t−τ)²/σ²) is a Gaussian window.
The spectrogram |F(ω,τ)|² shows how the frequency content evolves over time.
Key signatures:
</p>
<ul>
<li>At T/2: the fundamental frequency peak <b>doubles</b> (half-revival)</li>
<li>At T_rev: the fundamental peak <b>returns</b> (full revival)</li>
<li>Fractional revivals (T/4, T/3, …) appear as multiple frequency components</li>
</ul>

<h2>Atomic Units  (Working Group, §1)</h2>

<table>
<tr><th>Quantity</th><th>Symbol</th><th>SI value</th><th>Relation</th></tr>
<tr><td>Bohr radius</td><td>a₀</td><td>5.292 × 10⁻¹¹ m</td><td>a₀ = 4πε₀ℏ²/(meе²)</td></tr>
<tr><td>Hartree energy</td><td>EH</td><td>27.211 eV = 4.360×10⁻¹⁸ J</td><td>EH = meе⁴/((4πε₀)²ℏ²)</td></tr>
<tr><td>Velocity</td><td>v₀</td><td>2.188×10⁶ m/s</td><td>½mev₀² = EH/2</td></tr>
<tr><td>Time</td><td>τ₀</td><td>2.419×10⁻¹⁷ s = 24.19 as</td><td>τ₀ = a₀/v₀</td></tr>
<tr><td>Electric field</td><td>F₀</td><td>5.14×10⁹ V/cm</td><td>F(a₀) = е/(4πε₀a₀²)</td></tr>
<tr><td>Intensity</td><td>I₀</td><td>3.51×10¹⁶ W/cm²</td><td>½ε₀c·F₀²</td></tr>
</table>

<h3>Ponderomotive energy</h3>
<p>The cycle-averaged kinetic energy of a free electron in a laser field:
<span class="eq">Up = e²E₀² / (4meω²)  =  q²E₀² / (4meω²)</span>
In practical units:
<span class="eq">Up [eV] = 9.33 × 10⁻¹⁴ × I [W/cm²] × λ² [µm]</span>
Examples:
</p>
<table>
<tr><th>Laser</th><th>I (W/cm²)</th><th>λ (µm)</th><th>Up (eV)</th></tr>
<tr><td>Typical 800 nm Ti:Sa</td><td>10¹⁴</td><td>0.8</td><td>6.0</td></tr>
<tr><td>Mid-IR, 2 µm</td><td>10¹⁴</td><td>2.0</td><td>37.4</td></tr>
<tr><td>Ionization threshold (I₂)</td><td>3.5×10¹⁶</td><td>0.8</td><td>210</td></tr>
</table>

<div class="warn">⚠ In atomic units: Up = E₀²/(4ω²) where ω and E₀ are in a.u. The total XUV photon energy
in HHG can reach up to Ip + 3.17·Up (cut-off law).</div>
"""

    # ── Study Questions tab ───────────────────────────────────
    def _build_tab_questions(self):
        w = QWidget()
        outer_v = QVBoxLayout(w)
        outer_v.setContentsMargins(10, 10, 10, 10)
        outer_v.setSpacing(8)

        hdr = QLabel("Quick Presets  —  Study Questions (Vrakking)")
        hdr.setStyleSheet("color:#64c8ff; font-size:13px; font-weight:bold;")
        outer_v.addWidget(hdr)

        sub = QLabel("Click a preset to load parameters, then Run Simulation to see the effect.")
        sub.setStyleSheet("color:#7090b0; font-size:10px;")
        outer_v.addWidget(sub)

        # ── preset groups ──────────────────────────────────────
        def _section(title):
            lbl = QLabel(title)
            lbl.setStyleSheet(
                "color:#64c8ff; font-size:11px; font-weight:bold; "
                "padding:6px 0 2px 0; border-bottom:1px solid #2e4a6a;")
            outer_v.addWidget(lbl)

        def _btn_row(presets):
            row_w = QWidget()
            rh = QHBoxLayout(row_w)
            rh.setContentsMargins(0, 0, 0, 0)
            rh.setSpacing(6)
            for title, detail, params in presets:
                btn = QPushButton(f"{title}\n{detail}")
                btn.setFixedHeight(52)
                btn.setStyleSheet(
                    "QPushButton { background:#0a2030; border:1px solid #2e5a8a; "
                    "color:#a8d8ff; font-size:10px; border-radius:6px; padding:6px 12px; "
                    "text-align:left; }"
                    "QPushButton:hover { background:#1e3a5a; color:#fff; border-color:#64c8ff; }")
                p_copy = dict(params)
                btn.clicked.connect(
                    lambda checked, pc=p_copy: self._apply_question_params(pc))
                rh.addWidget(btn)
            rh.addStretch()
            outer_v.addWidget(row_w)

        _section("FFT Resolution  (Q1–Q3)")
        _btn_row([
            ("Q1: Best FFT resolution",
             "TMAX=120k, NSTEP=8192",
             {'TMAX': 120000.0, 'NSTEP': 8192}),
            ("Q2a: TMAX ×1.5  (finer Δν)",
             "TMAX=90k, NSTEP=8000",
             {'TMAX': 90000.0, 'NSTEP': 8000}),
            ("Q2b: TMAX ×0.5  (coarser Δν)",
             "TMAX=30k, NSTEP=5000",
             {'TMAX': 30000.0, 'NSTEP': 5000}),
        ])
        _btn_row([
            ("Q3a: Small dt  (high Nyquist)",
             "NSTEP=8192, dt≈7.3 fs",
             {'TMAX': 60000.0, 'NSTEP': 8192}),
            ("Q3b: Large dt  (low Nyquist)",
             "NSTEP=4096, dt≈14.6 fs",
             {'TMAX': 60000.0, 'NSTEP': 4096}),
        ])

        _section("Laser Bandwidth  (Q5)")
        _btn_row([
            ("Q5a: Narrow pump+probe",
             "BANDB=200, BANDI=200 cm⁻¹",
             {'BANDB': 200.0, 'BANDI': 200.0}),
            ("Q5b: Broad pump+probe",
             "BANDB=800, BANDI=800 cm⁻¹",
             {'BANDB': 800.0, 'BANDI': 800.0}),
            ("Q5c: Very broad pump",
             "BANDB=1000, BANDI=500 cm⁻¹",
             {'BANDB': 1000.0, 'BANDI': 500.0}),
        ])

        _section("Wavepacket Revivals  (I₂ B-state, lecture §3)")
        _btn_row([
            ("Default (T≈267 fs, 10 cycles)",
             "TMAX=60k, NSTEP=8192",
             {'TMAX': 60000.0, 'NSTEP': 8192}),
            ("Half-revival  (~17–22 ps)",
             "TMAX=80k, NSTEP=8192",
             {'TMAX': 80000.0, 'NSTEP': 8192}),
            ("Full revival  (~34–44 ps)",
             "TMAX=160k, NSTEP=8192",
             {'TMAX': 160000.0, 'NSTEP': 8192}),
        ])
        _btn_row([
            ("Long-range: 3× revival",
             "TMAX=300k, NSTEP=8192",
             {'TMAX': 300000.0, 'NSTEP': 8192}),
            ("Full exploration (400k fs)",
             "TMAX=400k, NSTEP=8192",
             {'TMAX': 400000.0, 'NSTEP': 8192}),
        ])

        ref = QLabel(
            "<span style='color:#506880; font-size:9px;'>"
            "Q4: Run default → check Populations tab INFORM1 table → "
            "compare ΔE(v,v+1) with FFT peaks near 100 and 200 cm⁻¹.  "
            "After loading a preset, click ▶ Run Simulation on the left panel."
            "</span>")
        ref.setWordWrap(True)
        outer_v.addWidget(ref)
        outer_v.addStretch()
        self.tabs.addTab(w, "❓  Presets")

    def _make_status_bar(self):
        bar = QWidget()
        bar.setFixedHeight(32)
        bar.setStyleSheet("background:#111c28; border-radius:4px;")
        h = QHBoxLayout(bar)
        h.setContentsMargins(10, 2, 10, 2)
        self.status_lbl = QLabel("Ready. Set parameters and click Run.")
        self.status_lbl.setStyleSheet("color:#7090b0;")
        h.addWidget(self.status_lbl)
        h.addStretch()
        self.progress = QProgressBar()
        self.progress.setFixedWidth(200)
        self.progress.setValue(0)
        h.addWidget(self.progress)
        return bar

    # ══════════════════════════════════════════════════════════
    #  Parameter logic
    # ══════════════════════════════════════════════════════════
    def _apply_defaults(self):
        from physics_engine import DEFAULT_PARAMS
        for name, row in self._param_rows.items():
            if name in DEFAULT_PARAMS:
                row.set_value(DEFAULT_PARAMS[name])
                self._params[name] = DEFAULT_PARAMS[name]
        self._params.update({
            'RMIN': 2.0, 'RMAX': 7.0, 'N': 1000,
            'EPS': 0.005, 'ITMAX': 50, 'MURED': 126.9044 / 2.0,
        })
        self._update_fft_info()

    def _param_changed(self, name, value):
        self._params[name] = value
        if name in ('TMAX', 'NSTEP'):
            self._update_fft_info()

    def _update_fft_info(self):
        tmax  = self._params.get('TMAX',  60000.0)
        nstep = int(self._params.get('NSTEP', 10000))
        if nstep < 2: return
        tstep = tmax / nstep
        nfour = 2 ** int(math.log(nstep) / math.log(2))
        df    = 1.0 / nfour / 3.0e-5 / tstep if tstep > 0 else 0.0
        f_max = df * nfour / 2.0
        ok    = nfour == 8192
        col   = "#00ff88" if ok else "#ffb830"
        self.fft_info.setText(
            f"<span style='color:{col}'>"
            f"TSTEP = {tstep:.2f} fs &nbsp;|&nbsp; "
            f"NFOUR = {nfour} {'✔' if ok else '⚠ need 8192'}<br>"
            f"Δν = {df:.3f} cm⁻¹ &nbsp;|&nbsp; "
            f"ν_max = {f_max:.1f} cm⁻¹ (Nyquist)"
            f"</span>")

    def _collect_params(self):
        p = dict(self._params)
        for name, row in self._param_rows.items():
            p[name] = row.get_value()
        for k in ('NSTEP', 'VML', 'VMU'):
            if k in p: p[k] = int(p[k])
        return p

    # ══════════════════════════════════════════════════════════
    #  Simulation
    # ══════════════════════════════════════════════════════════
    def _run_sim(self):
        if self._sim_worker and self._sim_worker.isRunning():
            return
        self.run_btn.setEnabled(False)
        self.run_btn.setText("⏳  Running...")
        self.progress.setValue(0)
        self._log("Starting simulation...")
        self._sim_worker = SimWorker(self._collect_params())
        self._sim_worker.progress.connect(
            lambda p, m: (self.progress.setValue(p),
                          self.status_lbl.setText(m)))
        self._sim_worker.finished.connect(self._sim_done)
        self._sim_worker.error.connect(self._sim_error)
        self._sim_worker.start()

    def _sim_done(self, r):
        self._results = r
        self.run_btn.setEnabled(True)
        self.run_btn.setText("▶  Run Simulation")
        self.progress.setValue(100)
        self.status_lbl.setText("Simulation complete.")
        self._log("Simulation complete.")
        self._plot_all(r)
        self._save_dat(r)

    def _sim_error(self, msg):
        self.run_btn.setEnabled(True)
        self.run_btn.setText("▶  Run Simulation")
        self.progress.setValue(0)
        self.status_lbl.setText("Error — see Log tab.")
        self._log("ERROR:\n" + msg)
        for i in range(self.tabs.count()):
            if "Log" in self.tabs.tabText(i):
                self.tabs.setCurrentIndex(i)
                break

    # ══════════════════════════════════════════════════════════
    #  Fortran compile
    # ══════════════════════════════════════════════════════════
    def _compile_and_run(self):
        if self._fort_worker and self._fort_worker.isRunning():
            return
        source = os.path.join(WORK_DIR, "_edit_temp.for")
        try:
            with open(source, 'w') as f:
                f.write(self._fort_dialog.get_text())
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e)); return

        self._fort_dialog.log_box.clear()
        self._fort_dialog.set_compiling(True)
        self._fort_dialog.set_status("Compiling...")

        self._fort_worker = FortranWorker(source, WORK_DIR)
        self._fort_worker.log_line.connect(self._fort_dialog.append_log)
        self._fort_worker.finished.connect(self._fort_done)
        self._fort_worker.start()

    def _fort_done(self, ok, msg):
        self._fort_dialog.set_compiling(False)
        self._fort_dialog.set_status(
            ("✔  " if ok else "✗  ") + msg.split('\n')[0], ok)
        self._log(("Fortran OK: " if ok else "Fortran ERR: ") + msg)
        if ok:
            self._reload_dat_plot()

    def _reload_dat_plot(self):
        # Fortran writes to WORK_DIR (root); Python sim writes to _OUT_DIR.
        # Try both locations.
        def _try_load(folder):
            w = np.loadtxt(os.path.join(folder, 'wave.dat'), comments='#')
            f = np.loadtxt(os.path.join(folder, 'fft.dat'),  comments='#')
            return w, f
        try:
            try:
                wave, fft_d = _try_load(WORK_DIR)
            except Exception:
                wave, fft_d = _try_load(_OUT_DIR)
            r = dict(wave_time=wave[:,0], wave_signal=wave[:,1],
                     fft_freq=fft_d[:,0], fft_power=fft_d[:,1],
                     EL=np.array([]), EU=np.array([]),
                     PSL=np.array([]), PSU=np.array([]),
                     ULO=np.array([]), UUP=np.array([]),
                     R=np.array([]), POPB=np.array([]),
                     COEF=np.array([]), PREF=np.array([]),
                     IMIN=0, IMAX=0)
            self._plot_overview(r)
            self.tabs.setCurrentIndex(0)
            self._log("Reloaded wave.dat + fft.dat from Fortran output.")
        except Exception as e:
            self._log(f"Could not reload .dat: {e}")

    # ══════════════════════════════════════════════════════════
    #  Plotting
    # ══════════════════════════════════════════════════════════
    def _plot_all(self, r):
        self._plot_overview(r)
        self._plot_wavefunctions(r)
        self._plot_populations(r)
        self._plot_spectrogram(r)

    def _plot_overview(self, r):
        self.plot_overview.clear_all()
        ax1, ax2 = self.plot_overview.axes

        t_ps   = r['wave_time'] / 1000.0
        signal = r['wave_signal']
        ax1.plot(t_ps, signal, color='#64c8ff', lw=0.8)
        ax1.set_xlabel('Pump-probe delay (ps)')
        ax1.set_ylabel('Ion signal (norm.)')
        ax1.set_title('Ionization Yield  ←  wave.dat')

        # ── revival markers ──────────────────────────────────
        EL = r.get('EL', np.array([]))
        if len(EL) >= 3:
            de0  = EL[1] - EL[0]           # ≈ ωe (cm⁻¹)
            de1  = EL[2] - EL[1]
            xewe = (de0 - de1) / 2.0       # ωexe (cm⁻¹)
            if xewe > 0.001:
                t_vib = 1.0 / (de0  * 3e-5) / 1000   # ps
                t_rev = 1.0 / (2.0 * xewe * 3e-5) / 1000  # full revival ps
                tmax  = t_ps[-1]
                rev_marks = {
                    t_rev * 0.5: 'T/2',  t_rev: 'T_rev',
                    t_rev * 1.5: '3T/2', t_rev * 2.0: '2T',
                }
                for tm, lbl in rev_marks.items():
                    if tm > tmax:
                        continue
                    col = '#ff9040' if 'T_rev' in lbl or '2T' in lbl else '#ffb870'
                    ax1.axvline(tm, color=col, lw=0.8, ls='--', alpha=0.55)
                    ax1.text(tm, 0.97, lbl, transform=ax1.get_xaxis_transform(),
                             fontsize=7, color=col, ha='center', va='top')

        freq, power = r['fft_freq'], r['fft_power']
        mask = freq < 600
        if np.any(mask):
            pmax = max(np.max(power[mask]), 1e-30)
            ax2.plot(freq[mask], power[mask] / pmax,
                     color='#ff9040', lw=1.0)
            # annotate top peaks — deduplicate by min spacing, stagger y offsets
            top_idx = np.argsort(power[mask])[::-1]
            labeled, offsets = [], [8, 22, 36, 50, 64]  # stagger heights (points)
            label_count = 0
            for idx in top_idx:
                if label_count >= 5:
                    break
                f, p = freq[mask][idx], power[mask][idx] / pmax
                if p < 0.05:
                    continue
                # skip if another label is within 8 cm⁻¹
                if any(abs(f - lf) < 8 for lf in labeled):
                    continue
                labeled.append(f)
                yoff = offsets[label_count % len(offsets)]
                kw = dict(
                    xy=(f, p),
                    xytext=(0, yoff), textcoords='offset points',
                    fontsize=8, color='#ffb870',
                    ha='center', va='bottom',
                )
                if yoff > 10:
                    kw['arrowprops'] = dict(arrowstyle='-', color='#ffb870',
                                            lw=0.6, alpha=0.5)
                ax2.annotate(f'{f:.1f}', **kw)
                label_count += 1
        ax2.set_xlabel('Frequency (cm⁻¹)')
        ax2.set_ylabel('Power (norm.)')
        ax2.set_title('FFT Power Spectrum  ←  fft.dat')
        self.plot_overview.draw()

    def _plot_wavefunctions(self, r):
        if not len(r.get('EL', [])): return
        n = self.wf_spin.value()
        self.plot_wf.clear_all()
        ax_b = self.plot_wf.axes[0]   # top: B-state
        ax_i = self.plot_wf.axes[1]   # bottom: Ionic

        R   = r['R']
        ULO = r['ULO']
        UUP = r['UUP']
        EL  = r['EL']
        PSL = r['PSL']
        EU  = r['EU']
        PSU = r['PSU']
        n_lo = min(n, len(EL))
        n_up = min(n, len(EU))

        # ── TOP: B-state ──────────────────────────────────────
        # potential: thick dashed cyan
        ax_b.plot(R, ULO, color='#3ab0ff', lw=2.5, ls='--',
                  label='B-state  V(R)', zorder=5)

        c_lo     = plt.cm.cool(np.linspace(0.15, 0.95, max(1, n_lo)))
        # scale wavefunction to ~40% of the gap between adjacent levels (or 800 cm-1 min)
        if n_lo >= 2:
            gap_lo = np.min(np.diff(EL[:n_lo]))
        else:
            gap_lo = 800.0
        scale_lo = max(gap_lo * 0.40, 300.0)

        for i in range(n_lo):
            e   = EL[i]
            psi = PSL[i] / (np.max(np.abs(PSL[i])) + 1e-30)
            # energy level tick line — light, short
            ax_b.axhline(e, color=c_lo[i], lw=1.0, ls='-', alpha=0.35, zorder=3)
            # wavefunction — solid, prominent
            ax_b.plot(R, e + psi * scale_lo, color=c_lo[i], lw=2.0,
                      alpha=0.95, zorder=4)
            # label on the right side where potential is flat
            ax_b.text(5.1, e, f'v = {i}',
                      fontsize=10, color=c_lo[i],
                      va='center', ha='left', fontweight='bold')

        ax_b.set_ylabel('Energy  (cm⁻¹)', fontsize=12)
        ax_b.set_title('B-state  —  Morse potential (dashed)  +  wavefunctions (solid)',
                       fontsize=12, pad=6, color='#64c8ff')
        ax_b.set_xlim(2.0, 5.8)
        # zoom y to the bound region: from V_min to just above top shown level
        b_ylo = ULO.min() - scale_lo * 0.5
        b_yhi = EL[n_lo - 1] + scale_lo * 2.0 if n_lo > 0 else ULO.min() + 5000
        ax_b.set_ylim(b_ylo, b_yhi)
        ax_b.legend(fontsize=10, loc='upper left',
                    framealpha=0.55, edgecolor='#2e4a6a')
        ax_b.tick_params(labelsize=10)

        # ── BOTTOM: Ionic state ───────────────────────────────
        # potential: thick dashed orange-red
        ax_i.plot(R, UUP, color='#ff7040', lw=2.5, ls='--',
                  label='Ionic  V(R)', zorder=5)

        c_up = plt.cm.autumn(np.linspace(0.05, 0.85, max(1, n_up)))
        if n_up >= 2:
            gap_up = np.min(np.diff(EU[:n_up]))
        else:
            gap_up = 200.0
        scale_up = max(gap_up * 0.40, 150.0)

        for i in range(n_up):
            e   = EU[i]
            psi = PSU[i] / (np.max(np.abs(PSU[i])) + 1e-30)
            ax_i.axhline(e, color=c_up[i], lw=1.0, ls='-', alpha=0.35, zorder=3)
            ax_i.plot(R, e + psi * scale_up, color=c_up[i], lw=2.0,
                      alpha=0.95, zorder=4)
            ax_i.text(5.1, e, f'v = {i}',
                      fontsize=10, color=c_up[i],
                      va='center', ha='left', fontweight='bold')

        ax_i.set_xlabel('R  (Å)', fontsize=12)
        ax_i.set_ylabel('Energy  (cm⁻¹)', fontsize=12)
        ax_i.set_title('Ionic state  —  Morse potential (dashed)  +  wavefunctions (solid)',
                       fontsize=12, pad=6, color='#ff9060')
        ax_i.set_xlim(2.0, 5.8)
        i_ylo = UUP.min() - scale_up * 0.5
        i_yhi = EU[n_up - 1] + scale_up * 2.0 if n_up > 0 else UUP.min() + 2000
        ax_i.set_ylim(i_ylo, i_yhi)
        ax_i.legend(fontsize=10, loc='upper left',
                    framealpha=0.55, edgecolor='#2e4a6a')
        ax_i.tick_params(labelsize=10)

        self.plot_wf.fig.tight_layout(rect=[0, 0, 1, 1], h_pad=3.0)
        self.plot_wf.draw()

    def _replot_wf(self):
        if self._results: self._plot_wavefunctions(self._results)

    def _plot_populations(self, r):
        if not len(r.get('POPB', [])): return
        self.plot_pop.clear_all()
        ax1, ax2, ax3 = self.plot_pop.axes
        v = np.arange(len(r['POPB']))
        def norm(a): m = np.max(np.abs(a)); return a/m if m > 1e-30 else a
        ax1.bar(v, norm(r['POPB']), color='#64c8ff', alpha=0.8)
        ax1.set_title('POPB  (B-state population)')
        ax1.set_xlabel('v (quantum number)'); ax1.set_ylabel('norm.')
        ax2.bar(v, norm(r['COEF']), color='#ff9040', alpha=0.8)
        ax2.set_title('COEF  (ionic coupling)')
        ax2.set_xlabel('v (quantum number)'); ax2.set_ylabel('norm.')
        ax3.bar(v, norm(r['PREF']), color='#40ff90', alpha=0.8)
        ax3.axvspan(r['IMIN']-.5, r['IMAX']+.5, alpha=0.12,
                    color='#40ff90',
                    label=f"Active v: {r['IMIN']}–{r['IMAX']}")
        ax3.set_title('PREF  (beat weights)')
        ax3.set_xlabel('v (quantum number)'); ax3.set_ylabel('norm.')
        ax3.legend(fontsize=8)
        self.plot_pop.draw()
        # ── INFORM1.DAT table ─────────────────────────────────
        EL = r.get('EL', np.array([]))
        POPB = r['POPB']
        COEF = r['COEF']
        PREF = r['PREF']
        n = min(len(EL), len(POPB), len(COEF), len(PREF))
        if n > 0 and hasattr(self, 'inform1_table'):
            rows = []
            rows.append(
                "<table><tr>"
                "<th>v</th><th>E(v)  cm⁻¹</th><th>ΔE(v,v+1)  cm⁻¹</th>"
                "<th>POPB(v)</th><th>COEF(v)</th><th>PREF(v)</th>"
                "</tr>")
            for i in range(n):
                de = f"{EL[i+1]-EL[i]:.3f}" if i+1 < len(EL) else "—"
                active = r['IMIN'] <= i <= r['IMAX']
                bg = "background:#0a2510;" if active else ""
                rows.append(
                    f"<tr style='{bg}'>"
                    f"<td>{i}</td>"
                    f"<td>{EL[i]:.3f}</td>"
                    f"<td>{de}</td>"
                    f"<td>{POPB[i]:.5f}</td>"
                    f"<td>{COEF[i]:.5f}</td>"
                    f"<td>{PREF[i]:.5f}</td>"
                    f"</tr>")
            rows.append("</table>")
            html = (
                "<style>"
                "body{background:#111c28;color:#c8d8e8;font-family:Consolas;font-size:9pt;}"
                "table{border-collapse:collapse;width:100%;}"
                "th{background:#162030;color:#64c8ff;padding:4px 8px;border:1px solid #2e4a6a;}"
                "td{padding:3px 8px;border:1px solid #1e3040;}"
                "</style>"
                "<h3 style='color:#64c8ff;margin:6px 0;'>INFORM1.DAT — vibrational level data</h3>"
                "<p style='color:#506880;font-size:8pt;margin:2px 0 6px 0;'>"
                "Green rows = active levels contributing to beat signal (IMIN to IMAX). "
                "ΔE(v,v+1) = vibrational spacing → matches FFT peaks.</p>"
            ) + "".join(rows)
            self.inform1_table.setHtml(html)

    # ══════════════════════════════════════════════════════════
    #  Spectrogram (STFT) computation
    # ══════════════════════════════════════════════════════════
    def _compute_stft(self, t_fs, signal, sigma_fs=3000, n_windows=200, max_freq=400):
        """
        Compute windowed short-time Fourier transform (Gabor transform).
        Returns (t_ps, freqs_cm, stft_power) where stft_power has shape
        (len(freqs_cm), n_windows).
        """
        dt = t_fs[1] - t_fs[0]          # fs per sample
        n  = len(signal)
        nfour = 2 ** int(np.log2(n))     # largest power-of-2 ≤ n

        # frequency axis
        freqs_all = np.arange(nfour // 2 + 1) / (nfour * dt * 3e-5)   # cm⁻¹
        fmask     = freqs_all <= max_freq

        # window centre positions — keep them > 2σ from the edges
        margin    = max(2 * sigma_fs, t_fs[-1] * 0.02)
        t_cen     = np.linspace(t_fs[0] + margin, t_fs[-1] - margin, n_windows)

        stft = np.zeros((int(fmask.sum()), n_windows), dtype=np.float64)
        hann = 1.0 - np.cos(2 * np.pi * np.arange(nfour) / (nfour - 1))

        for j, tc in enumerate(t_cen):
            win     = np.exp(-0.5 * ((t_fs - tc) / sigma_fs) ** 2)
            sw      = signal * win
            sw_cut  = sw[:nfour] * hann
            fft_val = np.abs(np.fft.rfft(sw_cut)) ** 2
            stft[:, j] = fft_val[fmask]

        return t_cen / 1000.0, freqs_all[fmask], stft

    def _plot_spectrogram(self, r):
        """Draw STFT spectrogram on plot_spec canvas."""
        if not len(r.get('wave_time', [])):
            return
        t_fs   = r['wave_time']
        signal = r['wave_signal']
        if len(t_fs) < 64:
            return

        sigma    = self.spec_sigma.value()
        max_freq = self.spec_maxfreq.value()

        try:
            t_ps, freqs, stft = self._compute_stft(t_fs, signal,
                                                    sigma_fs=sigma, n_windows=200,
                                                    max_freq=max_freq)
        except Exception as exc:
            self._log(f"Spectrogram error: {exc}")
            return

        self.plot_spec.clear_all()
        ax = self.plot_spec.axes[0]

        # normalise each time column to [0,1] for better visibility
        col_max = stft.max(axis=0, keepdims=True)
        col_max[col_max < 1e-30] = 1.0
        stft_norm = stft / col_max

        ax.pcolormesh(t_ps, freqs, stft_norm,
                      cmap='inferno', shading='auto', vmin=0, vmax=1)
        ax.set_xlabel('Pump-probe delay (ps)', fontsize=11)
        ax.set_ylabel('Frequency  (cm⁻¹)', fontsize=11)
        ax.set_title(f'Spectrogram — σ = {sigma} fs  |  windowed STFT', fontsize=12)

        # overlay expected revival markers derived from energy levels
        EL = r.get('EL', np.array([]))
        if len(EL) >= 3:
            de0   = EL[1] - EL[0]
            de1   = EL[2] - EL[1]
            xewe  = (de0 - de1) / 2.0          # ωexe in cm⁻¹
            t_vib = 1.0 / (de0 * 3e-5) / 1000  # ps
            if xewe > 0:
                t_rev = 1.0 / (2.0 * xewe * 3e-5) / 1000   # full revival (ps)
                tmax  = t_ps[-1]
                markers = []
                k = 0.5
                while k * t_rev <= tmax * 1.05:
                    markers.append((k, t_rev))
                    k += 0.5
                labels = {0.5: 'T/2', 1.0: 'T', 1.5: '3T/2', 2.0: '2T',
                          2.5: '5T/2', 3.0: '3T'}
                for km, tr in markers:
                    tm = km * tr
                    lbl = labels.get(km, f'{km}T')
                    ax.axvline(tm, color='#00ff88', lw=0.8, ls='--', alpha=0.6)
                    ax.text(tm, freqs[-1] * 0.96, lbl,
                            fontsize=8, color='#00ff88', ha='center', va='top')

        self.plot_spec.draw()

    def _replot_spectrogram(self):
        if self._results:
            self._plot_spectrogram(self._results)

    # ══════════════════════════════════════════════════════════
    #  Save .dat files
    # ══════════════════════════════════════════════════════════
    def _save_dat(self, r):
        try:
            os.makedirs(_OUT_DIR, exist_ok=True)
            with open(os.path.join(_OUT_DIR, 'wave.dat'), 'w') as f:
                for t, s in zip(r['wave_time'], r['wave_signal']):
                    f.write(f"{t:12.4f}  {s:14.7E}\n")
            with open(os.path.join(_OUT_DIR, 'fft.dat'), 'w') as f:
                for fr, pw in zip(r['fft_freq'], r['fft_power']):
                    f.write(f"{fr:12.4f}  {pw:14.7E}\n")
            self._log(f"Saved wave.dat and fft.dat → output/")
        except Exception as e:
            self._log(f"Could not save .dat: {e}")

    # ══════════════════════════════════════════════════════════
    #  Molecule / question presets
    # ══════════════════════════════════════════════════════════
    def _apply_preset(self, mol_name):
        """Apply a molecule preset — update all matching param rows + MURED note."""
        preset = MOLECULE_PRESETS.get(mol_name, {})
        for k, v in preset.items():
            if k.startswith('_'):
                continue
            if k in self._param_rows:
                self._param_rows[k].set_value(v)
                self._params[k] = v
            elif k == 'MURED':
                self._params['MURED'] = v
        # update note label
        note = preset.get('_desc', '')
        self.mol_note.setText(note.split('\n')[0])  # first line only
        self._update_fft_info()
        self._log(f"Preset applied: {mol_name}")

    def _apply_question_params(self, params):
        """Apply a subset of params from a study-question preset button."""
        for k, v in params.items():
            if k in self._param_rows:
                self._param_rows[k].set_value(v)
                self._params[k] = v
        self._update_fft_info()

    # ══════════════════════════════════════════════════════════
    #  Log
    # ══════════════════════════════════════════════════════════
    def _log(self, msg):
        self.log_text.append(msg)
        self.log_text.moveCursor(QTextCursor.MoveOperation.End)


# ══════════════════════════════════════════════════════════════
#  Entry point
# ══════════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ULTRAFAST")
    app.setStyleSheet(OCEAN_QSS)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
