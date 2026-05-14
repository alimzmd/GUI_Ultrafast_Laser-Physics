# -*- coding: utf-8 -*-
"""
Working Group 3 — Strong-Field Ionization GUI
==============================================
PyQt6 · Ocean Breeze dark theme  (same design as ULTRAFAST Wavepacket GUI)

Physics:
  • TDSE (tdse1d.for)  — exact quantum, 1D grid
  • SFA1 (sfa1.for)    — semiclassical photoelectron momentum map
  • SFA2 (sfa2.for)    — selected single trajectory

Run:  py -3 app/gui.py   (from working_group_3/)
"""

import sys, os, subprocess, traceback, math, re
import numpy as np

# ── Base directories ──────────────────────────────────────────
_APP_DIR  = os.path.dirname(os.path.abspath(__file__))   # working_group_3/app/
_ROOT_DIR = os.path.dirname(_APP_DIR)                    # working_group_3/
_OUT_DIR  = os.path.join(_ROOT_DIR, 'output')            # working_group_3/output/
_RUNS_DIR = os.path.join(_OUT_DIR, 'runs')               # working_group_3/output/runs/

G77_PATH  = r"C:\MinGW\bin\g77.exe"
WORK_DIR  = _ROOT_DIR   # Fortran runs here; .dat files land here

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QSlider, QDoubleSpinBox, QSpinBox,
    QPushButton, QGroupBox, QSplitter, QTextEdit, QGridLayout,
    QFileDialog, QMessageBox, QProgressBar, QScrollArea,
    QSizePolicy, QComboBox, QFrame, QDialog, QCheckBox,
)
from PyQt6.QtCore  import Qt, QThread, pyqtSignal
from PyQt6.QtGui   import (QFont, QTextCursor, QSyntaxHighlighter,
                            QTextCharFormat, QColor)

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

# ══════════════════════════════════════════════════════════════
#  Ocean Breeze QSS  (identical to ULTRAFAST GUI)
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
QCheckBox                     { color:#c8d8e8; spacing:6px; }
QCheckBox::indicator          { width:14px; height:14px; border:1px solid #2e4a6a;
                                 border-radius:3px; background:#162030; }
QCheckBox::indicator:checked  { background:#64c8ff; }
"""

# ── matplotlib dark style ──────────────────────────────────────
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

# ── Editor themes ──────────────────────────────────────────────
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


EDITOR_THEMES = {
    "Ocean Dark"    : ("background:#111c28; color:#c8d8e8;",  "Consolas", 10),
    "Monokai"       : ("background:#272822; color:#f8f8f2;",  "Consolas", 10),
    "Solarized Dark": ("background:#002b36; color:#839496;",  "Courier New", 10),
    "GitHub Light"  : ("background:#ffffff; color:#24292e;",  "Consolas", 10),
    "Nord"          : ("background:#2e3440; color:#d8dee9;",  "Cascadia Code,Consolas", 10),
    "Dracula"       : ("background:#282a36; color:#f8f8f2;",  "Consolas", 10),
}

# ══════════════════════════════════════════════════════════════
#  Parameter definitions
#  (key, label, default, min, max, decimals, unit, tooltip)
# ══════════════════════════════════════════════════════════════
TDSE_PARAMS = [
    ("SEC",   "Grid & Time", None, None, None, None, None, None),
    ("dx",    "dx",    0.2,   0.05,  1.0,  3, "a.u.", "Grid spacing. Smaller → more accurate, slower."),
    ("dt",    "dt",    0.05,  0.005, 0.5,  4, "a.u.", "Time step for Crank-Nicolson propagation."),
    ("xcap",  "xcap",  1500., 200.,  3000.,0, "a.u.", "Starting point of the absorbing boundary (CAP)."),
    ("etacap","etacap",5e-4,  1e-5,  1e-2, 5, "",     "CAP steepness parameter eta."),
    ("asoft", "asoft", 1.0,   0.1,   5.0,  2, "a.u.", "Soft-core Coulomb parameter: V(x)=-1/sqrt(x^2+a^2)."),
    ("SEC",   "Relaxation & Propagation", None, None, None, None, None, None),
    ("irelax","irelax",1000,  100,   5000, 0, "steps","Imaginary-time relaxation steps to find ground state."),
    ("iloopmax","iloopmax",40000,1000,200000,0,"steps","Real-time propagation steps."),
    ("SEC",   "Laser Pulse", None, None, None, None, None, None),
    ("ncycles","ncycles",10,  2,     30,   0, "cyc",  "Number of laser cycles in the sin^2 envelope."),
    ("omega", "omega",  0.057,0.02,  0.2,  4, "a.u.", "Laser angular frequency. 0.057 a.u. ~ 800 nm."),
    ("peakfield","peakfield",0.057,0.001,0.5,4,"a.u.","Peak electric field E0. Intensity I = E0^2 / (8pi/c)."),
    ("delay", "delay",  100., 0.,    500., 1, "a.u.", "Delay of pulse centre from t=0."),
]

SFA_PARAMS = [
    ("SEC",   "Laser & Atom", None, None, None, None, None, None),
    ("omega", "omega",  0.057, 0.02, 0.2,  4, "a.u.", "Laser angular frequency."),
    ("field", "field",  0.057, 0.001,0.5,  4, "a.u.", "Peak electric field strength E0."),
    ("ip",    "ip",     0.5,   0.1,  2.0,  3, "a.u.", "Ionization potential Ip. Hydrogen: 0.5 a.u."),
    ("SEC",   "Momentum Grid", None, None, None, None, None, None),
    ("ii1",   "pz min", -400, -6000,  0,   0, "idx",  "Min index along laser axis (pz = idx * pstep)."),
    ("ii2",   "pz max",  400,    0, 6000,  0, "idx",  "Max index along laser axis."),
    ("jj1",   "pr min", -200, -2000,  0,   0, "idx",  "Min index perp. to laser axis."),
    ("jj2",   "pr max",  200,    0, 2000,  0, "idx",  "Max index perp. to laser axis."),
    ("pstep", "pstep",  0.005, 0.001,0.05, 4, "a.u.", "Momentum grid spacing."),
]

SFA2_PARAMS = [
    ("SEC",   "Selected Trajectory", None, None, None, None, None, None),
    ("pz_sel","pz",    -0.76, -3.0,  3.0,  3, "a.u.", "Final momentum along laser polarization axis."),
    ("pr_sel","pr",     0.10, -2.0,  2.0,  3, "a.u.", "Final momentum perpendicular to laser axis."),
]

# Param name → which simulation it belongs to (used for stale-run highlighting)
_TDSE_KEYS = frozenset(d[0] for d in TDSE_PARAMS  if d[0] != "SEC")
_SFA1_KEYS = frozenset(d[0] for d in SFA_PARAMS   if d[0] != "SEC")
_SFA2_KEYS = frozenset(d[0] for d in SFA2_PARAMS  if d[0] != "SEC")

# Stylesheet applied to a Run button when its parameters have changed
_STALE_QSS = (
    "QPushButton#run_btn { background:#3a2400; border:2px solid #ff9900;"
    " color:#ffc844; font-weight:bold; }"
    "QPushButton#run_btn:hover { background:#4a3200; color:#fff; }"
)
# Original per-button stylesheets (restored after Run is pressed)
_ORIG_BTN_QSS = {
    'tdse': "",   # TDSE button relies on global QSS
    'sfa1': ("QPushButton#run_btn { background:#2a1a4a; border-color:#9060ff; color:#c8a0ff; }"
             "QPushButton#run_btn:hover { background:#3a2060; color:#fff; }"),
    'sfa2': ("QPushButton#run_btn { background:#0a3a4a; border-color:#00b8c8; color:#00e8f8; }"
             "QPushButton#run_btn:hover { background:#0a4a5a; color:#fff; }"),
}


# ══════════════════════════════════════════════════════════════
#  Atomic units helper
# ══════════════════════════════════════════════════════════════
def _au_info(omega, field, ip):
    """Return dict of derived quantities in SI and eV."""
    AU_E  = 5.142e9     # V/cm  (one a.u. of field)
    AU_I  = 3.51e16     # W/cm² (one a.u. of intensity)
    AU_t  = 24.19e-3    # fs
    Up_au = field**2 / (4.0 * omega**2)
    Up_eV = Up_au * 27.211
    Ip_eV = ip * 27.211
    lam_nm = (2 * math.pi / omega) * AU_t * 3e-5 * 1e7  # rough
    E0_SI  = field * AU_E
    I_au   = field**2 / (8 * math.pi / 137)   # rough
    I_SI   = field**2 * AU_I * 0.5
    gamma  = math.sqrt(ip / (2 * Up_au)) if Up_au > 0 else float('inf')
    cutoff_eV = Ip_eV + 3.17 * Up_eV
    return dict(Up_au=Up_au, Up_eV=Up_eV, Ip_eV=Ip_eV,
                gamma=gamma, cutoff_eV=cutoff_eV,
                lam_nm=lam_nm, E0_Vcm=E0_SI, I_Wcm2=I_SI)


# ══════════════════════════════════════════════════════════════
#  Worker threads
# ══════════════════════════════════════════════════════════════
class FortranWorker(QThread):
    """Compile (optional) + run a Fortran executable."""
    log_line = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, source_path, work_dir, exe_name='a.exe',
                 compile_only=False, just_run_exe=None):
        super().__init__()
        self.source_path  = source_path
        self.work_dir     = work_dir
        self.exe_name     = exe_name
        self.compile_only = compile_only
        self.just_run_exe = just_run_exe   # if set: skip compile, just run this exe

    def run(self):
        try:
            exe_path = os.path.join(self.work_dir, self.exe_name)

            if self.just_run_exe is None:
                # ── compile ──
                self.log_line.emit(
                    f"[g77] Compiling {os.path.basename(self.source_path)} ...")
                proc = subprocess.run(
                    [G77_PATH, self.source_path, '-o', exe_path],
                    capture_output=True, text=True, cwd=self.work_dir)
                if proc.stdout: self.log_line.emit(proc.stdout)
                if proc.stderr: self.log_line.emit("[stderr] " + proc.stderr)
                if proc.returncode != 0:
                    self.finished.emit(False, "Compilation failed."); return
                self.log_line.emit(f"[g77] OK — compiled to {self.exe_name}")
                if self.compile_only:
                    self.finished.emit(True, f"Compiled {self.exe_name}.")
                    return
            else:
                exe_path = self.just_run_exe

            # ── run ──
            self.log_line.emit(f"[run] Executing {os.path.basename(exe_path)} ...")
            proc2 = subprocess.run(
                [exe_path], capture_output=True, text=True,
                cwd=self.work_dir, timeout=600)
            if proc2.stdout: self.log_line.emit(proc2.stdout)
            if proc2.stderr: self.log_line.emit("[stderr] " + proc2.stderr)
            ok = proc2.returncode == 0
            self.finished.emit(
                ok, "Run complete." if ok
                else f"Exited with code {proc2.returncode}")
        except FileNotFoundError:
            self.finished.emit(
                False,
                f"g77 not found at:\n{G77_PATH}\nCheck G77_PATH in app/gui.py")
        except subprocess.TimeoutExpired:
            self.finished.emit(False, "Timed out after 600 s.")
        except Exception:
            self.finished.emit(False, traceback.format_exc())


# ══════════════════════════════════════════════════════════════
#  WaveformLoader  — loads wavefunction.dat in a background thread
#  so the GUI never freezes during the 5-30 s parse.
# ══════════════════════════════════════════════════════════════
class WaveformLoader(QThread):
    finished = pyqtSignal(object, str)   # (ndarray or None, message)

    def __init__(self, path, max_rows=None):
        super().__init__()
        self.path     = path
        self.max_rows = max_rows

    def run(self):
        try:
            import re as _re
            sz_mb = os.path.getsize(self.path) / 1e6
            limit = self.max_rows or (500 if sz_mb > 200 else None)
            with open(self.path, 'r') as f:
                first = f.readline()
                n_cols = len(first.split())
                rest   = f.read()
            txt = first + rest
            # Fortran g77 writes subnormal floats without 'E': e.g. '0.49407-323'
            # Fix by inserting the missing exponent marker.
            txt = _re.sub(r'(\.\d+)([+-]\d{2,3})(?=\s|\n|$)', r'\1E\2', txt)
            flat = np.fromstring(txt, sep=' ', dtype=np.float32)
            n_rows = len(flat) // n_cols
            if limit:
                n_rows = min(n_rows, limit)
            wf = flat[:n_rows * n_cols].reshape(n_rows, n_cols)
            self.finished.emit(wf, f"shape {wf.shape}  ({sz_mb:.1f} MB)")
        except Exception as exc:
            self.finished.emit(None, str(exc))


# ══════════════════════════════════════════════════════════════
#  ParamRow  — identical helper widget as in ultrafast_gui.py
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

        lbl = QLabel(label)
        lbl.setFixedWidth(72)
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
        self.spin.setFixedWidth(90)
        self.spin.setFixedHeight(28)
        self.spin.setStyleSheet("font-size:12px;")
        h.addWidget(self.spin)

        ul = QLabel(unit)
        ul.setFixedWidth(40)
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


# ══════════════════════════════════════════════════════════════
#  PlotCanvas  — same as in ultrafast_gui.py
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
#  Fortran 77 Syntax Highlighter
# ══════════════════════════════════════════════════════════════
class FortranHighlighter(QSyntaxHighlighter):
    """Syntax highlighter for Fortran 77 source code."""

    _KEYWORDS = (
        'program','end','implicit','real','complex','integer','character',
        'logical','double','precision','dimension','common','parameter',
        'data','equivalence','external','intrinsic','save','none',
        'if','then','else','elseif','endif','do','continue','enddo',
        'while','until','goto','return','stop','pause',
        'call','subroutine','function','entry','blockdata',
        'open','close','read','write','format','rewind','backspace',
        'inquire','print','include',
        'abs','sqrt','exp','log','sin','cos','tan','atan','atan2',
        'cmplx','aimag','conjg','dble','float','int','mod','nint',
        'max','min','sign','dim','dprod','len','index','ichar','char',
    )

    def __init__(self, document):
        super().__init__(document)

        def _fmt(hex_color, bold=False, italic=False):
            f = QTextCharFormat()
            f.setForeground(QColor(hex_color))
            if bold:   f.setFontWeight(QFont.Weight.Bold)
            if italic: f.setFontItalic(True)
            return f

        self._rules = []

        # Keywords — cyan/blue bold
        kw_pat = r'(?<!\w)(' + '|'.join(self._KEYWORDS) + r')(?!\w)'
        self._rules.append((re.compile(kw_pat, re.IGNORECASE), _fmt('#64c8ff', bold=True)))

        # Logical operators  .AND.  .OR.  .NOT.  etc. — pink
        self._rules.append((re.compile(
            r'\.(and|or|not|eq|ne|lt|le|gt|ge|true|false)\.',
            re.IGNORECASE), _fmt('#ff79c6', bold=True)))

        # Strings  'text'  "text" — orange
        self._rules.append((re.compile(r"'[^'\n]*'"), _fmt('#ffb86c')))
        self._rules.append((re.compile(r'"[^"\n]*"'), _fmt('#ffb86c')))

        # Numbers (int, float, exponent notation)  — green
        self._rules.append((re.compile(
            r'\b\d+(\.\d*)?([eEdD][+-]?\d+)?\b'), _fmt('#50fa7b')))

        # Continuation character * in column 5 / & — dim yellow
        self._rules.append((re.compile(r'^\s{4,5}\*'), _fmt('#f0d060')))

        # Comment format (applied in highlightBlock for col-1 c/*)
        self._comment_fmt = _fmt('#6a9955', italic=True)

    def highlightBlock(self, text):
        # Full-line comment: c/C/* in column 1
        if text and text[0].lower() in ('c', '*'):
            self.setFormat(0, len(text), self._comment_fmt)
            return

        # Find inline ! comment position
        bang = text.find('!')

        for pattern, fmt in self._rules:
            for m in pattern.finditer(text):
                s, e = m.start(), m.end()
                if bang >= 0 and s >= bang:
                    break
                self.setFormat(s, e - s, fmt)

        # Inline comment after !
        if bang >= 0:
            self.setFormat(bang, len(text) - bang, self._comment_fmt)


# ══════════════════════════════════════════════════════════════
#  Fortran Editor panel + dialog  (same pattern as ultrafast_gui.py)
# ══════════════════════════════════════════════════════════════
class FortranEditorPanel(QWidget):
    compile_requested = pyqtSignal(str)   # emits chosen .for filename

    _sources = {
        "tdse1d.for  (TDSE)"    : "fortran/tdse1d.for",
        "sfa1.for  (SFA map)"   : "fortran/sfa1.for",
        "sfa2.for  (trajectory)": "fortran/sfa2.for",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_path = os.path.join(_ROOT_DIR, "tdse1d.for")

        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        # toolbar
        tb = QHBoxLayout()
        tb.setSpacing(6)

        load_btn = QPushButton("Load")
        load_btn.clicked.connect(self._load)
        tb.addWidget(load_btn)

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self._save)
        tb.addWidget(save_btn)

        tb.addSpacing(8)

        tb.addWidget(QLabel("Source:"))
        self.src_combo = QComboBox()
        self.src_combo.setFixedWidth(180)
        for name in self._sources:
            self.src_combo.addItem(name)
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
        for name in EDITOR_THEMES:
            self.theme_combo.addItem(name)
        self.theme_combo.currentTextChanged.connect(self._apply_theme)
        tb.addWidget(self.theme_combo)

        tb.addWidget(QLabel("Font:"))
        self.font_spin = QSpinBox()
        self.font_spin.setRange(7, 28)
        self.font_spin.setValue(11)
        self.font_spin.setFixedWidth(58)
        self.font_spin.setFixedHeight(28)
        self.font_spin.valueChanged.connect(self._apply_theme)
        tb.addWidget(self.font_spin)

        v.addLayout(tb)

        self.path_lbl = QLabel("")
        self.path_lbl.setStyleSheet("color:#5080a0; font-size:9px; padding:0 2px;")
        v.addWidget(self.path_lbl)

        self.editor = QTextEdit()
        self.editor.setAcceptRichText(False)
        self._highlighter = FortranHighlighter(self.editor.document())
        v.addWidget(self.editor, stretch=1)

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
        self._switch_source(self.src_combo.currentText())

    def _apply_theme(self, _=None):
        name = self.theme_combo.currentText()
        if name not in EDITOR_THEMES: return
        qss, font_family, _ = EDITOR_THEMES[name]
        size = self.font_spin.value()
        chosen = font_family.split(',')[0].strip()
        # Include font in QSS so it actually overrides Qt's global stylesheet
        self.editor.setStyleSheet(
            f"QTextEdit {{ {qss} border:1px solid #2e4a6a; border-radius:4px;"
            f" font-family:'{chosen}'; font-size:{size}pt; }}")
        # Also set document default font so new text + highlighter use it
        font = QFont(chosen, size)
        self.editor.document().setDefaultFont(font)
        if hasattr(self, '_highlighter'):
            self._highlighter.rehighlight()

    def _switch_source(self, label):
        fname = self._sources.get(label, "tdse1d.for")
        path  = os.path.join(_ROOT_DIR, fname)
        self._current_path = path
        self.path_lbl.setText(path)
        try:
            with open(path, 'r') as f:
                self.editor.setPlainText(f.read())
        except Exception:
            self.editor.setPlainText(f"(could not read {path})")
        if hasattr(self, '_highlighter'):
            self._highlighter.rehighlight()

    def _load(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Fortran source", _ROOT_DIR,
            "Fortran files (*.for *.f *.f77 *.txt);;All files (*)")
        if path:
            try:
                with open(path, 'r') as f:
                    self.editor.setPlainText(f.read())
                self._current_path = path
                self.path_lbl.setText(path)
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
                self.path_lbl.setText(path)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def _emit_compile(self):
        self.compile_requested.emit(self._current_path)

    def get_text(self):        return self.editor.toPlainText()
    def get_current_path(self): return self._current_path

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
            "Compiling..." if busy else "Compile & Run (g77)")


class FortranDialog(QDialog):
    compile_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Fortran Editor  —  Working Group 3")
        self.resize(920, 740)
        self.setStyleSheet(OCEAN_QSS)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        self.panel = FortranEditorPanel(self)
        self.panel.compile_requested.connect(self.compile_requested)
        v.addWidget(self.panel)

    def append_log(self, l):   self.panel.append_log(l)
    def set_status(self, m, ok=None): self.panel.set_status(m, ok)
    def set_compiling(self, b): self.panel.set_compiling(b)

    @property
    def log_box(self): return self.panel.log_box


# ══════════════════════════════════════════════════════════════
#  Main Window
# ══════════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Working Group 3  —  Strong-Field Ionization")
        self.resize(1500, 940)
        self._tdse_params = {}
        self._sfa_params  = {}
        self._sfa2_params = {}
        self._fort_worker = None
        self._param_rows  = {}   # key -> ParamRow
        self._last_loaded = {}   # what .dat files are currently displayed
        self._overlay_runs = []  # list of {label, tdse_p, tdse_s, sfa_p, sfa_s} dicts
        self._build_ui()
        self._reset_params()
        self._cleanup_root_dat()

    def _cleanup_root_dat(self):
        """Remove stray .dat files from root that already exist in output/."""
        for fname in ("energy.dat", "wavefunction.dat", "laser.dat",
                      "pic.dat", "central.dat",
                      "trajectory1.dat", "trajectory2.dat"):
            root_p = os.path.join(_ROOT_DIR, fname)
            out_p  = os.path.join(_OUT_DIR, fname)
            if os.path.exists(root_p) and os.path.exists(out_p):
                try: os.remove(root_p)
                except OSError: pass

    # ──────────────────────────────────────────────────────────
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
        splitter.setSizes([460, 1020])

        self._build_tab_laser()
        self._build_tab_tdse()
        self._build_tab_sfa_map()
        self._build_tab_trajectories()
        self._build_tab_comparison()
        self._build_tab_info()
        self._build_tab_log()
        self._color_plot_tabs()

        root.addWidget(self._make_status_bar())

    # ── Header ────────────────────────────────────────────────
    def _make_header(self):
        w = QWidget()
        w.setFixedHeight(50)
        w.setStyleSheet("background:#111c28; border-radius:6px;")
        h = QHBoxLayout(w)
        h.setContentsMargins(16, 4, 16, 4)
        t = QLabel("Working Group 3  —  Strong-Field Ionization Simulator")
        t.setStyleSheet("color:#64c8ff; font-size:15px; font-weight:bold;")
        h.addWidget(t)
        h.addStretch()
        s = QLabel("TDSE + SFA  |  PyQt6 + Fortran (g77)  |  Ultrafast Laser Science")
        s.setStyleSheet("color:#7090b0; font-size:10px;")
        h.addWidget(s)
        return w

    # ── Left panel ────────────────────────────────────────────
    def _make_left_panel(self):
        outer = QWidget()
        outer.setMinimumWidth(420)
        outer.setMaximumWidth(520)
        v = QVBoxLayout(outer)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        # ── Run buttons ───────────────────────────────────────
        run_grp = QGroupBox("Run Simulations")
        rg = QVBoxLayout(run_grp)
        rg.setSpacing(4)

        # TDSE row
        tdse_row = QHBoxLayout()
        self.run_tdse_btn = QPushButton("Run TDSE")
        self.run_tdse_btn.setObjectName("run_btn")
        self.run_tdse_btn.setToolTip("Compile tdse1d.for and run (writes energy.dat, wavefunction.dat, laser.dat)")
        self.run_tdse_btn.clicked.connect(lambda: self._run_fortran("tdse"))
        tdse_row.addWidget(self.run_tdse_btn)
        self.load_tdse_btn = QPushButton("Load Output")
        self.load_tdse_btn.setToolTip("Load TDSE output files from output/")
        self.load_tdse_btn.clicked.connect(self._load_tdse_output)
        tdse_row.addWidget(self.load_tdse_btn)
        rg.addLayout(tdse_row)

        # SFA1 row
        sfa1_row = QHBoxLayout()
        self.run_sfa1_btn = QPushButton("Run SFA1 (map)")
        self.run_sfa1_btn.setObjectName("run_btn")
        self.run_sfa1_btn.setStyleSheet(
            "QPushButton#run_btn { background:#2a1a4a; border-color:#9060ff; color:#c8a0ff; }"
            "QPushButton#run_btn:hover { background:#3a2060; color:#fff; }")
        self.run_sfa1_btn.setToolTip("Compile sfa1.for and run (writes pic.dat, central.dat)")
        self.run_sfa1_btn.clicked.connect(lambda: self._run_fortran("sfa1"))
        sfa1_row.addWidget(self.run_sfa1_btn)
        self.load_sfa1_btn = QPushButton("Load Output")
        self.load_sfa1_btn.setToolTip("Load SFA1 output from output/")
        self.load_sfa1_btn.clicked.connect(self._load_sfa1_output)
        sfa1_row.addWidget(self.load_sfa1_btn)
        rg.addLayout(sfa1_row)

        # SFA2 row
        sfa2_row = QHBoxLayout()
        self.run_sfa2_btn = QPushButton("Run SFA2 (traj.)")
        self.run_sfa2_btn.setObjectName("run_btn")
        self.run_sfa2_btn.setStyleSheet(
            "QPushButton#run_btn { background:#0a3a4a; border-color:#00b8c8; color:#00e8f8; }"
            "QPushButton#run_btn:hover { background:#0a4a5a; color:#fff; }")
        self.run_sfa2_btn.setToolTip("Compile sfa2.for and run (writes trajectory1.dat, trajectory2.dat)")
        self.run_sfa2_btn.clicked.connect(lambda: self._run_fortran("sfa2"))
        sfa2_row.addWidget(self.run_sfa2_btn)
        self.load_sfa2_btn = QPushButton("Load Output")
        self.load_sfa2_btn.setToolTip("Load SFA2 trajectory output from output/")
        self.load_sfa2_btn.clicked.connect(self._load_sfa2_output)
        sfa2_row.addWidget(self.load_sfa2_btn)
        rg.addLayout(sfa2_row)

        rst = QPushButton("Reset Parameters")
        rst.setObjectName("reset_btn")
        rst.clicked.connect(self._reset_params)
        rg.addWidget(rst)

        load_run_btn = QPushButton("Load Run...")
        load_run_btn.setToolTip("Browse for a saved run folder and load its results")
        load_run_btn.setStyleSheet(
            "QPushButton { background:#1a2a3a; border:1px solid #4a6a8a;"
            " color:#a8c8ff; font-size:12px; font-weight:bold;"
            " border-radius:5px; padding:7px 14px; }"
            "QPushButton:hover { background:#2a3a50; color:#fff;"
            " border-color:#64c8ff; }")
        load_run_btn.clicked.connect(self._browse_and_load_run)
        rg.addWidget(load_run_btn)

        v.addWidget(run_grp)

        # ── Parameter tabs — 3 consolidated tabs (TDSE / SFA1 / SFA2) ──
        self.param_tabs = QTabWidget()
        self.param_tabs.setTabPosition(QTabWidget.TabPosition.North)

        def _build_consolidated_tab(title, defs, accent):
            """All param sections for one simulation in one scrollable tab."""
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
                key = d[0]
                if key == "SEC":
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
                row = ParamRow(key, label, default, lo, hi, dec, unit, tip, is_int)
                row.value_changed.connect(self._param_changed)
                self._param_rows[key] = row
                vl.addWidget(row)
            vl.addStretch()
            self.param_tabs.addTab(scroll, title)

        _build_consolidated_tab("TDSE",  TDSE_PARAMS,  '#3aaa6a')
        _build_consolidated_tab("SFA1",  SFA_PARAMS,   '#9060cc')
        _build_consolidated_tab("SFA2",  SFA2_PARAMS,  '#00a0b0')

        # Dot icons on each tab
        for _i, _hex in enumerate(['#3aaa6a', '#9060cc', '#00a0b0']):
            self.param_tabs.setTabIcon(_i, _make_dot_icon(_hex, size=10))

        # Per-tab text + top-border color using :first / :middle / :last
        # This overrides the global QSS because it is set on the specific widget
        self.param_tabs.tabBar().setObjectName("ptb")
        self.param_tabs.tabBar().setStyleSheet("""
            QTabBar#ptb::tab {
                background: #162030; padding: 8px 14px;
                border: 1px solid #2e4a6a; border-bottom: none;
                border-radius: 4px 4px 0 0; margin-right: 2px;
                font-weight: bold; font-size: 12px;
            }
            QTabBar#ptb::tab:hover:!selected { background: #1e3050; }
            QTabBar#ptb::tab:first
                { color: #3aaa6a; border-top: 3px solid #3aaa6a; }
            QTabBar#ptb::tab:first:selected
                { color: #5acc8a; background: #1e2d40; border-top: 3px solid #5acc8a; }
            QTabBar#ptb::tab:middle
                { color: #9060cc; border-top: 3px solid #9060cc; }
            QTabBar#ptb::tab:middle:selected
                { color: #b080e8; background: #1e2d40; border-top: 3px solid #b080e8; }
            QTabBar#ptb::tab:last
                { color: #00a0b0; border-top: 3px solid #00a0b0; }
            QTabBar#ptb::tab:last:selected
                { color: #20c8d8; background: #1e2d40; border-top: 3px solid #20c8d8; }
        """)

        v.addWidget(self.param_tabs, stretch=3)

        # ── Physics info box ──────────────────────────────────
        self.phys_info = QLabel("—")
        self.phys_info.setStyleSheet(
            "background:#0a2030; border:1px solid #2e4a6a; border-radius:4px;"
            "padding:10px 12px; color:#a8e8ff; font-family:Consolas; font-size:12px;")
        self.phys_info.setWordWrap(True)
        self.phys_info.setMinimumHeight(72)
        v.addWidget(self.phys_info)

        # ── Fortran editor button ─────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color:#2e4a6a;")
        v.addWidget(sep)

        self._fort_dialog = FortranDialog(self)
        self._fort_dialog.compile_requested.connect(self._compile_and_run_path)

        fort_open_btn = QPushButton("Open Fortran Editor")
        fort_open_btn.setObjectName("compile_btn")
        fort_open_btn.setFixedHeight(36)
        fort_open_btn.setStyleSheet(
            "QPushButton { background:#1e2a4a; border:1px solid #4a6aaa; "
            "color:#a8c8ff; font-size:12px; font-weight:bold; border-radius:5px; }"
            "QPushButton:hover { background:#2a3a60; color:#ffffff; border-color:#64c8ff; }")
        fort_open_btn.clicked.connect(self._open_fort_dialog)
        v.addWidget(fort_open_btn)

        return outer

    def _open_fort_dialog(self):
        self._fort_dialog.show()
        self._fort_dialog.raise_()
        self._fort_dialog.activateWindow()

    # ── Write input files before run ──────────────────────────
    def _write_tdse_input(self):
        p = self._collect_tdse_params()
        path = os.path.join(WORK_DIR, 'input.dat')
        lines = [
            f"{p['dx']}\t\t% dx (a.u.)",
            f"{p['dt']}\t\t% dt (a.u.)",
            f"{p['xcap']}\t\t% starting point of absorbing boundary",
            f"{p['etacap']:.1e}\t\t% etacap",
            f"{p['asoft']}\t\t% softcore Coulomb parameter",
            f"{int(p['irelax'])}\t\t% number of steps in relaxation",
            f"{int(p['iloopmax'])}\t\t% number of steps in propagation",
            f"{int(p['ncycles'])}\t\t% number of cycles in laser pulse",
            f"{p['omega']}\t\t% central frequency of laser pulse (a.u.)",
            f"{p['peakfield']}\t\t% peak electric field strength (a.u.)",
            f"{p['delay']}\t\t% delay of the laser pulse",
        ]
        with open(path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        self._log(f"Wrote input.dat to {path}")

    def _write_sfa_input(self):
        p  = self._collect_sfa_params()
        p2 = self._collect_sfa2_params()
        path = os.path.join(WORK_DIR, 'input_sfa.dat')
        lines = [
            f"{p['omega']}\t\t% laser frequency",
            f"{p['field']}\t\t% peak laser electric field strength",
            f"{p['ip']}\t\t% ionization potential",
            f"{int(p['ii1'])}\t\t% minimum pz grid index",
            f"{int(p['ii2'])}\t\t% maximum pz grid index",
            f"{int(p['jj1'])}\t\t% minimum pr grid index",
            f"{int(p['jj2'])}\t\t% maximum pr grid index",
            f"{p['pstep']:.5f}\t\t% spacing of momentum grid",
            f"{p2['pz_sel']}\t\t% pz for selected trajectory (sfa2.for)",
            f"{p2['pr_sel']}\t\t% pr for selected trajectory (sfa2.for)",
        ]
        with open(path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        self._log(f"Wrote input_sfa.dat to {path}")

    # ── Plot tabs ─────────────────────────────────────────────
    def _build_tab_laser(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        self.plot_laser = PlotCanvas(n_rows=2, n_cols=1)
        v.addWidget(self.plot_laser)
        info = QLabel("After running TDSE, laser.dat is plotted here (top: field, bottom: envelope).")
        info.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        v.addWidget(info)
        self.tabs.addTab(w, "Laser Field")

    def _build_tab_tdse(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(4, 4, 4, 4)
        v.setSpacing(4)

        # ── Control bar ────────────────────────────────────────
        ctrl = QWidget()
        ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl)
        ch.setContentsMargins(10, 5, 10, 5)
        ch.setSpacing(6)

        lbl = QLabel("Step:")
        lbl.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:12px;")
        ch.addWidget(lbl)

        self.tdse_step_spin = QSpinBox()
        self.tdse_step_spin.setRange(0, 0)
        self.tdse_step_spin.setFixedWidth(72)
        self.tdse_step_spin.setFixedHeight(28)
        self.tdse_step_spin.setKeyboardTracking(False)
        self.tdse_step_spin.setStyleSheet("font-size:12px;")
        ch.addWidget(self.tdse_step_spin)

        self.tdse_step_slider = QSlider(Qt.Orientation.Horizontal)
        self.tdse_step_slider.setRange(0, 0)
        self.tdse_step_slider.setFixedHeight(22)
        ch.addWidget(self.tdse_step_slider, stretch=1)

        ch.addSpacing(6)
        self.tdse_log_cb = QCheckBox("Log scale")
        self.tdse_log_cb.setChecked(False)
        ch.addWidget(self.tdse_log_cb)

        cmap_lbl = QLabel("Colormap:")
        cmap_lbl.setStyleSheet("color:#a0c8e8; font-size:11px;")
        ch.addWidget(cmap_lbl)
        self.tdse_cmap = QComboBox()
        for cm in ["viridis", "plasma", "inferno", "hot", "Blues_r", "magma"]:
            self.tdse_cmap.addItem(cm)
        self.tdse_cmap.setFixedWidth(88)
        ch.addWidget(self.tdse_cmap)

        self.tdse_step_info = QLabel("  —")
        self.tdse_step_info.setStyleSheet("color:#406880; font-size:10px; font-family:Consolas;")
        ch.addWidget(self.tdse_step_info)

        v.addWidget(ctrl)

        # ── TDSE sub-tabs ──────────────────────────────────────
        self.tdse_sub = QTabWidget()
        self.tdse_sub.tabBar().setObjectName("tdseSubBar")
        self.tdse_sub.tabBar().setStyleSheet("""
            QTabBar#tdseSubBar::tab {
                background:#162030; color:#4a7090; padding:5px 13px;
                border:1px solid #2e4a6a; border-bottom:none;
                border-radius:3px 3px 0 0; margin-right:2px; font-size:11px;
            }
            QTabBar#tdseSubBar::tab:selected {
                background:#1e2d40; color:#3aaa6a; border-top:2px solid #3aaa6a;
            }
            QTabBar#tdseSubBar::tab:hover:!selected { background:#1e3050; color:#6090a8; }
        """)
        v.addWidget(self.tdse_sub, stretch=1)

        # Sub-tab 0: Wavefunction heatmap + snapshot
        wf_w = QWidget()
        wf_v = QVBoxLayout(wf_w)
        wf_v.setContentsMargins(0, 0, 0, 0)
        self.plot_tdse_wf = PlotCanvas(n_rows=2, n_cols=1)
        wf_v.addWidget(self.plot_tdse_wf)
        self.tdse_sub.addTab(wf_w, "Wavefunction")

        # Sub-tab 1: Energy convergence + norm / ionization
        en_w = QWidget()
        en_v = QVBoxLayout(en_w)
        en_v.setContentsMargins(0, 0, 0, 0)
        self.plot_tdse_en = PlotCanvas(n_rows=2, n_cols=1)
        en_v.addWidget(self.plot_tdse_en)
        self.tdse_sub.addTab(en_w, "Energy & Norm")

        # Sub-tab 2: Momentum spectrum (FFT)
        sp_w = QWidget()
        sp_v = QVBoxLayout(sp_w)
        sp_v.setContentsMargins(0, 0, 0, 0)
        self.plot_tdse_spec = PlotCanvas(n_rows=1, n_cols=1)
        sp_v.addWidget(self.plot_tdse_spec)
        sp_hint = QLabel(
            "FFT of |psi(x)| at selected step → momentum-space spectrum |psi(p)|^2.  "
            "Dashed lines: sqrt(2*2Up) and sqrt(2*10Up) ATI cutoffs.")
        sp_hint.setStyleSheet("color:#406880; font-size:9px; padding:2px 4px;")
        sp_v.addWidget(sp_hint)
        self.tdse_sub.addTab(sp_w, "Spectrum")

        # Sub-tab 3: Advanced diagnostics
        adv_w = QWidget()
        adv_v = QVBoxLayout(adv_w)
        adv_v.setContentsMargins(0, 0, 0, 0)
        self.plot_tdse_adv = PlotCanvas(n_rows=2, n_cols=2)
        adv_v.addWidget(self.plot_tdse_adv)
        adv_hint = QLabel(
            "TL: <x>(t) dipole expectation  TR: V(x) softcore potential  "
            "BL: norm(t) + ionization rate  BR: wavepacket width Δx(t)")
        adv_hint.setStyleSheet("color:#406880; font-size:9px; padding:2px 4px;")
        adv_v.addWidget(adv_hint)
        self.tdse_sub.addTab(adv_w, "Advanced")

        # ── Connections ────────────────────────────────────────
        self.tdse_step_spin.valueChanged.connect(self._tdse_step_changed)
        self.tdse_step_slider.valueChanged.connect(self._tdse_slider_changed)
        self.tdse_log_cb.stateChanged.connect(self._replot_tdse_wf)
        self.tdse_cmap.currentTextChanged.connect(self._replot_tdse_wf)
        self.tdse_sub.currentChanged.connect(self._replot_tdse_wf)

        # Backward-compat alias used elsewhere
        self.plot_tdse = self.plot_tdse_wf

        self.tabs.addTab(w, "TDSE")

    def _build_tab_sfa_map(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        ctrl = QWidget()
        ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl)
        ch.setContentsMargins(12, 6, 12, 6)
        ch.setSpacing(10)

        lbl = QLabel("Colormap:")
        lbl.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl)

        self.sfa_cmap = QComboBox()
        for cm in ["hot", "inferno", "viridis", "plasma", "Blues_r"]:
            self.sfa_cmap.addItem(cm)
        self.sfa_cmap.setFixedWidth(100)
        self.sfa_cmap.currentTextChanged.connect(self._replot_sfa_map)
        ch.addWidget(self.sfa_cmap)

        self.sfa_log_cb = QCheckBox("Log scale")
        self.sfa_log_cb.setChecked(True)
        self.sfa_log_cb.stateChanged.connect(self._replot_sfa_map)
        ch.addWidget(self.sfa_log_cb)

        fit_btn = QPushButton("Fit View")
        fit_btn.setFixedWidth(70)
        fit_btn.setToolTip("Reset axes to data extent")
        fit_btn.setStyleSheet(
            "QPushButton { background:#1a2a3a; border:1px solid #2e6a8a;"
            " color:#80c0e0; border-radius:4px; padding:2px 6px; }"
            "QPushButton:hover { background:#1e3a4a; color:#fff; }")
        fit_btn.clicked.connect(self._replot_sfa_map)
        ch.addWidget(fit_btn)

        ch.addStretch()
        hint = QLabel("pic.dat  |  2D photoelectron momentum distribution  (pz horizontal, pr vertical)")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ch.addWidget(hint)

        v.addWidget(ctrl)

        self.plot_sfa = PlotCanvas(n_rows=1, n_cols=2)
        v.addWidget(self.plot_sfa, stretch=1)

        info_lbl = QLabel(
            "Left: 2D momentum map — axes locked to grid extent  |  "
            "Right: central.dat (on-axis spectrum, pr = 0)  |  "
            "Rings: 2Up = direct ATI cutoff,  10Up = rescattering plateau")
        info_lbl.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        info_lbl.setWordWrap(True)
        v.addWidget(info_lbl)

        self.tabs.addTab(w, "SFA Map")

    def _build_tab_trajectories(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        # ── Shared control bar ──
        ctrl = QWidget()
        ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl)
        ch.setContentsMargins(12, 6, 12, 6)
        ch.setSpacing(10)

        lbl = QLabel("Show trajectories:")
        lbl.setStyleSheet("color:#a0c8e8; font-weight:bold; font-size:13px;")
        ch.addWidget(lbl)

        self.traj_cb1 = QCheckBox("Traj 1 (short)")
        self.traj_cb1.setChecked(True)
        self.traj_cb1.stateChanged.connect(self._replot_trajectories)
        ch.addWidget(self.traj_cb1)

        self.traj_cb2 = QCheckBox("Traj 2 (long)")
        self.traj_cb2.setChecked(True)
        self.traj_cb2.stateChanged.connect(self._replot_trajectories)
        ch.addWidget(self.traj_cb2)

        ch.addStretch()
        hint = QLabel("trajectory1.dat / trajectory2.dat  |  columns: t, z, x, pz, px")
        hint.setStyleSheet("color:#506880; font-size:10px;")
        ch.addWidget(hint)

        v.addWidget(ctrl)

        # ── Sub-tabs ──
        self.traj_sub = QTabWidget()
        self.traj_sub.setTabPosition(QTabWidget.TabPosition.South)

        # Sub-tab 0: Basic — z, x, pz, px vs t (existing)
        self.plot_traj = PlotCanvas(n_rows=2, n_cols=2)
        self.traj_sub.addTab(self.plot_traj, "Position & Momentum")

        # Sub-tab 1: Phase Space — z vs pz, x vs px
        self.plot_traj_phase = PlotCanvas(n_rows=1, n_cols=2)
        self.traj_sub.addTab(self.plot_traj_phase, "Phase Space")

        # Sub-tab 2: 3D Trajectory
        w_3d = QWidget()
        v_3d = QVBoxLayout(w_3d)
        v_3d.setContentsMargins(0, 0, 0, 0)
        self.traj_3d_fig = Figure(tight_layout=True)
        self.traj_3d_fig.patch.set_facecolor('#1e2d40')
        self.traj_3d_canvas = FigureCanvas(self.traj_3d_fig)
        self.traj_3d_canvas.setSizePolicy(QSizePolicy.Policy.Expanding,
                                           QSizePolicy.Policy.Expanding)
        self.traj_3d_toolbar = NavToolbar(self.traj_3d_canvas, w_3d)
        self.traj_3d_toolbar.setStyleSheet("background:#1a2332; color:#c8d8e8;")
        v_3d.addWidget(self.traj_3d_toolbar)
        v_3d.addWidget(self.traj_3d_canvas)
        self.traj_sub.addTab(w_3d, "3D Trajectory")

        # Sub-tab 3: Energy & Diagnostics
        self.plot_traj_energy = PlotCanvas(n_rows=2, n_cols=2)
        self.traj_sub.addTab(self.plot_traj_energy, "Energy & Diagnostics")

        self.traj_sub.currentChanged.connect(self._replot_trajectories)
        v.addWidget(self.traj_sub, stretch=1)

        self.tabs.addTab(w, "Trajectories")

    def _build_tab_comparison(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)

        ctrl = QWidget()
        ctrl.setStyleSheet("background:#111c28; border-radius:6px;")
        ch = QHBoxLayout(ctrl)
        ch.setContentsMargins(12, 6, 12, 6)
        ch.setSpacing(10)

        hdr = QLabel("TDSE vs SFA — Momentum Spectrum")
        hdr.setStyleSheet("color:#64c8ff; font-size:13px; font-weight:bold;")
        ch.addWidget(hdr)

        ch.addStretch()

        self.cmp_log_cb = QCheckBox("Log scale")
        self.cmp_log_cb.setChecked(True)
        self.cmp_log_cb.stateChanged.connect(self._replot_comparison)
        ch.addWidget(self.cmp_log_cb)

        pin_btn = QPushButton("Pin Current")
        pin_btn.setToolTip(
            "Save current TDSE/SFA spectra as an overlay layer.\n"
            "Pinned traces stay visible when you load new data.")
        pin_btn.setStyleSheet(
            "QPushButton { background:#1a2a3a; border:1px solid #4a8a6a;"
            " color:#80e0b0; border-radius:4px; padding:3px 10px; font-size:11px; }"
            "QPushButton:hover { background:#1e3a2a; color:#fff; }")
        pin_btn.clicked.connect(self._pin_current_overlay)
        ch.addWidget(pin_btn)

        clear_btn = QPushButton("Clear Overlays")
        clear_btn.setToolTip("Remove all pinned overlay traces")
        clear_btn.setStyleSheet(
            "QPushButton { background:#2a1a1a; border:1px solid #6a3030;"
            " color:#c86060; border-radius:4px; padding:3px 10px; font-size:11px; }"
            "QPushButton:hover { background:#3a2020; color:#ff8080; }")
        clear_btn.clicked.connect(self._clear_overlays)
        ch.addWidget(clear_btn)

        self.cmp_overlay_lbl = QLabel("")
        self.cmp_overlay_lbl.setStyleSheet("color:#506880; font-size:9px;")
        ch.addWidget(self.cmp_overlay_lbl)

        v.addWidget(ctrl)

        self.plot_cmp = PlotCanvas(n_rows=1, n_cols=2)
        v.addWidget(self.plot_cmp, stretch=1)

        info_lbl = QLabel(
            "Left: TDSE spectrum (FFT) and SFA on-axis spectrum overlaid, "
            "normalized to peak = 1.  Use 'Pin Current' to freeze a trace, "
            "then load a different run to compare.  "
            "Right: TDSE energy during propagation.")
        info_lbl.setStyleSheet("color:#506880; font-size:9px; padding:2px 4px;")
        info_lbl.setWordWrap(True)
        v.addWidget(info_lbl)

        self.tabs.addTab(w, "Comparison")

    def _build_tab_info(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(8, 8, 8, 8)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setFont(QFont("Segoe UI", 10))
        txt.setHtml(self._info_html())
        v.addWidget(txt)
        self.tabs.addTab(w, "Info")

    def _build_tab_log(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 6, 6, 6)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 9))
        v.addWidget(self.log_text)
        self.tabs.addTab(w, "Log")

    # ── Tab colors ────────────────────────────────────────────
    def _color_plot_tabs(self):
        """Add colored dot icons to simulation-specific plot tabs."""
        # Tab order: 0=Laser Field, 1=TDSE, 2=SFA Map, 3=Trajectories,
        #            4=Comparison, 5=Info, 6=Log
        for idx, hex_c in [(1, '#3aaa6a'), (2, '#9060cc'), (3, '#00a0b0')]:
            self.tabs.setTabIcon(idx, _make_dot_icon(hex_c, size=10))

    # ── Status bar ────────────────────────────────────────────
    def _make_status_bar(self):
        bar = QWidget()
        bar.setFixedHeight(32)
        bar.setStyleSheet("background:#111c28; border-radius:4px;")
        h = QHBoxLayout(bar)
        h.setContentsMargins(10, 2, 10, 2)
        self.status_lbl = QLabel("Ready. Configure parameters and click Run.")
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
    def _collect_tdse_params(self):
        p = {}
        for d in TDSE_PARAMS:
            if d[0] == "SEC": continue
            k = d[0]
            p[k] = self._param_rows[k].get_value() if k in self._param_rows else d[2]
        return p

    def _collect_sfa_params(self):
        p = {}
        for d in SFA_PARAMS:
            if d[0] == "SEC": continue
            k = d[0]
            p[k] = self._param_rows[k].get_value() if k in self._param_rows else d[2]
        return p

    def _collect_sfa2_params(self):
        p = {}
        for d in SFA2_PARAMS:
            if d[0] == "SEC": continue
            k = d[0]
            p[k] = self._param_rows[k].get_value() if k in self._param_rows else d[2]
        return p

    def _reset_params(self):
        for defs in (TDSE_PARAMS, SFA_PARAMS, SFA2_PARAMS):
            for d in defs:
                if d[0] == "SEC": continue
                k, default = d[0], d[2]
                if k in self._param_rows:
                    self._param_rows[k].set_value(default)
        self._update_phys_info()

    def _btn_for(self, which):
        return {'tdse': self.run_tdse_btn,
                'sfa1': self.run_sfa1_btn,
                'sfa2': self.run_sfa2_btn}.get(which)

    def _mark_stale(self, which):
        """Highlight Run button orange to signal parameters changed since last run."""
        btn = self._btn_for(which)
        if btn and not getattr(btn, '_stale', False):
            btn.setStyleSheet(_STALE_QSS)
            btn._stale = True

    def _clear_stale(self, which):
        """Restore Run button to its normal colour after run starts."""
        btn = self._btn_for(which)
        if btn:
            btn.setStyleSheet(_ORIG_BTN_QSS.get(which, ""))
            btn._stale = False

    def _param_changed(self, name, value):
        # Update physics info panel
        if name in ('omega', 'field', 'ip', 'peakfield'):
            self._update_phys_info()
        # Highlight whichever Run button(s) own this parameter
        if name in _TDSE_KEYS:
            self._mark_stale('tdse')
        if name in _SFA1_KEYS:
            self._mark_stale('sfa1')
        if name in _SFA2_KEYS:
            self._mark_stale('sfa2')

    def _update_phys_info(self):
        try:
            omega = self._param_rows['omega'].get_value() if 'omega' in self._param_rows else 0.057
            field = self._param_rows['field'].get_value() if 'field' in self._param_rows else 0.057
            ip    = self._param_rows['ip'].get_value()    if 'ip'    in self._param_rows else 0.5
            a = _au_info(omega, field, ip)
            gam_str = f"{a['gamma']:.2f}"
            regime  = "tunnelling" if a['gamma'] < 1 else ("multiphoton" if a['gamma'] > 2 else "intermediate")
            self.phys_info.setText(
                f"<b>Up</b> = {a['Up_au']:.4f} a.u. = {a['Up_eV']:.2f} eV  |  "
                f"<b>Ip</b> = {a['Ip_eV']:.2f} eV<br>"
                f"<b>Keldysh gamma</b> = {gam_str}  ({regime})<br>"
                f"<b>Cutoff</b> Ip + 3.17·Up = {a['cutoff_eV']:.2f} eV  |  "
                f"<b>2Up</b> = {2*a['Up_eV']:.2f} eV  |  "
                f"<b>10Up</b> = {10*a['Up_eV']:.2f} eV<br>"
                f"<b>I</b> ~ {a['I_Wcm2']:.2e} W/cm2  |  lambda ~ {a['lam_nm']:.0f} nm"
            )
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════
    #  Fortran run logic
    # ══════════════════════════════════════════════════════════
    def _run_fortran(self, which):
        if self._fort_worker and self._fort_worker.isRunning():
            QMessageBox.information(self, "Busy", "A Fortran job is already running.")
            return
        self._clear_stale(which)

        os.makedirs(WORK_DIR, exist_ok=True)
        os.makedirs(_OUT_DIR, exist_ok=True)

        if which == "tdse":
            try:
                self._write_tdse_input()
            except Exception as e:
                QMessageBox.warning(self, "Error writing input.dat", str(e)); return
            src = os.path.join(_ROOT_DIR, "fortran", "tdse1d.for")
            exe = "tdse1d.exe"
            self._set_running(self.run_tdse_btn, True)
        elif which == "sfa1":
            try:
                self._write_sfa_input()
            except Exception as e:
                QMessageBox.warning(self, "Error writing input_sfa.dat", str(e)); return
            src = os.path.join(_ROOT_DIR, "fortran", "sfa1.for")
            exe = "sfa1.exe"
            self._set_running(self.run_sfa1_btn, True)
        elif which == "sfa2":
            try:
                self._write_sfa_input()
            except Exception as e:
                QMessageBox.warning(self, "Error writing input_sfa.dat", str(e)); return
            src = os.path.join(_ROOT_DIR, "fortran", "sfa2.for")
            exe = "sfa2.exe"
            self._set_running(self.run_sfa2_btn, True)
        else:
            return

        self._running_which = which
        self.progress.setValue(10)
        self.status_lbl.setText(f"Running {which.upper()}...")
        self._log(f"--- Starting {which.upper()} ---")

        self._fort_worker = FortranWorker(src, WORK_DIR, exe_name=exe)
        self._fort_worker.log_line.connect(self._log)
        self._fort_worker.finished.connect(self._fort_done)
        self._fort_worker.start()

    def _compile_and_run_path(self, source_path):
        """Called from the Fortran editor dialog's Compile & Run button."""
        if self._fort_worker and self._fort_worker.isRunning():
            QMessageBox.information(self, "Busy", "A Fortran job is already running.")
            return
        exe = os.path.splitext(os.path.basename(source_path))[0] + ".exe"
        self._fort_dialog.log_box.clear()
        self._fort_dialog.set_compiling(True)
        self._fort_dialog.set_status("Compiling...")
        self._running_which = "editor"
        self._fort_worker = FortranWorker(source_path, WORK_DIR, exe_name=exe)
        self._fort_worker.log_line.connect(self._fort_dialog.append_log)
        self._fort_worker.log_line.connect(self._log)
        self._fort_worker.finished.connect(self._fort_done)
        self._fort_worker.start()

    def _fort_done(self, ok, msg):
        which = getattr(self, '_running_which', '')
        self.progress.setValue(100 if ok else 0)
        self.status_lbl.setText(("Done: " if ok else "Error: ") + msg.split('\n')[0])
        self._log(("OK: " if ok else "FAIL: ") + msg)

        if which in ("tdse", "sfa1", "sfa2") and ok:
            self._copy_outputs_to_output_dir(which)

        if which == "tdse":
            self._set_running(self.run_tdse_btn, False)
            if ok: self._auto_load_tdse()
        elif which == "sfa1":
            self._set_running(self.run_sfa1_btn, False)
            if ok: self._auto_load_sfa1()
        elif which == "sfa2":
            self._set_running(self.run_sfa2_btn, False)
            if ok: self._auto_load_sfa2()
        elif which == "editor":
            self._fort_dialog.set_compiling(False)
            self._fort_dialog.set_status(("OK: " if ok else "FAIL: ") + msg.split('\n')[0], ok)

        if not ok:
            for i in range(self.tabs.count()):
                if "Log" in self.tabs.tabText(i):
                    self.tabs.setCurrentIndex(i); break

    def _set_running(self, btn, busy):
        btn.setEnabled(not busy)
        orig = btn.text()
        if busy:
            btn._orig_text = orig
            btn.setText("Running...")
        else:
            btn.setText(getattr(btn, '_orig_text', orig))

    # ══════════════════════════════════════════════════════════
    #  Output loading
    # ══════════════════════════════════════════════════════════
    def _find_dat(self, name):
        """Search output/ first, then WORK_DIR root."""
        for folder in (_OUT_DIR, WORK_DIR):
            p = os.path.join(folder, name)
            if os.path.exists(p):
                return p
        return None

    def _copy_outputs_to_output_dir(self, which):
        """Copy .dat files to output/ AND to a timestamped run folder."""
        import shutil, json
        from datetime import datetime

        os.makedirs(_OUT_DIR, exist_ok=True)
        os.makedirs(_RUNS_DIR, exist_ok=True)

        if which == "tdse":
            files = ["energy.dat", "wavefunction.dat", "laser.dat"]
        elif which == "sfa1":
            files = ["pic.dat", "central.dat"]
        elif which == "sfa2":
            files = ["trajectory1.dat", "trajectory2.dat"]
        else:
            return

        # Copy to output/ root (latest run — backward compat)
        for fname in files:
            src = os.path.join(WORK_DIR, fname)
            dst = os.path.join(_OUT_DIR, fname)
            if os.path.exists(src):
                shutil.copy2(src, dst)

        # Create timestamped run folder
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        run_name = f"{which}_{stamp}"
        run_dir  = os.path.join(_RUNS_DIR, run_name)
        os.makedirs(run_dir, exist_ok=True)

        for fname in files:
            src = os.path.join(WORK_DIR, fname)
            dst = os.path.join(run_dir, fname)
            if os.path.exists(src):
                shutil.copy2(src, dst)

        # Write params.json snapshot
        params = {"type": which, "timestamp": stamp}
        if which == "tdse":
            params["params"] = self._collect_tdse_params()
        elif which == "sfa1":
            params["params"] = self._collect_sfa_params()
        elif which == "sfa2":
            params["params"] = self._collect_sfa_params()
            params["params_sfa2"] = self._collect_sfa2_params()
        with open(os.path.join(run_dir, "params.json"), 'w') as f:
            json.dump(params, f, indent=2)

        self._log(f"Saved run → output/runs/{run_name}/")

        # Clean stray .dat from root
        for fname in files:
            root_p = os.path.join(WORK_DIR, fname)
            if os.path.exists(root_p):
                try: os.remove(root_p)
                except OSError: pass

    def _auto_load_tdse(self):
        try:
            self._do_load_tdse()
        except Exception as e:
            self._log(f"Auto-load TDSE failed: {e}")

    def _auto_load_sfa1(self):
        try:
            self._do_load_sfa1()
        except Exception as e:
            self._log(f"Auto-load SFA1 failed: {e}")

    def _auto_load_sfa2(self):
        try:
            self._do_load_sfa2()
        except Exception as e:
            self._log(f"Auto-load SFA2 failed: {e}")

    def _load_tdse_output(self):
        try:
            self._do_load_tdse()
        except Exception as e:
            QMessageBox.warning(self, "Load error", str(e))

    def _load_sfa1_output(self):
        try:
            self._do_load_sfa1()
        except Exception as e:
            QMessageBox.warning(self, "Load error", str(e))

    def _load_sfa2_output(self):
        try:
            self._do_load_sfa2()
        except Exception as e:
            QMessageBox.warning(self, "Load error", str(e))

    def _browse_and_load_run(self):
        """Open a folder picker, auto-detect run type, load files and plot."""
        start_dir = _RUNS_DIR if os.path.isdir(_RUNS_DIR) else _OUT_DIR
        folder = QFileDialog.getExistingDirectory(
            self, "Select a saved run folder", start_dir)
        if not folder:
            return
        self._log(f"--- Loading run from: {folder} ---")

        _j = os.path.join
        has = {n: os.path.exists(_j(folder, n)) for n in (
            "energy.dat", "wavefunction.dat", "laser.dat",
            "pic.dat", "central.dat",
            "trajectory1.dat", "trajectory2.dat")}
        loaded_any = False

        try:
            # ── TDSE ──
            if has["energy.dat"]:
                energy = np.loadtxt(_j(folder, "energy.dat"))
                self._last_loaded['energy'] = energy
                self._log(f"  energy.dat: {len(energy)} rows")
                if has["laser.dat"]:
                    laser = np.loadtxt(_j(folder, "laser.dat"))
                    self._last_loaded['laser'] = laser
                    self._plot_laser(laser)
                self._plot_tdse(energy)
                loaded_any = True
                if has["wavefunction.dat"]:
                    wf_path = _j(folder, "wavefunction.dat")
                    sz = os.path.getsize(wf_path) / 1e6
                    self._log(f"  wavefunction.dat: {sz:.1f} MB — background...")
                    self.load_tdse_btn.setEnabled(False)
                    self.load_tdse_btn.setText("Loading wf...")
                    self._wf_loader = WaveformLoader(wf_path)
                    self._wf_loader.finished.connect(self._wf_loaded)
                    self._wf_loader.start()

            # ── SFA1 ──
            if has["pic.dat"]:
                pic = np.loadtxt(_j(folder, "pic.dat"))
                self._last_loaded['pic'] = pic
                self._log(f"  pic.dat: shape {pic.shape}")
                if has["central.dat"]:
                    cent = np.loadtxt(_j(folder, "central.dat"))
                    self._last_loaded['central'] = cent
                else:
                    self._last_loaded['central'] = None
                self._plot_sfa_map()
                self._plot_comparison()
                loaded_any = True

            # ── SFA2 ──
            if has["trajectory1.dat"] or has["trajectory2.dat"]:
                if has["trajectory1.dat"]:
                    self._last_loaded['traj1'] = np.loadtxt(
                        _j(folder, "trajectory1.dat"))
                if has["trajectory2.dat"]:
                    self._last_loaded['traj2'] = np.loadtxt(
                        _j(folder, "trajectory2.dat"))
                self._plot_trajectories()
                loaded_any = True

            # ── params.json ──
            pjson = _j(folder, "params.json")
            if os.path.exists(pjson):
                import json
                with open(pjson, 'r') as f:
                    meta = json.load(f)
                self._log(f"  params.json: type={meta.get('type','?')}  "
                          f"timestamp={meta.get('timestamp','?')}")

            if not loaded_any:
                QMessageBox.warning(self, "No data",
                    f"No recognized .dat files in:\n{folder}")
                return

            # Switch to most relevant tab
            if has["energy.dat"]:
                self.tabs.setCurrentIndex(1)
            elif has["pic.dat"]:
                self.tabs.setCurrentIndex(2)
            elif has["trajectory1.dat"] or has["trajectory2.dat"]:
                self.tabs.setCurrentIndex(3)

            self.status_lbl.setText(
                f"Loaded: {os.path.basename(folder)}")

        except Exception as e:
            self._log(f"  Load error: {e}")
            QMessageBox.warning(self, "Load error", str(e))

    def _do_load_tdse(self):
        energy_path = self._find_dat("energy.dat")
        laser_path  = self._find_dat("laser.dat")
        wf_path     = self._find_dat("wavefunction.dat")

        if energy_path is None:
            raise FileNotFoundError("energy.dat not found in output/ or working_group_3/")

        energy = np.loadtxt(energy_path)
        self._last_loaded['energy'] = energy
        self._log(f"Loaded energy.dat ({energy_path}), {len(energy)} rows")

        if laser_path:
            laser = np.loadtxt(laser_path)
            self._last_loaded['laser'] = laser
            self._log(f"Loaded laser.dat ({laser_path})")
            self._plot_laser(laser)

        # Plot energy/overview immediately (no wavefunction needed)
        self._plot_tdse(energy)
        self.tabs.setCurrentIndex(1)  # TDSE tab

        if wf_path:
            sz_mb = os.path.getsize(wf_path) / 1e6
            self._log(f"wavefunction.dat: {sz_mb:.1f} MB — loading in background...")
            self.load_tdse_btn.setEnabled(False)
            self.load_tdse_btn.setText("Loading wf...")
            self._wf_loader = WaveformLoader(wf_path)
            self._wf_loader.finished.connect(self._wf_loaded)
            self._wf_loader.start()
        else:
            self._log("wavefunction.dat not found — wavefunction plots unavailable")

    def _wf_loaded(self, wf, msg):
        """Called from WaveformLoader thread when wavefunction.dat is parsed."""
        self.load_tdse_btn.setEnabled(True)
        self.load_tdse_btn.setText("Load Output")
        if wf is None:
            self._log(f"wavefunction.dat load failed: {msg}")
            self._last_loaded['wavefunction'] = None
            return
        self._last_loaded['wavefunction'] = wf
        self._log(f"Loaded wavefunction.dat: {msg}")
        n_steps = len(wf)
        self.tdse_step_spin.setRange(0, n_steps - 1)
        self.tdse_step_slider.setRange(0, n_steps - 1)
        self.tdse_step_spin.setValue(n_steps - 1)   # jump to last frame
        energy = self._last_loaded.get('energy')
        if energy is not None:
            self._plot_tdse(energy)

    def _do_load_sfa1(self):
        pic_path    = self._find_dat("pic.dat")
        cent_path   = self._find_dat("central.dat")
        if pic_path is None:
            raise FileNotFoundError("pic.dat not found in output/ or working_group_3/")
        self._log(f"Loading pic.dat ({pic_path})...")
        pic = np.loadtxt(pic_path)
        self._last_loaded['pic'] = pic
        self._log(f"Loaded pic.dat: shape {pic.shape}")
        if cent_path:
            cent = np.loadtxt(cent_path)
            self._last_loaded['central'] = cent
            self._log(f"Loaded central.dat: {len(cent)} rows")
        else:
            self._last_loaded['central'] = None
        self._plot_sfa_map()
        self._plot_comparison()
        self.tabs.setCurrentIndex(2)  # SFA Map tab

    def _do_load_sfa2(self):
        t1_path = self._find_dat("trajectory1.dat")
        t2_path = self._find_dat("trajectory2.dat")
        if t1_path is None and t2_path is None:
            raise FileNotFoundError("trajectory1.dat and trajectory2.dat not found")
        if t1_path:
            t1 = np.loadtxt(t1_path)
            self._last_loaded['traj1'] = t1
            self._log(f"Loaded trajectory1.dat: {len(t1)} rows")
        if t2_path:
            t2 = np.loadtxt(t2_path)
            self._last_loaded['traj2'] = t2
            self._log(f"Loaded trajectory2.dat: {len(t2)} rows")
        self._plot_trajectories()
        self.tabs.setCurrentIndex(3)  # Trajectories tab

    # ══════════════════════════════════════════════════════════
    #  Plotting
    # ══════════════════════════════════════════════════════════
    def _plot_laser(self, laser):
        self.plot_laser.clear_all()
        ax1, ax2 = self.plot_laser.axes
        t = laser[:, 0]
        E = laser[:, 1]
        ax1.plot(t, E, color='#64c8ff', lw=0.9)
        ax1.set_xlabel('Time (a.u.)')
        ax1.set_ylabel('E(t) (a.u.)')
        ax1.set_title('Laser electric field  (laser.dat)', color='#64c8ff')

        env = np.abs(E)
        ax2.fill_between(t, env, alpha=0.4, color='#ff9040')
        ax2.plot(t, env, color='#ff9040', lw=0.8)
        ax2.set_xlabel('Time (a.u.)')
        ax2.set_ylabel('|E(t)|')
        ax2.set_title('Envelope', color='#ff9060')

        self.plot_laser.fig.tight_layout()
        self.plot_laser.draw()

    # ── TDSE step sync helpers ─────────────────────────────────
    def _tdse_step_changed(self, value):
        self.tdse_step_slider.blockSignals(True)
        self.tdse_step_slider.setValue(value)
        self.tdse_step_slider.blockSignals(False)
        self._replot_tdse_wf()

    def _tdse_slider_changed(self, value):
        self.tdse_step_spin.blockSignals(True)
        self.tdse_step_spin.setValue(value)
        self.tdse_step_spin.blockSignals(False)
        self._replot_tdse_wf()

    def _tdse_get_axes(self):
        """Return (dx_eff, step, wf, energy) for current state."""
        dx      = self._param_rows['dx'].get_value() if 'dx' in self._param_rows else 0.2
        dt      = self._param_rows['dt'].get_value() if 'dt' in self._param_rows else 0.05
        wf      = self._last_loaded.get('wavefunction')
        energy  = self._last_loaded.get('energy')
        step    = self.tdse_step_spin.value()
        if wf is not None:
            step = min(step, len(wf) - 1)
            t_au = step * 100 * dt
            self.tdse_step_info.setText(
                f"  step {step}/{len(wf)-1}  |  t ≈ {t_au:.0f} a.u."
                f" ≈ {t_au*0.02419:.2f} fs")
        return dx, dt, step, wf, energy

    def _plot_tdse(self, energy):
        """Entry point called after loading — dispatches to current sub-tab."""
        self._replot_tdse_wf()

    def _replot_tdse_wf(self):
        """Dispatch to the active TDSE sub-tab's plot method."""
        dx, dt, step, wf, energy = self._tdse_get_axes()
        sub = self.tdse_sub.currentIndex() if hasattr(self, 'tdse_sub') else 0
        if sub == 0:
            self._plot_wf_tab(wf, dx, step, energy)
        elif sub == 1:
            self._plot_energy_norm_tab(energy, wf, dx, dt)
        elif sub == 2:
            self._plot_momentum_spectrum_tab(wf, dx, step)
        elif sub == 3:
            self._plot_tdse_advanced_tab(wf, dx, dt, energy)

    # ── Sub-tab 0: Wavefunction heatmap + snapshot ─────────────
    def _plot_wf_tab(self, wf, dx, step, energy):
        ax_heat, ax_snap = self.plot_tdse_wf.axes
        cmap    = self.tdse_cmap.currentText() if hasattr(self, 'tdse_cmap') else 'viridis'
        use_log = self.tdse_log_cb.isChecked()
        a_soft  = self._param_rows['asoft'].get_value() if 'asoft' in self._param_rows else 1.0

        if wf is None or len(wf) == 0:
            self.plot_tdse_wf.clear_all()
            for ax in (ax_heat, ax_snap):
                ax.text(0.5, 0.5, 'Run TDSE then click Load Output',
                        ha='center', va='center', transform=ax.transAxes,
                        color='#506880', fontsize=11)
            self.plot_tdse_wf.draw(); return

        n_snap, n_x = wf.shape
        dx_eff = dx * 4            # wf written every 4th grid point
        x_arr  = (np.arange(n_x) - n_x // 2) * dx_eff
        t_arr  = np.arange(n_snap) * 100   # every 100 time steps

        # ── Full heatmap redraw only when data/colormap/scale changes ──
        cache_key = (id(wf), cmap, use_log)
        if getattr(self, '_wf_cache_key', None) != cache_key:
            # Rebuild axes from scratch to avoid colorbar geometry drift
            fig = self.plot_tdse_wf.fig
            fig.clf()
            fig.patch.set_facecolor('#1e2d40')
            ax_heat = fig.add_subplot(2, 1, 1)
            ax_snap = fig.add_subplot(2, 1, 2)
            for ax in (ax_heat, ax_snap):
                ax.set_facecolor('#111c28')
                for sp in ax.spines.values():
                    sp.set_edgecolor('#2e4a6a')
            self.plot_tdse_wf.axes = [ax_heat, ax_snap]
            self._wf_cbar = None

            data = wf.copy()
            if use_log:
                data = np.log10(np.where(data > 1e-30, data, 1e-30))
            vmax = np.percentile(data, 99.5)
            im = ax_heat.imshow(data, aspect='auto', origin='lower',
                                extent=[x_arr[0], x_arr[-1], t_arr[0], t_arr[-1]],
                                cmap=cmap, vmin=data.min(), vmax=vmax,
                                interpolation='nearest')
            try:
                self._wf_cbar = self.plot_tdse_wf.fig.colorbar(
                    im, ax=ax_heat, fraction=0.035, pad=0.03)
            except Exception:
                self._wf_cbar = None
            ax_heat.set_xlabel('x (a.u.)', fontsize=9)
            ax_heat.set_ylabel('Time step', fontsize=9)
            ax_heat.set_title(
                '|ψ(x,t)|² (log₁₀)' if use_log else '|ψ(x,t)|²  — time evolution heatmap',
                color='#64c8ff', fontsize=10)
            self._wf_cache_key = cache_key
            self._wf_hline = None

        # ── Update red step-marker line (remove old, add new) ──
        old_line = getattr(self, '_wf_hline', None)
        if old_line is not None:
            try: old_line.remove()
            except Exception: pass
        self._wf_hline = ax_heat.axhline(
            step * 100, color='#ff4040', lw=1.0, ls='--', alpha=0.85)

        # ── Always redraw snapshot at current step ──
        ax_snap.cla()
        ax_snap.set_facecolor('#111c28')
        for sp in ax_snap.spines.values():
            sp.set_edgecolor('#2e4a6a')

        row  = wf[step]
        x_sn = (np.arange(len(row)) - len(row) // 2) * dx_eff
        dens = np.where(row > 1e-30, row, 1e-30) if use_log else row
        if use_log:
            ax_snap.semilogy(x_sn, dens, color='#64c8ff', lw=1.0)
        else:
            ax_snap.fill_between(x_sn, dens, alpha=0.22, color='#64c8ff')
            ax_snap.plot(x_sn, dens, color='#64c8ff', lw=1.0)

        x_v   = np.linspace(max(x_sn[0], -400), min(x_sn[-1], 400), 600)
        V     = -1.0 / np.sqrt(x_v**2 + a_soft**2)
        scale = dens.max() * 0.7 / max(abs(V.min()), 1e-10)
        ax_snap.plot(x_v, V * scale, color='#ff9040', lw=0.9, ls='--',
                     alpha=0.75, label='V(x) (scaled)')
        ax_snap.set_xlabel('x (a.u.)', fontsize=9)
        ax_snap.set_ylabel('|ψ|²', fontsize=9)
        ax_snap.set_title(f'Snapshot at step {step}', color='#64c8ff', fontsize=10)
        ax_snap.legend(fontsize=8, loc='upper right')

        self.plot_tdse_wf.draw()

    # ── Sub-tab 1: Energy convergence + norm ───────────────────
    def _plot_energy_norm_tab(self, energy, wf, dx, dt):
        self.plot_tdse_en.clear_all()
        ax_e, ax_n = self.plot_tdse_en.axes

        if energy is None:
            for ax in (ax_e, ax_n):
                ax.text(0.5, 0.5, 'Run TDSE then click Load Output',
                        ha='center', va='center', transform=ax.transAxes,
                        color='#506880', fontsize=11)
            self.plot_tdse_en.draw(); return

        t = energy[:, 0]
        e = energy[:, 1]
        irelax = int(self._param_rows['irelax'].get_value()
                     if 'irelax' in self._param_rows else 1000)

        # Split relaxation vs propagation
        rel_mask  = t <= irelax
        prop_mask = t >  irelax
        if rel_mask.any():
            ax_e.plot(t[rel_mask], e[rel_mask],
                      color='#50c8ff', lw=0.9, label='Relaxation (imaginary time)')
        if prop_mask.any():
            ax_e.plot(t[prop_mask], e[prop_mask],
                      color='#ff9040', lw=0.9, label='Real-time propagation')
        if len(e):
            e_gs = e[irelax - 1] if irelax <= len(e) else e[-1]
            ax_e.axhline(e_gs, color='#60d860', lw=0.7, ls=':',
                         alpha=0.7, label=f'E_gs = {e_gs:.4f} a.u.')
        ax_e.set_xlabel('Time step', fontsize=9)
        ax_e.set_ylabel('Energy (a.u.)', fontsize=9)
        ax_e.set_title('Energy vs time  (energy.dat)', color='#64c8ff', fontsize=10)
        ax_e.legend(fontsize=8)

        # Norm / ionization from wavefunction
        dx_eff = dx * 4
        if wf is not None and len(wf) > 1:
            norm_s = np.sum(wf, axis=1) * dx_eff
            if norm_s[0] > 0:
                norm_s = norm_s / norm_s[0]
            t_n = np.arange(len(norm_s)) * 100
            ioniz = 1.0 - norm_s
            ax_n.plot(t_n, norm_s, color='#50c8ff', lw=0.9, label='N(t) — norm')
            ax_n.plot(t_n, ioniz,  color='#ff6060', lw=0.9, ls='--',
                      label='P_ion(t) = 1 − N(t)')
            ax_n.set_ylim(-0.05, 1.15)
            ax_n.set_xlabel('Time step', fontsize=9)
            ax_n.set_ylabel('Probability', fontsize=9)
            ax_n.set_title('Norm  +  ionization probability', color='#64c8ff', fontsize=10)
            ax_n.legend(fontsize=8)
        else:
            ax_n.text(0.5, 0.5,
                      'wavefunction.dat not loaded\n(ionization curve needs it)',
                      ha='center', va='center', transform=ax_n.transAxes,
                      color='#506880', fontsize=11)
            ax_n.set_title('Ionization probability (needs wavefunction.dat)',
                           color='#64c8ff', fontsize=10)

        self.plot_tdse_en.fig.tight_layout()
        self.plot_tdse_en.draw()

    # ── Sub-tab 2: Photoelectron momentum spectrum (FFT) ───────
    def _plot_momentum_spectrum_tab(self, wf, dx, step):
        self.plot_tdse_spec.clear_all()
        ax = self.plot_tdse_spec.axes[0]
        use_log = self.tdse_log_cb.isChecked()

        if wf is None or len(wf) == 0:
            ax.text(0.5, 0.5, 'Run TDSE then click Load Output',
                    ha='center', va='center', transform=ax.transAxes,
                    color='#506880', fontsize=11)
            self.plot_tdse_spec.draw(); return

        row     = wf[step]
        dx_eff  = dx * 4
        n       = len(row)
        # sqrt(|psi|^2) to recover amplitude, then FFT
        psi_amp = np.sqrt(np.maximum(row, 0.0))
        psi_k   = np.fft.fftshift(np.fft.fft(psi_amp))
        dp      = 2 * np.pi / (n * dx_eff)
        p_arr   = (np.arange(n) - n // 2) * dp
        spec    = np.abs(psi_k) ** 2

        # Keep only |p| < 3 a.u. for readability
        mask = np.abs(p_arr) < 3.0
        p_pl = p_arr[mask]
        s_pl = spec[mask]

        if use_log:
            s_pl = np.where(s_pl > 1e-40, s_pl, 1e-40)
            ax.semilogy(p_pl, s_pl, color='#64c8ff', lw=0.9)
        else:
            ax.fill_between(p_pl, s_pl, alpha=0.22, color='#64c8ff')
            ax.plot(p_pl, s_pl, color='#64c8ff', lw=0.9)

        # ATI cutoff markers
        try:
            omega_v = (self._param_rows.get('omega') or
                       self._param_rows.get('peakfield'))
            field_v  = (self._param_rows.get('peakfield') or
                        self._param_rows.get('field'))
            if omega_v and field_v:
                om = omega_v.get_value()
                fl = field_v.get_value()
                Up = fl**2 / (4 * om**2)
                for n_up, col, lbl in [(2, '#ffb830', '√(4Up)'), (10, '#ff6060', '√(20Up)')]:
                    pm = np.sqrt(2 * n_up * Up)
                    for sg in [1, -1]:
                        ax.axvline(sg * pm, color=col, lw=0.9, ls='--', alpha=0.7,
                                   label=lbl if sg == 1 else None)
                ax.legend(fontsize=8)
        except Exception:
            pass

        ax.set_xlabel('Momentum p (a.u.)', fontsize=9)
        ax.set_ylabel('|ψ̃(p)|²  (arb. units)', fontsize=9)
        ax.set_title(f'Photoelectron spectrum (FFT)  at step {step}',
                     color='#64c8ff', fontsize=10)
        self.plot_tdse_spec.fig.tight_layout()
        self.plot_tdse_spec.draw()

    # ── Sub-tab 3: Advanced diagnostics ───────────────────────
    def _plot_tdse_advanced_tab(self, wf, dx, dt, energy):
        self.plot_tdse_adv.clear_all()
        axes = self.plot_tdse_adv.axes   # 4 axes: TL, TR, BL, BR
        ax_x, ax_v, ax_n, ax_w = axes

        dx_eff  = dx * 4
        a_soft  = self._param_rows['asoft'].get_value() if 'asoft' in self._param_rows else 1.0
        xcap_v  = self._param_rows['xcap'].get_value()  if 'xcap'  in self._param_rows else 1500.

        # ── Softcore potential (top-right, works without wf) ──
        x_v = np.linspace(-min(250, xcap_v * 0.4), min(250, xcap_v * 0.4), 800)
        V   = -1.0 / np.sqrt(x_v**2 + a_soft**2)
        ax_v.plot(x_v, V, color='#ff9040', lw=1.1)
        ax_v.axhline(-0.5, color='#5080a0', lw=0.7, ls='--',
                     alpha=0.7, label='H ground E = -0.5 a.u.')
        ax_v.fill_between(x_v, V, alpha=0.12, color='#ff9040')
        ax_v.set_ylim(max(V.min() * 1.15, -6.0), 0.3)
        ax_v.set_xlabel('x (a.u.)', fontsize=8)
        ax_v.set_ylabel('V(x) (a.u.)', fontsize=8)
        ax_v.set_title(f'Softcore potential  a = {a_soft:.2f} a.u.',
                       color='#64c8ff', fontsize=9)
        ax_v.legend(fontsize=7)

        if wf is None or len(wf) == 0:
            for ax in (ax_x, ax_n, ax_w):
                ax.text(0.5, 0.5, 'Load wavefunction.dat\nto see these plots',
                        ha='center', va='center', transform=ax.transAxes,
                        color='#506880', fontsize=9)
            self.plot_tdse_adv.fig.tight_layout()
            self.plot_tdse_adv.draw(); return

        n_snap, n_x = wf.shape
        x_arr = (np.arange(n_x) - n_x // 2) * dx_eff
        t_arr = np.arange(n_snap) * 100

        norm_s = np.sum(wf, axis=1) * dx_eff
        safe_n = np.where(norm_s > 1e-30, norm_s, 1e-30)

        # ── <x>(t) dipole expectation (top-left) ──
        x_exp = np.sum(wf * x_arr[np.newaxis, :], axis=1) * dx_eff / safe_n
        ax_x.plot(t_arr, x_exp, color='#64c8ff', lw=0.9)
        ax_x.axhline(0, color='#2e4a6a', lw=0.6, ls=':')
        ax_x.set_xlabel('Time step', fontsize=8)
        ax_x.set_ylabel('<x> (a.u.)', fontsize=8)
        ax_x.set_title('<x>(t)  —  dipole expectation', color='#64c8ff', fontsize=9)

        # ── Norm + ionization rate (bottom-left) ──
        norm_n = norm_s / norm_s[0] if norm_s[0] > 0 else norm_s
        ax_n.plot(t_arr, norm_n, color='#50c8ff', lw=0.9, label='N(t)')
        if len(norm_n) > 3:
            rate = -np.gradient(norm_n, t_arr)
            ax_n2 = ax_n.twinx()
            ax_n2.plot(t_arr, rate, color='#ff6060', lw=0.7, alpha=0.7)
            ax_n2.set_ylabel('−dN/dt', color='#ff6060', fontsize=7)
            ax_n2.tick_params(axis='y', labelcolor='#ff6060', labelsize=7)
        ax_n.set_xlabel('Time step', fontsize=8)
        ax_n.set_ylabel('Norm N(t)', fontsize=8, color='#50c8ff')
        ax_n.set_title('Norm  +  ionization rate', color='#64c8ff', fontsize=9)
        ax_n.legend(fontsize=7, loc='lower left')

        # ── Wavepacket width Δx(t) (bottom-right) ──
        x2_exp = np.sum(wf * x_arr[np.newaxis, :]**2, axis=1) * dx_eff / safe_n
        width  = np.sqrt(np.maximum(x2_exp - x_exp**2, 0.0))
        ax_w.plot(t_arr, width, color='#c080ff', lw=0.9)
        ax_w.set_xlabel('Time step', fontsize=8)
        ax_w.set_ylabel('Δx (a.u.)', fontsize=8)
        ax_w.set_title('Wavepacket width  Δx = √(<x²>−<x>²)', color='#64c8ff', fontsize=9)

        self.plot_tdse_adv.fig.tight_layout()
        self.plot_tdse_adv.draw()

    # Legacy stub (keeps old call sites working)
    def _plot_wf_snapshot(self, ax, row):
        dx = self._param_rows['dx'].get_value() if 'dx' in self._param_rows else 0.2
        n  = len(row)
        x  = (np.arange(n) - n // 2) * dx * 4
        dens = row
        if self.tdse_log_cb.isChecked():
            dens = np.where(dens > 1e-30, dens, 1e-30)
            ax.semilogy(x, dens, color='#64c8ff', lw=0.9)
        else:
            ax.plot(x, dens, color='#64c8ff', lw=0.9)
        ax.set_xlabel('x (a.u.)')
        ax.set_ylabel('|ψ|²')
        ax.set_title('Wavefunction snapshot', color='#64c8ff')

    def _plot_sfa_map(self):
        pic  = self._last_loaded.get('pic')
        cent = self._last_loaded.get('central')
        if pic is None: return

        # Wipe the entire figure and rebuild axes fresh — the only reliable way
        # to remove colorbars without matplotlib geometry drift.
        fig = self.plot_sfa.fig
        fig.clf()
        fig.patch.set_facecolor('#1e2d40')
        ax_map  = fig.add_subplot(1, 2, 1)
        ax_spec = fig.add_subplot(1, 2, 2)
        for ax in (ax_map, ax_spec):
            ax.set_facecolor('#111c28')
            for sp in ax.spines.values():
                sp.set_edgecolor('#2e4a6a')
        self.plot_sfa.axes = [ax_map, ax_spec]   # keep in sync with clear_all()

        pstep = self._param_rows['pstep'].get_value() if 'pstep' in self._param_rows else 0.005
        nr, nc = pic.shape
        # Use central.dat for exact pz grid if available, else compute
        if cent is not None and cent.ndim == 2 and cent.shape[1] >= 1:
            pz_vals = cent[:, 0]
        else:
            pz_vals = np.arange(-(nr // 2), nr - nr // 2) * pstep
        # pr grid: Fortran always writes j=-200..200 (401 cols)
        pr_vals = np.arange(-(nc // 2), nc - nc // 2) * pstep

        data = pic.copy()
        data[data < 0] = 0
        use_log = self.sfa_log_cb.isChecked()
        if use_log:
            data = np.log10(data + 1e-40)
            vmin = data.max() - 8   # show 8 decades of dynamic range
            vmax = data.max()
        else:
            vmin = 0
            vmax = np.percentile(data, 99.5)

        cmap = self.sfa_cmap.currentText()
        # imshow is much faster than pcolormesh for regular grids.
        # data.T shape = (nc=pr, nr=pz) → rows=pr (y), cols=pz (x), origin='lower'
        extent = [float(pz_vals[0]), float(pz_vals[-1]),
                  float(pr_vals[0]), float(pr_vals[-1])]
        im = ax_map.imshow(data.T, aspect='auto', origin='lower',
                           extent=extent, cmap=cmap,
                           vmin=vmin, vmax=vmax, interpolation='nearest')
        # Lock axes to data extent — prevents rings from zooming out the view
        ax_map.set_xlim(pz_vals[0], pz_vals[-1])
        ax_map.set_ylim(pr_vals[0], pr_vals[-1])
        try:
            self._sfa_cbar = self.plot_sfa.fig.colorbar(
                im, ax=ax_map, fraction=0.04, pad=0.03)
            self._sfa_cbar.ax.tick_params(labelsize=7)
            if use_log:
                self._sfa_cbar.set_label('log₁₀ |T|²', fontsize=8)
        except Exception:
            self._sfa_cbar = None

        ax_map.set_xlabel('pz (a.u.)  [laser polarization]', fontsize=10)
        ax_map.set_ylabel('pr (a.u.)  [perpendicular]', fontsize=10)
        ax_map.set_title('SFA Momentum Distribution' + (' (log₁₀)' if use_log else ''),
                         color='#64c8ff')

        # ATI cutoff rings — drawn with clip_on so they stay within the axes box
        pz_lim = abs(float(pz_vals[-1]))
        pr_lim = abs(float(pr_vals[-1]))
        try:
            field = self._param_rows['field'].get_value()
            omega = self._param_rows['omega'].get_value()
            ip    = self._param_rows['ip'].get_value()
            a     = _au_info(omega, field, ip)
            p_2up  = math.sqrt(4  * a['Up_au'])   # direct ATI cutoff
            p_10up = math.sqrt(20 * a['Up_au'])   # rescattering plateau
            theta  = np.linspace(0, 2 * math.pi, 400)
            ax_map.plot(p_2up  * np.cos(theta), p_2up  * np.sin(theta),
                        color='cyan',    lw=0.9, ls='--', alpha=0.8,
                        label=f'2Up  ({2*a["Up_eV"]:.1f} eV, p={p_2up:.2f})',
                        clip_on=True)
            ax_map.plot(p_10up * np.cos(theta), p_10up * np.sin(theta),
                        color='#cc44ff', lw=0.9, ls='--', alpha=0.8,
                        label=f'10Up ({10*a["Up_eV"]:.1f} eV, p={p_10up:.2f})',
                        clip_on=True)
            # Warn if rings are outside the plot
            notes = []
            if p_2up  > pz_lim: notes.append(f'2Up ring p={p_2up:.2f} a.u. > grid ({pz_lim:.2f})')
            if p_10up > pz_lim: notes.append(f'10Up ring p={p_10up:.2f} a.u. > grid ({pz_lim:.2f})')
            if notes:
                ax_map.text(0.02, 0.02, '\n'.join(notes), transform=ax_map.transAxes,
                            color='#ffaa44', fontsize=7, va='bottom',
                            bbox=dict(boxstyle='round,pad=0.3', fc='#1a1a2a', alpha=0.8))
            ax_map.legend(fontsize=7, loc='upper right')
        except Exception:
            pass

        # ── Right panel: on-axis spectrum (pr = 0) from central.dat ──
        if cent is not None:
            pz_c = cent[:, 0]
            yld  = cent[:, 1].copy()
            if use_log:
                yld = np.log10(yld + 1e-40)
            ax_spec.plot(pz_c, yld, color='#ff9040', lw=1.2)
            ax_spec.fill_between(pz_c, yld.min(), yld, alpha=0.25, color='#ff9040')
            ax_spec.set_xlim(float(pz_c[0]), float(pz_c[-1]))
            ax_spec.set_xlabel('pz (a.u.)', fontsize=10)
            ax_spec.set_ylabel('log₁₀ yield' if use_log else 'Yield (arb.)', fontsize=10)
            ax_spec.set_title('On-axis spectrum  (central.dat,  pr = 0)', color='#ff9060')
            try:
                a = _au_info(self._param_rows['omega'].get_value(),
                             self._param_rows['field'].get_value(),
                             self._param_rows['ip'].get_value())
                p_dir = math.sqrt(4 * a['Up_au'])          # direct ATI  2Up
                p_sca = math.sqrt(20 * a['Up_au'])         # rescattering 10Up
                for p, col, lbl in [(p_dir, 'cyan',    f'2Up'),
                                    (p_sca, '#cc44ff', f'10Up')]:
                    ax_spec.axvline( p, color=col, lw=0.9, ls='--', label=lbl, alpha=0.8)
                    ax_spec.axvline(-p, color=col, lw=0.9, ls='--',            alpha=0.8)
                ax_spec.legend(fontsize=8)
            except Exception:
                pass
        else:
            # Fallback: pr-integrated spectrum
            spec = pic.sum(axis=1)
            if use_log:
                spec = np.log10(spec + 1e-40)
            ax_spec.plot(pz_vals, spec, color='#ff9040', lw=1.2)
            ax_spec.set_xlim(float(pz_vals[0]), float(pz_vals[-1]))
            ax_spec.set_xlabel('pz (a.u.)', fontsize=10)
            ax_spec.set_ylabel('log₁₀ (pr-sum)' if use_log else 'Yield (pr-sum)', fontsize=10)
            ax_spec.set_title('pr-integrated spectrum', color='#ff9060')

        self.plot_sfa.fig.tight_layout()
        self.plot_sfa.draw()

    def _replot_sfa_map(self):
        if self._last_loaded.get('pic') is not None:
            self._plot_sfa_map()

    def _plot_trajectories(self):
        """Dispatch to the correct sub-tab plotter."""
        idx = self.traj_sub.currentIndex()
        if idx == 0:
            self._plot_traj_basic()
        elif idx == 1:
            self._plot_traj_phase_space()
        elif idx == 2:
            self._plot_traj_3d()
        elif idx == 3:
            self._plot_traj_energy()

    def _replot_trajectories(self):
        self._plot_trajectories()

    def _get_traj_data(self):
        """Return (traj1, traj2) arrays based on checkbox state."""
        t1 = self._last_loaded.get('traj1') if self.traj_cb1.isChecked() else None
        t2 = self._last_loaded.get('traj2') if self.traj_cb2.isChecked() else None
        # Validate shape
        for arr in (t1, t2):
            if arr is not None:
                if arr.ndim == 1:
                    arr = arr.reshape(1, -1)
                if arr.shape[1] < 5:
                    arr = None
        return t1, t2

    # ── Sub-tab 0: Basic position & momentum vs time ──────────
    def _plot_traj_basic(self):
        self.plot_traj.clear_all()
        ax_z, ax_x, ax_pz, ax_px = self.plot_traj.axes
        traj1, traj2 = self._get_traj_data()

        def _plot_one(traj, color, label):
            if traj is None or len(traj) == 0:
                return
            t, z, x, pz, px = traj[:,0], traj[:,1], traj[:,2], traj[:,3], traj[:,4]
            ax_z.plot(t, z, color=color, lw=1.2, label=label)
            ax_x.plot(t, x, color=color, lw=1.2, label=label)
            ax_pz.plot(t, pz, color=color, lw=1.2, label=label)
            ax_px.plot(t, px, color=color, lw=1.2, label=label)

        _plot_one(traj1, '#64c8ff', 'Short traj.')
        _plot_one(traj2, '#ff9040', 'Long traj.')

        for ax, ylabel, title in [
            (ax_z,  'z (a.u.)',  'z(t)  [laser axis]'),
            (ax_x,  'x (a.u.)',  'x(t)  [perp. axis]'),
            (ax_pz, 'pz (a.u.)', 'pz(t)'),
            (ax_px, 'px (a.u.)', 'px(t)'),
        ]:
            ax.set_xlabel('t (a.u.)', fontsize=9)
            ax.set_ylabel(ylabel, fontsize=9)
            ax.set_title(title, color='#64c8ff', fontsize=10)
            if ax == ax_z:
                ax.legend(fontsize=8)

        self.plot_traj.fig.tight_layout()
        self.plot_traj.draw()

    # ── Sub-tab 1: Phase-Space portraits ──────────────────────
    def _plot_traj_phase_space(self):
        from matplotlib.collections import LineCollection
        fig = self.plot_traj_phase.fig
        fig.clf()
        fig.patch.set_facecolor('#1e2d40')
        ax_zp = fig.add_subplot(1, 2, 1)
        ax_xp = fig.add_subplot(1, 2, 2)
        for ax in (ax_zp, ax_xp):
            ax.set_facecolor('#111c28')
            for sp in ax.spines.values():
                sp.set_edgecolor('#2e4a6a')
        self.plot_traj_phase.axes = [ax_zp, ax_xp]

        traj1, traj2 = self._get_traj_data()

        def _phase_line(ax, q, p, t, cmap_name, label):
            """Draw phase-space trajectory colored by time."""
            if len(q) < 2:
                return
            points = np.column_stack([q, p]).reshape(-1, 1, 2)
            segments = np.concatenate([points[:-1], points[1:]], axis=1)
            t_norm = (t - t.min()) / max(t.max() - t.min(), 1e-30)
            lc = LineCollection(segments, cmap=cmap_name, alpha=0.85)
            lc.set_array(t_norm[:-1])
            lc.set_linewidth(1.5)
            ax.add_collection(lc)
            ax.autoscale_view()
            # Start and end markers
            ax.plot(q[0], p[0], 'o', color='white', ms=5, zorder=5,
                    label=f'{label} start')
            ax.plot(q[-1], p[-1], 's', color='white', ms=5, zorder=5,
                    markeredgecolor='#ff4040', markeredgewidth=1.5)

        if traj1 is not None and len(traj1) > 1:
            t, z, x, pz, px = traj1[:,0], traj1[:,1], traj1[:,2], traj1[:,3], traj1[:,4]
            _phase_line(ax_zp, z, pz, t, 'cool', 'Short')
            _phase_line(ax_xp, x, px, t, 'cool', 'Short')

        if traj2 is not None and len(traj2) > 1:
            t, z, x, pz, px = traj2[:,0], traj2[:,1], traj2[:,2], traj2[:,3], traj2[:,4]
            _phase_line(ax_zp, z, pz, t, 'autumn', 'Long')
            _phase_line(ax_xp, x, px, t, 'autumn', 'Long')

        ax_zp.set_xlabel('z (a.u.)', fontsize=10)
        ax_zp.set_ylabel('pz (a.u.)', fontsize=10)
        ax_zp.set_title('Phase space: z vs pz  (color = time)', color='#64c8ff', fontsize=10)
        ax_zp.axhline(0, color='#2e4a6a', lw=0.5, ls=':')
        ax_zp.axvline(0, color='#2e4a6a', lw=0.5, ls=':')

        ax_xp.set_xlabel('x (a.u.)', fontsize=10)
        ax_xp.set_ylabel('px (a.u.)', fontsize=10)
        ax_xp.set_title('Phase space: x vs px  (color = time)', color='#64c8ff', fontsize=10)
        ax_xp.axhline(0, color='#2e4a6a', lw=0.5, ls=':')
        ax_xp.axvline(0, color='#2e4a6a', lw=0.5, ls=':')

        # legend proxy
        if traj1 is not None or traj2 is not None:
            from matplotlib.lines import Line2D
            handles = []
            if traj1 is not None:
                handles.append(Line2D([0],[0], color='#40a0ff', lw=2, label='Short (cool cmap)'))
            if traj2 is not None:
                handles.append(Line2D([0],[0], color='#ff8040', lw=2, label='Long (autumn cmap)'))
            handles.append(Line2D([0],[0], marker='o', color='w', ms=5,
                                  linestyle='', label='Start'))
            handles.append(Line2D([0],[0], marker='s', color='w', ms=5,
                                  markeredgecolor='#ff4040', linestyle='', label='End'))
            ax_zp.legend(handles=handles, fontsize=7, loc='upper left')

        fig.tight_layout()
        self.plot_traj_phase.draw()

    # ── Sub-tab 2: 3D Trajectory ──────────────────────────────
    def _plot_traj_3d(self):
        from mpl_toolkits.mplot3d import Axes3D  # noqa
        from matplotlib.collections import LineCollection
        from mpl_toolkits.mplot3d.art3d import Line3DCollection

        fig = self.traj_3d_fig
        fig.clf()
        fig.patch.set_facecolor('#1e2d40')
        ax = fig.add_subplot(111, projection='3d')
        ax.set_facecolor('#111c28')
        # Dark theme for 3D
        ax.xaxis.pane.fill = False
        ax.yaxis.pane.fill = False
        ax.zaxis.pane.fill = False
        ax.xaxis.pane.set_edgecolor('#2e4a6a')
        ax.yaxis.pane.set_edgecolor('#2e4a6a')
        ax.zaxis.pane.set_edgecolor('#2e4a6a')
        ax.tick_params(axis='x', colors='#7090b0', labelsize=7)
        ax.tick_params(axis='y', colors='#7090b0', labelsize=7)
        ax.tick_params(axis='z', colors='#7090b0', labelsize=7)

        traj1, traj2 = self._get_traj_data()

        def _draw_3d(traj, cmap_name, label):
            if traj is None or len(traj) < 2:
                return
            t, z, x, pz, px = traj[:,0], traj[:,1], traj[:,2], traj[:,3], traj[:,4]
            # Kinetic energy for color
            Ek = 0.5 * (pz**2 + px**2)
            # Build 3D line segments
            points = np.column_stack([z, x, t]).reshape(-1, 1, 3)
            segments = np.concatenate([points[:-1], points[1:]], axis=1)
            Ek_norm = Ek[:-1]
            if Ek_norm.max() > 0:
                Ek_norm = Ek_norm / Ek_norm.max()
            lc = Line3DCollection(segments, cmap=cmap_name, alpha=0.85)
            lc.set_array(Ek_norm)
            lc.set_linewidth(2.0)
            ax.add_collection3d(lc)
            # Start / end markers
            ax.scatter([z[0]], [x[0]], [t[0]], color='white', s=30, zorder=5,
                       depthshade=False, edgecolors='#40a0ff')
            ax.scatter([z[-1]], [x[-1]], [t[-1]], color='white', s=30, zorder=5,
                       marker='s', depthshade=False, edgecolors='#ff4040')
            # Ion position line at z=0, x=0
            ax.plot([0, 0], [0, 0], [t.min(), t.max()],
                    color='#ff6060', lw=0.8, ls=':', alpha=0.5)

        _draw_3d(traj1, 'plasma', 'Short')
        _draw_3d(traj2, 'inferno', 'Long')

        # Set axis limits manually for proper scaling
        all_t, all_z, all_x = [], [], []
        for tr in (traj1, traj2):
            if tr is not None and len(tr) > 1:
                all_t.append(tr[:, 0]); all_z.append(tr[:, 1]); all_x.append(tr[:, 2])
        if all_t:
            all_t = np.concatenate(all_t); all_z = np.concatenate(all_z); all_x = np.concatenate(all_x)
            pad = 0.05
            def _lim(arr):
                mn, mx = arr.min(), arr.max()
                r = max(mx - mn, 1e-6)
                return mn - r*pad, mx + r*pad
            ax.set_xlim(*_lim(all_z))
            ax.set_ylim(*_lim(all_x))
            ax.set_zlim(*_lim(all_t))

        ax.set_xlabel('z (a.u.)  [laser]', fontsize=9, color='#a0c8e8', labelpad=8)
        ax.set_ylabel('x (a.u.)  [perp]', fontsize=9, color='#a0c8e8', labelpad=8)
        ax.set_zlabel('t (a.u.)', fontsize=9, color='#a0c8e8', labelpad=8)
        ax.set_title('3D Electron Trajectory  (color = kinetic energy)',
                      color='#64c8ff', fontsize=11, pad=10)

        # Legend proxy
        from matplotlib.lines import Line2D
        handles = []
        if traj1 is not None:
            handles.append(Line2D([0],[0], color='#cc60ff', lw=2, label='Short (plasma)'))
        if traj2 is not None:
            handles.append(Line2D([0],[0], color='#ff8020', lw=2, label='Long (inferno)'))
        if handles:
            ax.legend(handles=handles, fontsize=8, loc='upper left')

        ax.view_init(elev=25, azim=-60)
        fig.tight_layout()
        self.traj_3d_canvas.draw_idle()

    # ── Sub-tab 3: Energy & Diagnostics ───────────────────────
    def _plot_traj_energy(self):
        fig = self.plot_traj_energy.fig
        fig.clf()
        fig.patch.set_facecolor('#1e2d40')
        ax_ek  = fig.add_subplot(2, 2, 1)
        ax_r   = fig.add_subplot(2, 2, 2)
        ax_act = fig.add_subplot(2, 2, 3)
        ax_hod = fig.add_subplot(2, 2, 4)
        for ax in (ax_ek, ax_r, ax_act, ax_hod):
            ax.set_facecolor('#111c28')
            for sp in ax.spines.values():
                sp.set_edgecolor('#2e4a6a')
        self.plot_traj_energy.axes = [ax_ek, ax_r, ax_act, ax_hod]

        traj1, traj2 = self._get_traj_data()

        # Get Ip for action integral
        try:
            ip = self._param_rows['ip'].get_value() if 'ip' in self._param_rows else 0.5
        except Exception:
            ip = 0.5
        # Get Up for energy markers
        try:
            om = self._param_rows['omega'].get_value()
            fl = self._param_rows['field'].get_value()
            Up = fl**2 / (4 * om**2)
        except Exception:
            Up = None

        def _plot_energy(traj, color, label):
            if traj is None or len(traj) < 2:
                return
            t  = traj[:, 0]
            z  = traj[:, 1]
            x  = traj[:, 2]
            pz = traj[:, 3]
            px = traj[:, 4]

            # Kinetic energy
            Ek = 0.5 * (pz**2 + px**2)
            ax_ek.plot(t, Ek, color=color, lw=1.1, label=label)

            # Distance from ion
            r = np.sqrt(z**2 + x**2)
            ax_r.plot(t, r, color=color, lw=1.1, label=label)

            # Accumulated action: S(t) = integral_0^t [Ek(t') + Ip] dt'
            integrand = Ek + ip
            dt_arr = np.diff(t)
            action = np.zeros(len(t))
            action[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * dt_arr)
            ax_act.plot(t, action, color=color, lw=1.1, label=label)

            # Momentum hodograph: pz vs px
            ax_hod.plot(pz, px, color=color, lw=1.1, label=label, alpha=0.8)
            ax_hod.plot(pz[0], px[0], 'o', color='white', ms=4, zorder=5)
            ax_hod.plot(pz[-1], px[-1], 's', color='white', ms=4, zorder=5,
                        markeredgecolor='#ff4040', markeredgewidth=1.2)

        _plot_energy(traj1, '#64c8ff', 'Short')
        _plot_energy(traj2, '#ff9040', 'Long')

        # Energy cutoff markers
        if Up is not None:
            for n_up, lbl, ls in [(2, '2Up', '--'), (10, '10Up', ':')]:
                e_cut = n_up * Up
                ax_ek.axhline(e_cut, color='#ffb830', lw=0.7, ls=ls, alpha=0.6,
                              label=f'{lbl} = {e_cut:.2f} a.u.')
            ax_ek.axhline(3.17*Up, color='#ff6060', lw=0.7, ls='--', alpha=0.6,
                          label=f'3.17Up = {3.17*Up:.2f} a.u.')

        # z = 0 recollision line on distance plot
        ax_r.axhline(0, color='#ff6060', lw=0.6, ls=':', alpha=0.5)

        ax_ek.set_xlabel('t (a.u.)', fontsize=8)
        ax_ek.set_ylabel('Ek (a.u.)', fontsize=8)
        ax_ek.set_title('Kinetic energy  Ek = (pz^2 + px^2)/2', color='#64c8ff', fontsize=9)
        ax_ek.legend(fontsize=7, loc='upper right')

        ax_r.set_xlabel('t (a.u.)', fontsize=8)
        ax_r.set_ylabel('|r| (a.u.)', fontsize=8)
        ax_r.set_title('Distance from ion  |r| = sqrt(z^2 + x^2)', color='#64c8ff', fontsize=9)
        ax_r.legend(fontsize=7)

        ax_act.set_xlabel('t (a.u.)', fontsize=8)
        ax_act.set_ylabel('S (a.u.)', fontsize=8)
        ax_act.set_title('Accumulated action  S = integral(Ek + Ip) dt', color='#64c8ff', fontsize=9)
        ax_act.legend(fontsize=7)

        ax_hod.set_xlabel('pz (a.u.)', fontsize=8)
        ax_hod.set_ylabel('px (a.u.)', fontsize=8)
        ax_hod.set_title('Momentum hodograph  (pz vs px)', color='#64c8ff', fontsize=9)
        ax_hod.axhline(0, color='#2e4a6a', lw=0.5, ls=':')
        ax_hod.axvline(0, color='#2e4a6a', lw=0.5, ls=':')
        ax_hod.legend(fontsize=7)
        ax_hod.set_aspect('equal', adjustable='datalim')

        fig.tight_layout()
        self.plot_traj_energy.draw()

    def _replot_comparison(self):
        self._plot_comparison()

    # ── Overlay management ─────────────────────────────────────
    _OVERLAY_COLORS = [
        ('#50e0a0', '#e0a050'),  # green / amber
        ('#e060a0', '#60a0e0'),  # pink / light blue
        ('#c0c040', '#a060e0'),  # yellow / purple
        ('#40c0c0', '#c06040'),  # teal / brown
    ]

    def _pin_current_overlay(self):
        """Snapshot current TDSE/SFA spectra as a persistent overlay."""
        wf   = self._last_loaded.get('wavefunction')
        cent = self._last_loaded.get('central')
        pic  = self._last_loaded.get('pic')
        if (wf is None or len(wf) == 0) and cent is None and pic is None:
            self._log("Nothing to pin — load data first.")
            return

        entry = {'label': f'Run {len(self._overlay_runs) + 1}',
                 'tdse_p': None, 'tdse_s': None,
                 'sfa_p': None, 'sfa_s': None}

        # TDSE FFT spectrum (last snapshot)
        if wf is not None and len(wf) > 0:
            dx = self._param_rows['dx'].get_value() if 'dx' in self._param_rows else 0.2
            dx_eff = dx * 4
            row = wf[-1]
            n = len(row)
            psi_amp = np.sqrt(np.maximum(row, 0.0))
            psi_k = np.fft.fftshift(np.fft.fft(psi_amp))
            dp = 2 * np.pi / (n * dx_eff)
            p_arr = (np.arange(n) - n // 2) * dp
            spec = np.abs(psi_k) ** 2
            mask = np.abs(p_arr) < 3.0
            entry['tdse_p'] = p_arr[mask].copy()
            s = spec[mask].copy()
            peak = s.max() if s.max() > 0 else 1.0
            entry['tdse_s'] = s / peak

        # SFA on-axis spectrum
        if cent is not None:
            pz_c = cent[:, 0].copy()
            yld = cent[:, 1].copy()
            peak = yld.max() if yld.max() > 0 else 1.0
            entry['sfa_p'] = pz_c
            entry['sfa_s'] = yld / peak
        elif pic is not None:
            pstep = self._param_rows['pstep'].get_value() if 'pstep' in self._param_rows else 0.005
            nr = pic.shape[0]
            pz_vals = np.arange(-(nr // 2), nr - nr // 2) * pstep
            spec_s = pic.sum(axis=1)
            peak = spec_s.max() if spec_s.max() > 0 else 1.0
            entry['sfa_p'] = pz_vals.copy()
            entry['sfa_s'] = spec_s / peak

        self._overlay_runs.append(entry)
        n = len(self._overlay_runs)
        self._log(f"Pinned overlay #{n}")
        self.cmp_overlay_lbl.setText(f"{n} pinned")
        self._plot_comparison()

    def _clear_overlays(self):
        self._overlay_runs.clear()
        self.cmp_overlay_lbl.setText("")
        self._log("Overlays cleared.")
        self._plot_comparison()

    def _plot_comparison(self):
        wf     = self._last_loaded.get('wavefunction')
        cent   = self._last_loaded.get('central')
        pic    = self._last_loaded.get('pic')
        energy = self._last_loaded.get('energy')

        has_tdse = wf is not None and len(wf) > 0
        has_sfa  = cent is not None or pic is not None
        if not has_tdse and not has_sfa and not self._overlay_runs:
            return

        fig = self.plot_cmp.fig
        fig.clf()
        fig.patch.set_facecolor('#1e2d40')
        ax_l = fig.add_subplot(1, 2, 1)
        ax_r = fig.add_subplot(1, 2, 2)
        for ax in (ax_l, ax_r):
            ax.set_facecolor('#111c28')
            for sp in ax.spines.values():
                sp.set_edgecolor('#2e4a6a')
        self.plot_cmp.axes = [ax_l, ax_r]

        use_log = self.cmp_log_cb.isChecked()

        # ── LEFT: overlay TDSE FFT spectrum + SFA on-axis spectrum ──
        tdse_plotted = False
        sfa_plotted  = False

        # TDSE FFT spectrum (use last snapshot)
        if has_tdse:
            dx  = self._param_rows['dx'].get_value() if 'dx' in self._param_rows else 0.2
            dx_eff = dx * 4
            row = wf[-1]  # last time step
            n   = len(row)
            psi_amp = np.sqrt(np.maximum(row, 0.0))
            psi_k   = np.fft.fftshift(np.fft.fft(psi_amp))
            dp      = 2 * np.pi / (n * dx_eff)
            p_arr   = (np.arange(n) - n // 2) * dp
            spec_t  = np.abs(psi_k) ** 2
            mask = np.abs(p_arr) < 3.0
            p_t  = p_arr[mask]
            s_t  = spec_t[mask]
            # Normalize to peak = 1
            peak_t = s_t.max() if s_t.max() > 0 else 1.0
            s_t = s_t / peak_t
            if use_log:
                s_t = np.where(s_t > 1e-12, s_t, 1e-12)
                ax_l.semilogy(p_t, s_t, color='#64c8ff', lw=1.1,
                              label='TDSE (FFT)', alpha=0.9)
            else:
                ax_l.fill_between(p_t, s_t, alpha=0.15, color='#64c8ff')
                ax_l.plot(p_t, s_t, color='#64c8ff', lw=1.1,
                          label='TDSE (FFT)', alpha=0.9)
            tdse_plotted = True

        # SFA on-axis spectrum
        if cent is not None:
            pz_c = cent[:, 0]
            yld  = cent[:, 1].copy()
            # Normalize to peak = 1
            peak_s = yld.max() if yld.max() > 0 else 1.0
            yld = yld / peak_s
            if use_log:
                yld = np.where(yld > 1e-12, yld, 1e-12)
                ax_l.semilogy(pz_c, yld, color='#ff9040', lw=1.1,
                              label='SFA (central.dat)', alpha=0.9)
            else:
                ax_l.fill_between(pz_c, yld, alpha=0.12, color='#ff9040')
                ax_l.plot(pz_c, yld, color='#ff9040', lw=1.1,
                          label='SFA (central.dat)', alpha=0.9)
            sfa_plotted = True
        elif pic is not None:
            pstep = self._param_rows['pstep'].get_value() if 'pstep' in self._param_rows else 0.005
            nr = pic.shape[0]
            pz_vals = np.arange(-(nr // 2), nr - nr // 2) * pstep
            spec_s = pic.sum(axis=1)
            peak_s = spec_s.max() if spec_s.max() > 0 else 1.0
            spec_s = spec_s / peak_s
            if use_log:
                spec_s = np.where(spec_s > 1e-12, spec_s, 1e-12)
                ax_l.semilogy(pz_vals, spec_s, color='#ff9040', lw=1.1,
                              label='SFA (pr-integrated)', alpha=0.9)
            else:
                ax_l.plot(pz_vals, spec_s, color='#ff9040', lw=1.1,
                          label='SFA (pr-integrated)', alpha=0.9)
            sfa_plotted = True

        # ATI cutoff markers
        try:
            om = self._param_rows['omega'].get_value()
            fl = (self._param_rows.get('peakfield') or self._param_rows.get('field'))
            if fl:
                fl = fl.get_value()
                Up = fl**2 / (4 * om**2)
                for n_up, col, lbl in [(2, '#ffb830', '2Up'), (10, '#ff6060', '10Up')]:
                    pm = math.sqrt(2 * n_up * Up)
                    for sg in [1, -1]:
                        ax_l.axvline(sg * pm, color=col, lw=0.8, ls='--', alpha=0.6,
                                     label=lbl if sg == 1 else None)
        except Exception:
            pass

        # ── Pinned overlay traces ────────────────────────────────
        for i, ov in enumerate(self._overlay_runs):
            ci = i % len(self._OVERLAY_COLORS)
            c_tdse, c_sfa = self._OVERLAY_COLORS[ci]
            lbl_pfx = ov['label']
            if ov['tdse_p'] is not None and ov['tdse_s'] is not None:
                s = ov['tdse_s'].copy()
                if use_log:
                    s = np.where(s > 1e-12, s, 1e-12)
                    ax_l.semilogy(ov['tdse_p'], s, color=c_tdse, lw=0.8,
                                  ls='--', alpha=0.7,
                                  label=f'{lbl_pfx} TDSE')
                else:
                    ax_l.plot(ov['tdse_p'], s, color=c_tdse, lw=0.8,
                              ls='--', alpha=0.7,
                              label=f'{lbl_pfx} TDSE')
                tdse_plotted = True
            if ov['sfa_p'] is not None and ov['sfa_s'] is not None:
                s = ov['sfa_s'].copy()
                if use_log:
                    s = np.where(s > 1e-12, s, 1e-12)
                    ax_l.semilogy(ov['sfa_p'], s, color=c_sfa, lw=0.8,
                                  ls='--', alpha=0.7,
                                  label=f'{lbl_pfx} SFA')
                else:
                    ax_l.plot(ov['sfa_p'], s, color=c_sfa, lw=0.8,
                              ls='--', alpha=0.7,
                              label=f'{lbl_pfx} SFA')
                sfa_plotted = True

        if not tdse_plotted and not sfa_plotted and not self._overlay_runs:
            ax_l.text(0.5, 0.5, 'Run TDSE and/or SFA, then Load Output',
                      ha='center', va='center', transform=ax_l.transAxes,
                      color='#506880', fontsize=11)
        else:
            ax_l.set_xlabel('Momentum p (a.u.)', fontsize=9)
            ax_l.set_ylabel('Normalized yield', fontsize=9)
            title = 'TDSE vs SFA — Momentum Spectrum'
            if self._overlay_runs:
                title += f'  ({len(self._overlay_runs)} pinned)'
            elif tdse_plotted and not sfa_plotted:
                title = 'TDSE Momentum Spectrum (run SFA to overlay)'
            elif sfa_plotted and not tdse_plotted:
                title = 'SFA Momentum Spectrum (run TDSE to overlay)'
            ax_l.set_title(title, color='#64c8ff', fontsize=10)
            ax_l.legend(fontsize=7, loc='upper right')

        # ── RIGHT: ionization probability from TDSE ──
        if energy is not None:
            e = energy[:, 1]
            t = energy[:, 0]
            try:
                irelax = self._param_rows['irelax'].get_value() \
                    if 'irelax' in self._param_rows else 1000
            except Exception:
                irelax = 1000
            irelax = int(irelax)
            if len(e) > irelax:
                t_prop = t[irelax:] - t[irelax]
                e_prop = e[irelax:]
                ax_r.plot(t_prop, e_prop, color='#64c8ff', lw=0.9,
                          label='E(t)')
                ax_r.set_xlabel('Propagation step', fontsize=9)
                ax_r.set_ylabel('Energy (a.u.)', fontsize=9)
                ax_r.set_title('TDSE: Energy during propagation',
                               color='#64c8ff', fontsize=10)
                try:
                    ip = self._param_rows['ip'].get_value() if 'ip' in self._param_rows else 0.5
                    ax_r.axhline(-ip, color='#ffb830', lw=0.8, ls='--',
                                 label=f'-Ip = {-ip:.3f}', alpha=0.7)
                except Exception:
                    pass
                ax_r.legend(fontsize=8)
            else:
                ax_r.plot(t, e, color='#64c8ff', lw=0.9)
                ax_r.set_xlabel('Step', fontsize=9)
                ax_r.set_ylabel('Energy (a.u.)', fontsize=9)
                ax_r.set_title('TDSE: Energy', color='#64c8ff', fontsize=10)
        else:
            ax_r.text(0.5, 0.5, 'Run TDSE to see energy evolution',
                      ha='center', va='center', transform=ax_r.transAxes,
                      color='#506880', fontsize=11)

        fig.tight_layout()
        self.plot_cmp.draw()

    # ══════════════════════════════════════════════════════════
    #  Info HTML
    # ══════════════════════════════════════════════════════════
    def _info_html(self):
        return """
<style>
body  { background:#111c28; color:#c8d8e8; font-family:'Segoe UI',Arial; font-size:10pt; margin:12px; }
h2    { color:#64c8ff; border-bottom:2px solid #2e4a6a; padding-bottom:4px; margin-top:16px; }
h3    { color:#64c8ff; margin-top:14px; margin-bottom:4px; }
table { border-collapse:collapse; width:100%; margin:6px 0 10px 0; font-size:9pt; }
th    { background:#162030; color:#64c8ff; padding:5px 10px; text-align:left; border:1px solid #2e4a6a; }
td    { padding:4px 10px; border:1px solid #2e4a6a; color:#c8d8e8; }
td.code { font-family:Consolas; color:#a8e8ff; font-size:8pt; }
code  { background:#0a1520; color:#a8e8ff; padding:1px 5px; border-radius:3px; font-family:Consolas; }
.box  { background:#0a2030; border-left:3px solid #64c8ff; padding:8px 14px; margin:8px 0; }
.tip  { background:#0a2a1a; border-left:3px solid #40c080; padding:6px 14px; margin:8px 0; color:#80e0b0; }
.warn { background:#1a1000; border-left:3px solid #ffb830; padding:6px 14px; margin:8px 0; color:#ffb870; }
.eq   { color:#a8e8ff; font-family:Consolas; background:#0a1520; padding:4px 10px;
        border-radius:4px; display:block; margin:6px 0; }
.step { background:#102030; border:1px solid #2e4a6a; border-radius:6px;
        padding:8px 14px; margin:6px 0; }
.step b { color:#64c8ff; }
</style>

<h2>Working Group 3 — Strong-Field Ionization</h2>

<div class="box">
This GUI wraps three Fortran 77 simulation programs for studying strong-field
ionization of atoms by intense laser fields. You set parameters in the left sidebar,
the GUI writes input files, compiles and runs the Fortran code, and displays the
results as interactive plots. All parameters map directly to variables in the
Fortran source code.
</div>

<!-- ════════════════════════════════════════════════════════ -->
<h2>How to Use This GUI</h2>

<h3>Step-by-step workflow</h3>

<div class="step">
<b>1. Choose your simulation</b><br>
The left sidebar has three parameter tabs: <b>TDSE</b>, <b>SFA1</b>, and <b>SFA2</b>.
Each tab controls a different Fortran program. Set parameters there.
</div>

<div class="step">
<b>2. Run the simulation</b><br>
Click <b>Run TDSE</b>, <b>Run SFA1 (map)</b>, or <b>Run SFA2 (traj.)</b>.
The GUI writes an input file (input.dat or input_sfa.dat), compiles the Fortran source
with g77, and executes it. Output files (.dat) are produced in the working directory.
</div>

<div class="step">
<b>3. View results</b><br>
Results load automatically into the plot tabs when the simulation finishes.
Switch tabs to see different views (TDSE, SFA Map, Trajectories, Laser Field).
</div>

<div class="step">
<b>4. Re-run with different parameters</b><br>
Change any parameter in the sidebar. The <b>Run</b> button turns <span style="color:#ff9900;">
orange</span> to remind you that the plots are stale. Click Run again.
</div>

<div class="step">
<b>5. Browse saved runs</b><br>
Every run is automatically saved to <code>output/runs/{type}_{timestamp}/</code>
with all .dat files and a params.json snapshot. Click <b>Load Run...</b> in the
sidebar to load any previous run without re-running the simulation.
</div>

<div class="tip">
You can also use <b>Load Output</b> buttons to reload the latest run from the
output/ directory, or <b>Open Fortran Editor</b> to view/edit the Fortran source code
directly. The <b>Comparison</b> tab overlays TDSE and SFA spectra for direct comparison.
</div>

<h3>What happens under the hood</h3>
<p>When you click Run:</p>
<ol>
<li>The GUI reads all spinbox values from the sidebar</li>
<li>Writes them to <code>input.dat</code> (TDSE) or <code>input_sfa.dat</code> (SFA) in Fortran-readable format</li>
<li>Compiles the Fortran source: <code>g77.exe -o prog.exe source.for</code></li>
<li>Runs the compiled executable (this is the slow step)</li>
<li>Output .dat files are copied to <code>output/</code> and to a timestamped archive</li>
<li>The GUI reads the .dat files and draws the plots</li>
</ol>

<!-- ════════════════════════════════════════════════════════ -->
<h2>Parameter Reference</h2>

<p>Every parameter in the sidebar corresponds to a variable in the Fortran source code.
The table below lists each one with its meaning and location.</p>

<h3>TDSE Parameters (tdse1d.for)</h3>
<p>These control the 1D time-dependent Schrodinger equation solver.
Written to <code>input.dat</code> and read by <code>tdse1d.for</code>.</p>

<table>
<tr><th>Parameter</th><th>Fortran var</th><th>Unit</th><th>Default</th><th>Description</th><th>Where in code</th></tr>
<tr><td><b>dx</b></td><td><code>dx</code></td><td>a.u.</td><td>0.2</td>
    <td>Spatial grid spacing. Controls resolution: smaller dx resolves
    higher momentum components but uses more memory and time.
    The grid runs from -NSIZE*dx to +NSIZE*dx.</td>
    <td class="code">tdse1d.for line 22 (read),<br>line 38 (grid init)</td></tr>
<tr><td><b>dt</b></td><td><code>dt</code></td><td>a.u.</td><td>0.05</td>
    <td>Time step for Crank-Nicolson propagation. The CN scheme is
    unconditionally stable, so any dt works, but accuracy requires
    dt * max(V) &lt; 1. Used in the stability parameter
    betae = dt/(2*dx^2).</td>
    <td class="code">tdse1d.for line 23 (read),<br>line 28 (betae)</td></tr>
<tr><td><b>xcap</b></td><td><code>xcap</code></td><td>a.u.</td><td>1500</td>
    <td>Position where the Complex Absorbing Potential (CAP) begins.
    Electrons beyond this point are absorbed to prevent reflection
    from the grid boundary. Should be at least 2x the classical
    excursion amplitude E0/omega^2.</td>
    <td class="code">tdse1d.for line 24 (read),<br>lines 40-41 (CAP)</td></tr>
<tr><td><b>etacap</b></td><td><code>etacap</code></td><td>-</td><td>5e-4</td>
    <td>Steepness of the absorbing boundary. The imaginary potential is
    V_CAP = -i * etacap * (|x| - xcap)^2 for |x| > xcap.
    Too small: incomplete absorption, reflections.
    Too large: spurious reflection from sharp boundary.</td>
    <td class="code">tdse1d.for line 25 (read),<br>lines 40-41 (CAP)</td></tr>
<tr><td><b>asoft</b></td><td><code>asoft</code></td><td>a.u.</td><td>1.0</td>
    <td>Soft-core Coulomb parameter: V(x) = -1/sqrt(x^2 + asoft).
    Regularises the 1/r singularity for the 1D grid.
    asoft = 1.0 gives ground state E0 ~ -0.67 a.u.
    Smaller asoft = deeper binding (closer to hydrogen Ip = 0.5 a.u.).</td>
    <td class="code">tdse1d.for line 26 (read),<br>line 39 (potential)</td></tr>
<tr><td><b>irelax</b></td><td><code>irelax</code></td><td>steps</td><td>1000</td>
    <td>Number of imaginary-time propagation steps to find the ground
    state. Replaces t with -i*tau so the Schrodinger equation becomes
    a diffusion equation. Excited states decay faster, leaving |psi_0>.
    More steps = better convergence.</td>
    <td class="code">tdse1d.for line 29 (read),<br>lines 53-80 (relax loop)</td></tr>
<tr><td><b>iloopmax</b></td><td><code>iloopmax</code></td><td>steps</td><td>40000</td>
    <td>Number of real-time propagation steps under the laser field.
    Total simulated time = iloopmax * dt (a.u.).
    Should cover the full laser pulse plus some free propagation
    afterwards.</td>
    <td class="code">tdse1d.for line 30 (read),<br>lines 85-114 (main loop)</td></tr>
<tr><td><b>ncycles</b></td><td><code>ncycles</code></td><td>cycles</td><td>10</td>
    <td>Number of optical cycles in the sin^2 pulse envelope.
    Pulse duration T_pulse = ncycles * 2*pi/omega.
    More cycles = longer pulse, closer to continuous wave.</td>
    <td class="code">tdse1d.for line 31 (read),<br>lines 214-216 (laser sub)</td></tr>
<tr><td><b>omega</b></td><td><code>omega</code></td><td>a.u.</td><td>0.057</td>
    <td>Laser angular frequency. 0.057 a.u. corresponds to 800 nm
    (Ti:Sapphire laser). Wavelength = 2*pi*c / (omega * 4.134e16 Hz).
    Determines ponderomotive energy Up = E0^2 / (4*omega^2).</td>
    <td class="code">tdse1d.for line 32 (read),<br>lines 214-216 (laser sub)</td></tr>
<tr><td><b>peakfield</b></td><td><code>peakfield</code></td><td>a.u.</td><td>0.057</td>
    <td>Peak electric field amplitude E0. Intensity I = E0^2 * 3.51e16
    W/cm^2. E0 = 0.057 a.u. corresponds to I ~ 1.1e14 W/cm^2.
    Controls tunnel ionization rate (exponential in 1/E0).</td>
    <td class="code">tdse1d.for line 33 (read),<br>line 215 (amplitude)</td></tr>
<tr><td><b>delay</b></td><td><code>delay</code></td><td>a.u.</td><td>100</td>
    <td>Delay of the laser pulse centre from t = 0. The pulse starts
    at t = delay. Allows the ground state to settle before the laser
    arrives.</td>
    <td class="code">tdse1d.for line 34 (read),<br>line 214 (pulse start)</td></tr>
</table>

<h3>SFA1 Parameters (sfa1.for) — Momentum Map</h3>
<p>These control the Strong-Field Approximation momentum map calculation.
Written to <code>input_sfa.dat</code> and read by <code>sfa1.for</code>.</p>

<table>
<tr><th>Parameter</th><th>Fortran var</th><th>Unit</th><th>Default</th><th>Description</th><th>Where in code</th></tr>
<tr><td><b>omega</b></td><td><code>omega</code></td><td>a.u.</td><td>0.057</td>
    <td>Laser frequency (same meaning as TDSE). Used to compute
    the optical period, vector potential A(t), and saddle-point times.</td>
    <td class="code">sfa1.for line 30 (read),<br>line 44 (period calc)</td></tr>
<tr><td><b>field</b></td><td><code>field</code></td><td>a.u.</td><td>0.057</td>
    <td>Peak electric field E0. Determines tunnelling rate through
    the exponential factor exp(-2*(2*Ip+pr^2)^1.5 / (3*|E|)).
    Appears in the prefactor b(t_s) and the action S(t_s).</td>
    <td class="code">sfa1.for line 31 (read),<br>lines 57-76 (saddle pt)</td></tr>
<tr><td><b>ip</b></td><td><code>ip</code></td><td>a.u.</td><td>0.5</td>
    <td>Ionization potential Ip. Hydrogen = 0.5 a.u. (13.6 eV).
    Determines the saddle-point equation: [p + A(t_s)]^2/2 + Ip = 0.
    The Keldysh parameter gamma = sqrt(Ip / (2*Up)).</td>
    <td class="code">sfa1.for line 32 (read),<br>lines 57, 75 (saddle pt)</td></tr>
<tr><td><b>pz min/max</b></td><td><code>ii1, ii2</code></td><td>index</td><td>-400, 400</td>
    <td>Index range along the laser polarization axis (pz).
    Actual momentum: pz = index * pstep. Determines pz grid extent.
    Larger range covers more momentum space but takes longer.</td>
    <td class="code">sfa1.for lines 33-34 (read),<br>line 49 (pz loop)</td></tr>
<tr><td><b>pr min/max</b></td><td><code>jj1, jj2</code></td><td>index</td><td>-200, 200</td>
    <td>Index range perpendicular to laser axis (pr).
    Actual momentum: pr = index * pstep.</td>
    <td class="code">sfa1.for lines 35-36 (read),<br>line 53 (pr loop)</td></tr>
<tr><td><b>pstep</b></td><td><code>pstep</code></td><td>a.u.</td><td>0.005</td>
    <td>Momentum grid spacing. Final momentum values are
    pz = ii * pstep, pr = jj * pstep. Smaller pstep = finer
    resolution but more grid points and longer computation.</td>
    <td class="code">sfa1.for line 37 (read),<br>lines 55-56 (grid)</td></tr>
</table>

<h3>SFA2 Parameters (sfa2.for) — Single Trajectory</h3>
<p>Uses the same input_sfa.dat as SFA1 (omega, field, ip), plus two
additional parameters for the selected trajectory endpoint.</p>

<table>
<tr><th>Parameter</th><th>Fortran var</th><th>Unit</th><th>Default</th><th>Description</th><th>Where in code</th></tr>
<tr><td><b>pz</b></td><td><code>pz</code></td><td>a.u.</td><td>-0.76</td>
    <td>Final momentum along laser polarization axis.
    Selects which point in the SFA momentum map to trace the
    classical trajectory for. Choose a point from the SFA map.</td>
    <td class="code">sfa2.for line 44 (read),<br>line 57 (traj calc)</td></tr>
<tr><td><b>pr</b></td><td><code>pr</code></td><td>a.u.</td><td>0.10</td>
    <td>Final momentum perpendicular to laser axis.
    Together with pz, determines the saddle-point(s) and
    the two classical trajectories (short + long).</td>
    <td class="code">sfa2.for line 45 (read),<br>line 56 (traj calc)</td></tr>
</table>

<!-- ════════════════════════════════════════════════════════ -->
<h2>What Each Plot Shows</h2>

<h3>Laser Field tab</h3>
<table>
<tr><th>Panel</th><th>Content</th><th>Data source</th></tr>
<tr><td>Top: E(t)</td>
    <td>The laser electric field as a function of time. Shows the sin^2
    envelope modulating the carrier oscillation. The field is zero outside
    the pulse window [delay, delay + T_pulse].</td>
    <td><code>laser.dat</code> (col 1: time, col 2: E)</td></tr>
<tr><td>Bottom: |E(t)|</td>
    <td>Envelope of the field. Shows pulse shape and duration.</td>
    <td>Computed from laser.dat</td></tr>
</table>

<h3>TDSE tab — 4 sub-tabs</h3>
<table>
<tr><th>Sub-tab</th><th>What you see</th><th>What to look for</th><th>Data source</th></tr>
<tr><td><b>Wavefunction</b></td>
    <td>Top: 2D heatmap of |psi(x,t)|^2 — time on vertical axis,
    position x on horizontal. Use the step slider to select a time slice.<br>
    Bottom: 1D density |psi(x)|^2 at the selected step, with the soft-core
    potential V(x) overlaid (orange dashed).</td>
    <td>Watch the electron density leak away from the atom during the pulse.
    Wavepackets propagate outward and are absorbed by the CAP.
    The red dashed line on the heatmap shows your current step.</td>
    <td><code>wavefunction.dat</code></td></tr>
<tr><td><b>Energy &amp; Norm</b></td>
    <td>Top: Energy E(t) split into relaxation phase (blue, left) and
    real-time propagation (cyan, right).<br>
    Bottom: Norm N(t) and ionization probability P_ion = 1 - N(t).</td>
    <td>Relaxation: E should converge to ground state E0 ~ -0.67 a.u.<br>
    Propagation: AC Stark shift lifts energy during pulse.<br>
    Norm drops = ionization is happening.</td>
    <td><code>energy.dat</code></td></tr>
<tr><td><b>Spectrum</b></td>
    <td>Photoelectron momentum spectrum |psi_tilde(p)|^2 via FFT of the
    wavefunction at the selected step. Cutoff markers at sqrt(4Up)
    and sqrt(20Up).</td>
    <td>ATI peaks: equally spaced peaks separated by omega.<br>
    Direct ATI cutoff at 2Up. Rescattering plateau extends to 10Up.
    Compare this with the SFA momentum map!</td>
    <td><code>wavefunction.dat</code> (FFT)</td></tr>
<tr><td><b>Advanced</b></td>
    <td>Four diagnostic panels:<br>
    TL: dipole &lt;x&gt;(t) — electron position oscillation<br>
    TR: soft-core potential V(x) shape<br>
    BL: norm N(t) + ionization rate -dN/dt<br>
    BR: wavepacket width Delta_x(t)</td>
    <td>&lt;x&gt; oscillates at omega during pulse; drifts after ionization.<br>
    -dN/dt peaks at field maxima (tunnel ionization is step-like).<br>
    Delta_x grows as ionized wavepacket spreads.</td>
    <td><code>wavefunction.dat</code></td></tr>
</table>

<h3>SFA Map tab</h3>
<table>
<tr><th>Panel</th><th>Content</th><th>Data source</th></tr>
<tr><td>Left: 2D map</td>
    <td>Photoelectron momentum distribution |M(pz, pr)|^2 from the SFA
    saddle-point calculation. Horizontal = pz (laser axis),
    vertical = pr (perpendicular). Dashed circles show ATI cutoffs:
    cyan = 2Up (direct), magenta = 10Up (rescattering plateau).</td>
    <td><code>pic.dat</code></td></tr>
<tr><td>Right: on-axis</td>
    <td>On-axis spectrum: |M(pz, pr=0)|^2 vs pz. This is the slice
    through the 2D map at pr = 0. Shows ATI ring structure as peaks.</td>
    <td><code>central.dat</code></td></tr>
</table>

<h3>Trajectories tab — 4 sub-tabs</h3>
<table>
<tr><th>Sub-tab</th><th>What you see</th><th>What to look for</th></tr>
<tr><td><b>Position &amp; Momentum</b></td>
    <td>Four panels: z(t), x(t), pz(t), px(t) — the basic trajectory data.
    Short trajectory (cyan) and long trajectory (orange).</td>
    <td>The short trajectory returns quickly to z=0 (recollision). The long
    trajectory takes a longer path through the continuum. pz oscillates
    with the laser field; final values match the (pz, pr) you selected.</td></tr>
<tr><td><b>Phase Space</b></td>
    <td>Left: z vs pz (laser-axis phase space). Right: x vs px (transverse).
    Lines colored by time: blue = early, warm = late. White circle = start,
    red square = end.</td>
    <td>The short trajectory traces a compact loop in z-pz space. The long
    trajectory spirals wider. The shape reveals how the electron accelerates,
    reverses, and returns to the ion.</td></tr>
<tr><td><b>3D Trajectory</b></td>
    <td>3D plot: z (laser axis), x (perpendicular), t (time). Lines colored
    by instantaneous kinetic energy. Red dotted line = ion position (z=0, x=0).
    Rotatable with mouse.</td>
    <td>The helical structure shows how the electron moves in real space over
    time. High-energy regions (bright colors) correspond to the electron
    being far from the ion and moving fast. The shape difference between
    short and long trajectories is immediately visible.</td></tr>
<tr><td><b>Energy &amp; Diagnostics</b></td>
    <td>TL: Kinetic energy Ek(t) with 2Up, 10Up, 3.17Up cutoff markers.<br>
    TR: Distance from ion |r(t)|.<br>
    BL: Accumulated semiclassical action S(t) = integral(Ek + Ip)dt.<br>
    BR: Momentum hodograph (pz vs px parametric plot).</td>
    <td>Ek peaks at the moment of recollision. Maximum Ek determines the
    cutoff energy. The action S determines quantum interference: when S
    differs significantly between short and long trajectories, their
    contributions interfere differently. The hodograph shows the full
    momentum-space path.</td></tr>
</table>

<h3>Comparison tab</h3>
<p>Overlays the TDSE momentum spectrum and SFA on-axis spectrum on the same
plot for direct comparison between the exact (TDSE) and approximate (SFA)
results. Both are normalized to peak = 1. This is the key result: does the
SFA reproduce the TDSE spectrum?</p>

<!-- ════════════════════════════════════════════════════════ -->
<h2>Physics: Strong-Field Regime</h2>

<h3>Keldysh parameter</h3>
<p>The Keldysh parameter distinguishes ionization regimes:
<span class="eq">gamma = sqrt(Ip / (2*Up))</span>
gamma &lt; 1: tunnelling ionization &nbsp;|&nbsp; gamma &gt; 1: multiphoton ionization</p>

<h3>Ponderomotive energy</h3>
<p>Cycle-averaged kinetic energy of a free electron in the laser field:
<span class="eq">Up = E0^2 / (4*omega^2)  [atomic units]</span>
In SI: Up [eV] = 9.33e-14 * I [W/cm^2] * lambda^2 [um]</p>

<h3>ATI energy cutoffs</h3>
<table>
<tr><th>Feature</th><th>Kinetic energy</th><th>Momentum (p = sqrt(2*Ekin))</th></tr>
<tr><td>Direct electrons (no rescattering)</td><td>0 to 2Up</td><td>0 to sqrt(4Up)</td></tr>
<tr><td>Rescattered plateau cutoff</td><td>0 to 10Up</td><td>0 to sqrt(20Up)</td></tr>
<tr><td>HHG / recollision cutoff</td><td>Ip + 3.17*Up</td><td>sqrt(2*(Ip + 3.17*Up))</td></tr>
</table>

<h3>TDSE: Crank-Nicolson method</h3>
<p>Propagates psi(x,t) on a 1D grid using the <b>Crank-Nicolson</b> scheme.
CN is implicit, unconditionally stable, and norm-conserving.
At each step it solves a tridiagonal system (Thomas algorithm). Two phases:</p>
<ul>
<li><b>Imaginary-time relaxation</b>: t replaced by -i*tau. The Schrodinger equation becomes
    a diffusion equation. Excited states decay faster, so psi converges to the ground state
    after <code>irelax</code> steps.</li>
<li><b>Real-time propagation</b>: laser couples via V_laser = E(t)*x (length gauge).
    Norm decreases as ionized electrons are absorbed by the CAP — this norm loss IS the
    ionization signal.</li>
</ul>

<h3>Soft-core Coulomb potential</h3>
<p><span class="eq">V(x) = -1 / sqrt(x^2 + asoft)    [in tdse1d.for, line 39]</span>
Regularises the 1/r singularity for the 1D grid.</p>

<h3>Laser pulse (sin^2 envelope)</h3>
<p><span class="eq">E(t) = E0 * sin^2(omega*t / (2*ncycles)) * cos(omega*t)</span>
for delay &lt;= t &lt;= delay + 2*ncycles*pi/omega.  Zero outside this window.</p>

<h3>SFA: Strong-Field Approximation</h3>
<p>The electron tunnels out at a complex saddle-point time t_s:
<span class="eq">[p + A(t_s)]^2 / 2 + Ip = 0</span>
The ionization amplitude sums over all saddle points:
<span class="eq">M(p) = sum_s  b(t_s) * exp(i*S(t_s))</span>
where S is the classical action and b is the tunnelling prefactor.
The spectrum is |M(p)|^2.</p>

<!-- ════════════════════════════════════════════════════════ -->
<h2>Output Files</h2>

<h3>TDSE output</h3>
<table>
<tr><th>File</th><th>Structure</th><th>Contents</th></tr>
<tr><td><code>energy.dat</code></td><td>2 columns: step, E(step)</td>
    <td>Energy expectation value. First irelax rows = relaxation.
    Remaining = real-time propagation.</td></tr>
<tr><td><code>wavefunction.dat</code></td>
    <td>Matrix: rows = snapshots (every 100 steps), cols = |psi(x)|^2 sampled every 4th grid point</td>
    <td>Full time-evolution data (~22 MB). 4096 columns for NSIZE=8192.</td></tr>
<tr><td><code>laser.dat</code></td><td>2 columns: t, E(t)</td>
    <td>Electric field vs time for the full propagation.</td></tr>
</table>

<h3>SFA output</h3>
<table>
<tr><th>File</th><th>Structure</th><th>Contents</th></tr>
<tr><td><code>pic.dat</code></td><td>2D matrix (pz rows, pr cols)</td>
    <td>|M(pz, pr)|^2 — the photoelectron momentum distribution.</td></tr>
<tr><td><code>central.dat</code></td><td>2 columns: pz, yield</td>
    <td>On-axis spectrum at pr = 0.</td></tr>
<tr><td><code>trajectory1.dat</code></td><td>5 columns: t, z, x, pz, px</td>
    <td>Short classical trajectory (first saddle-point).</td></tr>
<tr><td><code>trajectory2.dat</code></td><td>5 columns: t, z, x, pz, px</td>
    <td>Long classical trajectory (second saddle-point).</td></tr>
</table>

<!-- ════════════════════════════════════════════════════════ -->
<h2>Run History (output/runs/)</h2>
<p>Every simulation run is automatically saved to:</p>
<div class="box"><code>output/runs/{type}_{YYYY-MM-DD}_{HH-MM-SS}/</code></div>
<p>Each folder contains all .dat output files plus <code>params.json</code> — a snapshot
of all parameter values used. Click <b>Load Run...</b> in the sidebar to
browse and load any saved run.</p>

<h2>Atomic Units Quick Reference</h2>
<table>
<tr><th>Quantity</th><th>Symbol</th><th>SI value</th></tr>
<tr><td>Bohr radius</td><td>a0</td><td>5.29e-11 m (0.529 A)</td></tr>
<tr><td>Hartree energy</td><td>Eh</td><td>27.211 eV</td></tr>
<tr><td>Time unit</td><td>t_au</td><td>24.19 attoseconds</td></tr>
<tr><td>Electric field</td><td>F_au</td><td>5.14e11 V/m (5.14e9 V/cm)</td></tr>
<tr><td>Intensity unit</td><td>I_au</td><td>3.51e16 W/cm^2</td></tr>
<tr><td>800 nm laser</td><td>omega</td><td>0.057 a.u. (1.55 eV photon)</td></tr>
</table>

<div class="warn">The TDSE propagation can take several minutes for large iloopmax.
The SFA momentum map can be slow for large grid ranges (ii1 to ii2).
Start with default parameters and small grids first.</div>
"""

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
    app.setApplicationName("WG3 Strong-Field")
    app.setStyleSheet(OCEAN_QSS)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
