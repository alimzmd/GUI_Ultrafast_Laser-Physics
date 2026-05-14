# -*- coding: utf-8 -*-
"""
H2+ Wavepacket GUI — WG4
=========================
Run:  py -3 h2new_gui.py   (from WG4/ folder)
"""

import sys, os, subprocess, traceback, time, shutil, datetime
import numpy as np

_WG4_DIR    = os.path.dirname(os.path.abspath(__file__))
G77_PATH    = r"C:\msys64\mingw64\bin\gfortran.exe"
EXE         = os.path.join(_WG4_DIR, 'h2new.exe')
INPUT_DAT   = os.path.join(_WG4_DIR, 'input.dat')
REF_DIR     = os.path.join(_WG4_DIR, 'ref')
RUNS_DIR    = os.path.join(_WG4_DIR, 'runs')
OUTPUT_DIR  = os.path.join(_WG4_DIR, 'output')   # all run output lands here
os.makedirs(OUTPUT_DIR, exist_ok=True)
NFT         = 400

# Source file profiles
_PROFILES = [
    {'label': 'Fast  (N=2048)',  'file': 'h2new.for',       'nsize1': 2048, 'dx': 0.100, 'exe': 'h2new_2048.exe'},
    {'label': 'Medium (N=4096)', 'file': 'h2new_4096.for',  'nsize1': 4096, 'dx': 0.050, 'exe': 'h2new_4096.exe'},
    {'label': 'Full  (N=8192)',  'file': 'h2new_8192.for',  'nsize1': 8192, 'dx': 0.025, 'exe': 'h2new_8192.exe'},
]

# Output .dat files produced by the Fortran code
_OUTPUT_DATS = [
    'potentials.dat', 'relaxation.dat', 'vibrational_states.dat',
    'wavefunction-start.dat', 'laserfield.dat',
    'psigmom_final.dat', 'psiumom_final.dat', 'psigmom_matrix.dat', 'psiumom_matrix.dat',
    'sumtot.dat', 'asymmetry.dat', 'psigfour.dat', 'psigfourft.dat', 'sumft.dat',
]

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QDoubleSpinBox, QSpinBox, QPushButton,
    QGroupBox, QSplitter, QTextEdit, QScrollArea, QSizePolicy,
    QComboBox, QFormLayout, QProgressBar, QFrame, QSlider,
)
from PyQt6.QtCore  import Qt, QThread, QTimer, pyqtSignal
from PyQt6.QtGui   import QFont, QTextCursor, QPixmap

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar
import matplotlib.pyplot as plt

# ══════════════════════════════════════════════════════════════
#  Theme
# ══════════════════════════════════════════════════════════════
OCEAN_QSS = """
QMainWindow, QWidget { background:#1a2332; color:#c8d8e8;
                        font-family:"Segoe UI","Arial"; font-size:13px; }

/* ── Main tab bar (Options) ── */
QTabWidget#main_tabs::pane    { border:1px solid #2e4a6a; background:#1e2d40; border-radius:4px; }
QTabWidget#main_tabs > QTabBar::tab {
    background:#162030; color:#7090b0; padding:11px 28px;
    border:1px solid #2e4a6a; border-bottom:none;
    border-radius:4px 4px 0 0; margin-right:3px;
    font-weight:bold; font-size:13px; }
QTabWidget#main_tabs > QTabBar::tab:selected  { background:#1e2d40; color:#64c8ff; border-bottom:2px solid #64c8ff; }
QTabWidget#main_tabs > QTabBar::tab:hover:!selected { background:#1e3050; color:#90b8d8; }

/* ── Sub tab bar (inside option tabs) ── */
QTabWidget::pane              { border:1px solid #2e4a6a; background:#1e2d40; border-radius:4px; }
QTabBar::tab                  { background:#162030; color:#7090b0; padding:6px 16px;
                                 border:1px solid #2e4a6a; border-bottom:none;
                                 border-radius:4px 4px 0 0; margin-right:2px;
                                 font-weight:bold; font-size:11px; }
QTabBar::tab:selected         { background:#1e2d40; color:#64c8ff; border-bottom:2px solid #64c8ff; }
QTabBar::tab:hover:!selected  { background:#1e3050; color:#90b8d8; }

QGroupBox { border:1px solid #2e4a6a; border-radius:6px; margin-top:10px;
             padding:8px 6px 6px 6px; color:#64c8ff; font-weight:bold; }
QGroupBox::title { subcontrol-origin:margin; subcontrol-position:top left;
                    left:10px; top:-2px; padding:0 6px; color:#64c8ff; }
QLabel           { color:#c8d8e8; }
QDoubleSpinBox, QSpinBox { background:#162030; color:#c8d8e8; border:1px solid #2e4a6a;
                            border-radius:4px; padding:3px 5px; font-size:12px; }
QDoubleSpinBox:focus, QSpinBox:focus { border:1px solid #64c8ff; }
QPushButton      { background:#1e3a5a; color:#c8d8e8; border:1px solid #2e5a8a;
                    border-radius:5px; padding:6px 14px; font-weight:bold; }
QPushButton:hover { background:#2a4a70; border-color:#64c8ff; color:#fff; }
QPushButton:pressed { background:#1a2a40; }
QPushButton#run_btn  { background:#0a4a2a; border-color:#00c864; color:#00ff88;
                        font-size:12px; padding:7px 16px; }
QPushButton#run_btn:hover  { background:#0a5a30; color:#fff; }
QPushButton#stop_btn { background:#2a1a1a; border-color:#6a3030; color:#c86060; }
QPushButton#stop_btn:hover { background:#3a2020; color:#ff8080; }
QSlider::groove:horizontal { height:4px; background:#2e4a6a; border-radius:2px; }
QSlider::handle:horizontal { background:#64c8ff; border:none; width:12px; height:12px;
                              margin:-4px 0; border-radius:6px; }
QSlider::sub-page:horizontal { background:#3a7a9a; border-radius:2px; }
QTextEdit  { background:#111c28; color:#c8d8e8; border:1px solid #2e4a6a; border-radius:4px; }
QProgressBar { border:1px solid #2e4a6a; border-radius:4px; background:#111c28;
                text-align:center; color:#c8d8e8; height:20px; }
QProgressBar::chunk { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 #1a6a9a, stop:1 #64c8ff); border-radius:3px; }
QScrollBar:vertical { background:#1a2332; width:10px; border-radius:5px; }
QScrollBar::handle:vertical { background:#2e4a6a; border-radius:5px; min-height:20px; }
QScrollBar::handle:vertical:hover { background:#64c8ff; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QSplitter::handle { background:#2e4a6a; }
QComboBox { background:#162030; color:#c8d8e8; border:1px solid #2e4a6a;
             border-radius:4px; padding:3px 6px; }
QComboBox QAbstractItemView { background:#1a2332; color:#c8d8e8;
                               selection-background-color:#2e5a8a; border:1px solid #2e4a6a; }
QFrame#divider { background:#2e4a6a; max-height:1px; }

/* ── Parameter Preview Box ── */
QLabel#param_preview {
    border: 1px solid #7050a0; border-radius: 6px; background: #161c28;
    padding: 8px 12px; font-size: 12px;
}
"""

plt.rcParams.update({
    'figure.facecolor': '#1e2d40', 'axes.facecolor': '#111c28',
    'axes.edgecolor': '#2e4a6a', 'axes.labelcolor': '#c8d8e8',
    'axes.titlecolor': '#64c8ff', 'axes.grid': True,
    'grid.color': '#2e4a6a', 'grid.linewidth': 0.5,
    'xtick.color': '#7090b0', 'ytick.color': '#7090b0',
    'text.color': '#c8d8e8', 'legend.facecolor': '#1a2332',
    'legend.edgecolor': '#2e4a6a', 'legend.labelcolor': '#c8d8e8',
    'lines.linewidth': 1.4,
})

# ══════════════════════════════════════════════════════════════
#  Helpers
# ══════════════════════════════════════════════════════════════
import re
# Fix Fortran exponent: 0.123-100 → 0.123E-100
_FORT_EXP = re.compile(r'(\d)([+-]\d{2,})')

_ACTIVE_DATA_DIR = [_WG4_DIR]   # mutable box so plots can be redirected

def _dat(name):
    return os.path.join(_ACTIVE_DATA_DIR[0], name)

def _load(path, max_rows=None):
    """Load Fortran-formatted data file."""
    if not os.path.exists(path):
        return None
    try:
        rows = []
        with open(path, 'r') as f:
            for i, line in enumerate(f):
                if max_rows is not None and i >= max_rows:
                    break
                s = line.strip()
                if not s:
                    continue
                # Fix missing E in exponent
                s = _FORT_EXP.sub(r'\1E\2', s)
                parts = s.split()
                if not parts:
                    continue
                try:
                    vals = np.array(parts, dtype=np.float64)
                except ValueError:
                    continue
                rows.append(vals)
        if not rows:
            return None
        ncols = len(rows[0])
        if all(len(r) == ncols for r in rows):
            return np.array(rows, dtype=np.float64)
        maxc = max(len(r) for r in rows)
        arr = np.full((len(rows), maxc), np.nan)
        for i, r in enumerate(rows):
            arr[i, :len(r)] = r
        return arr
    except Exception:
        return None

def _read_active_parameters():
    """Reads input.dat from _ACTIVE_DATA_DIR[0] and returns a formatted string and summary dict."""
    path = _dat('input.dat')
    if not os.path.exists(path):
        return "No input.dat found for this run.", {}

    lines = []
    try:
        with open(path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
    except Exception:
        return "Error reading input.dat", {}

    if len(lines) < 16:
        return f"Invalid or incomplete input.dat (found {len(lines)} lines).", {}

    keys = [
        "Option", "dt (a.u.)", "dx (a.u.)", "Base Field F (a.u.)",
        "Omega w (a.u.)", "CEP Phi (rad)", "Cycles", "Delay (a.u.)",
        "nrelax", "nprop", "nfields (Opt1)", "ndelays (Opt2)",
        "ncep (Opt3)", "dtdelay (Opt2)", "ivselect (v)", "iprint"
    ]

    pdict = {}
    for k, v in zip(keys, lines):
        pdict[k] = v

    # Format the full text representation
    lines_fmt = []
    lines_fmt.append("===== RUN PARAMETERS =====")
    for k, v in pdict.items():
        lines_fmt.append(f"{k:<22}: {v}")
    
    # Calculate some derived values
    try:
        dt = float(pdict.get("dt (a.u.)", 0))
        nprop = int(pdict.get("nprop", 0))
        lines_fmt.append("-" * 26)
        lines_fmt.append(f"{'Total Prop Time':<22}: {dt * nprop:.1f} a.u.")
    except:
        pass

    full_text = "\n".join(lines_fmt)
    return full_text, pdict

# ══════════════════════════════════════════════════════════════
#  Fortran worker
# ══════════════════════════════════════════════════════════════
class FortranWorker(QThread):
    log_line        = pyqtSignal(str)
    progress_update = pyqtSignal(str, int, int)
    finished        = pyqtSignal(bool, str)

    def __init__(self, input_txt, nrelax, nprop, nvar, ivselect, source_path=None, precompiled_exe=None):
        super().__init__()
        self.input_txt   = input_txt
        self.nrelax      = nrelax
        self.nprop       = nprop
        self.nvar        = nvar
        self.ivselect    = ivselect
        self.source_path = source_path or os.path.join(_WG4_DIR, 'h2new.for')
        self.precompiled_exe = precompiled_exe or 'h2new_2048.exe'

    def run(self):
        try:
            # Write input.dat into output/ so the Fortran exe finds it as cwd
            out_input = os.path.join(OUTPUT_DIR, 'input.dat')
            with open(out_input, 'w') as f:
                f.write(self.input_txt)

            # Kill any lingering h2new.exe before recompiling (Windows file lock)
            subprocess.run(['taskkill', '/F', '/IM', 'h2new.exe'],
                           capture_output=True)

            self.log_line.emit(f"[gfortran] Compiling {os.path.basename(self.source_path)} ...")
            
            # Inject compiler directory into PATH so it finds its DLLs
            my_env = os.environ.copy()
            compiler_dir = os.path.dirname(G77_PATH)
            my_env["PATH"] = compiler_dir + os.pathsep + my_env.get("PATH", "")
            
            # Try to compile; if gfortran not found, use pre-compiled exe
            if os.path.isfile(G77_PATH):
                proc = subprocess.run([G77_PATH, '-static', self.source_path, '-o', EXE],
                                      capture_output=True, text=True, cwd=_WG4_DIR, env=my_env)
                if proc.stdout.strip(): self.log_line.emit(proc.stdout.strip())
                if proc.stderr.strip(): self.log_line.emit("[stderr] " + proc.stderr.strip())
                if proc.returncode != 0:
                    self.finished.emit(False, "Compilation failed."); return
            else:
                # Use pre-compiled exe
                precompiled = os.path.join(_WG4_DIR, self.precompiled_exe)
                if os.path.isfile(precompiled):
                    shutil.copy2(precompiled, EXE)
                    self.log_line.emit(f"[info] gfortran not found — using pre-compiled {self.precompiled_exe}")
                else:
                    self.finished.emit(False, f"gfortran not found and pre-compiled {self.precompiled_exe} missing."); return

            self.log_line.emit(f"[run] Output → {OUTPUT_DIR}")
            total_relax = self.nrelax * (self.ivselect + 1)
            total_prop  = self.nvar   * self.nprop
            grand_total = max(total_relax + total_prop, 1)

            phase        = 'relaxation'
            relax_blocks = 0
            ivar_done    = 0
            prev_step    = -1

            proc2 = subprocess.Popen([EXE], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT,
                                     text=True, cwd=OUTPUT_DIR, env=my_env)
            for raw in proc2.stdout:
                line = raw.rstrip()
                self.log_line.emit(line)
                s = line.strip()
                if 'start propagation' in s.lower():
                    phase = 'propagation'; relax_blocks = self.ivselect + 1
                    prev_step = -1
                    self.progress_update.emit(phase, total_relax, grand_total)
                    continue
                try:
                    step = int(s)
                except ValueError:
                    continue
                if step < prev_step:
                    if phase == 'relaxation': relax_blocks += 1
                    else: ivar_done += 1
                prev_step = step
                if phase == 'relaxation':
                    gs = relax_blocks * self.nrelax + step
                else:
                    gs = total_relax + ivar_done * self.nprop + step
                self.progress_update.emit(phase, min(gs, grand_total), grand_total)

            proc2.wait()
            ok = proc2.returncode == 0
            self.progress_update.emit('done', grand_total, grand_total)
            self.finished.emit(ok, "Finished." if ok else f"Exited {proc2.returncode}")
        except Exception:
            self.finished.emit(False, traceback.format_exc())

# ══════════════════════════════════════════════════════════════
#  Canvas
# ══════════════════════════════════════════════════════════════
class Canvas(FigureCanvas):
    def __init__(self, nrows=1, ncols=1, figsize=(10, 5)):
        self.fig = plt.figure(figsize=figsize, tight_layout=True)
        self._nrows = nrows; self._ncols = ncols
        super().__init__(self.fig)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def fresh_axes(self):
        self.fig.clf()
        return [self.fig.add_subplot(self._nrows, self._ncols, i+1)
                for i in range(self._nrows * self._ncols)]

def _wrap(canvas, parent):
    w = QWidget()
    v = QVBoxLayout(w)
    v.setContentsMargins(2, 2, 2, 2)
    v.addWidget(NavToolbar(canvas, parent))
    v.addWidget(canvas)
    return w

# ══════════════════════════════════════════════════════════════
#  _SBRow  — compact sidebar row: label + spinbox + slider
#  (same pattern as WG3 ParamRow)
# ══════════════════════════════════════════════════════════════
class _SBRow(QWidget):
    def __init__(self, label, spin, parent=None):
        super().__init__(parent)
        self._spin = spin
        self._busy = False
        h = QHBoxLayout(self)
        h.setContentsMargins(4, 0, 4, 0)
        h.setSpacing(4)
        lbl = QLabel(label)
        lbl.setFixedWidth(60)
        lbl.setStyleSheet("color:#a0c8e8; font-size:11px;")
        lbl.setToolTip(spin.toolTip())
        spin.setToolTip("")
        h.addWidget(lbl)
        spin.setFixedWidth(90)
        spin.setStyleSheet("font-size:11px;")
        h.addWidget(spin)
        self._sl = QSlider(Qt.Orientation.Horizontal)
        self._sl.setRange(0, 1000)
        h.addWidget(self._sl, stretch=1)
        self.setMinimumHeight(30)
        self._sync_sl()
        spin.valueChanged.connect(self._on_spin)
        self._sl.valueChanged.connect(self._on_sl)

    def _v_to_pos(self, v):
        lo = float(self._spin.minimum())
        hi = float(self._spin.maximum())
        if hi == lo: return 0
        return int(round((float(v) - lo) / (hi - lo) * 1000))

    def _pos_to_v(self, p):
        lo = float(self._spin.minimum())
        hi = float(self._spin.maximum())
        return lo + p / 1000.0 * (hi - lo)

    def _sync_sl(self):
        self._busy = True
        self._sl.setValue(self._v_to_pos(self._spin.value()))
        self._busy = False

    def _on_spin(self, v):
        if self._busy: return
        self._busy = True
        self._sl.setValue(self._v_to_pos(v))
        self._busy = False

    def _on_sl(self, p):
        if self._busy: return
        v = self._pos_to_v(p)
        self._busy = True
        if isinstance(self._spin, QSpinBox):
            self._spin.setValue(int(round(v)))
        else:
            self._spin.setValue(v)
        self._busy = False


# ══════════════════════════════════════════════════════════════
#  Main window
# ══════════════════════════════════════════════════════════════
class H2GUI(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("H2+ Wavepacket — WG4")
        self.resize(1500, 960)
        self._worker = None
        self._current_opt = 1
        self._build_ui()
        self.setStyleSheet(OCEAN_QSS)

    # ── Build ─────────────────────────────────────────────────
    def _build_ui(self):
        c = QWidget(); self.setCentralWidget(c)
        root = QHBoxLayout(c)
        root.setContentsMargins(4, 4, 4, 4)
        spl = QSplitter(Qt.Orientation.Horizontal)
        spl.addWidget(self._make_sidebar())
        spl.addWidget(self._make_main())
        spl.setSizes([330, 1170])
        root.addWidget(spl)

    # ── Sidebar  (compact, WG3 style) ─────────────────────────
    def _make_sidebar(self):
        outer = QWidget()
        outer.setFixedWidth(330)
        v = QVBoxLayout(outer)
        v.setSpacing(2)
        v.setContentsMargins(6, 4, 6, 4)

        def _sec(txt, color='#64c8ff'):
            lbl = QLabel(txt)
            lbl.setStyleSheet(
                f"color:{color}; font-weight:bold; font-size:11px;"
                " border-bottom:1px solid #2e4a6a; padding:2px 0 2px 2px; margin-top:5px;")
            return lbl

        def _row(label, widget):
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(4, 0, 4, 0)
            h.setSpacing(4)
            lbl = QLabel(label)
            lbl.setFixedWidth(60)
            lbl.setStyleSheet("color:#a0c8e8; font-size:11px;")
            h.addWidget(lbl)
            widget.setFixedHeight(24)
            h.addWidget(widget, stretch=1)
            return w

        # Title
        title = QLabel("H2+  Wavepacket  —  WG4")
        title.setStyleSheet(
            "color:#64c8ff; font-size:12px; font-weight:bold;"
            " background:#111c28; border-radius:4px; padding:6px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(title)

        # ── Source
        v.addWidget(_sec("Source  (Grid Size)"))
        self._src_combo = QComboBox()
        for p in _PROFILES:
            self._src_combo.addItem(p['label'])
        self._src_combo.setToolTip(
            "Select the Fortran source file to compile and run.\n"
            "Fast  (N=2048):   dx=0.100 a.u., span=204 a.u.  — quick, ~1 min\n"
            "Medium (N=4096):  dx=0.050 a.u., span=205 a.u.  — balanced, ~3 min\n"
            "Full  (N=8192):   dx=0.025 a.u., span=205 a.u.  — high res, ~10 min\n"
            "Larger N gives sharper momentum peaks and better convergence.\n"
            "dx is updated automatically when you switch profile.")
        self._src_combo.currentIndexChanged.connect(self._on_profile_changed)
        v.addWidget(_row("Grid:", self._src_combo))
        self._profile_idx = 0
        self._src_lbl = QLabel(f"{_PROFILES[0]['file']}  •  N={_PROFILES[0]['nsize1']}")
        self._src_lbl.setStyleSheet("color:#7090b0; font-size:10px; padding-left:66px;")
        v.addWidget(self._src_lbl)

        # ── Grid
        v.addWidget(_sec("Grid"))
        self._dt = self._ds(0.20, 0.001, 2.0, 3, "a.u.")
        self._dt.setToolTip(
            "Time step (atomic units).\n"
            "Controls how finely time is sliced during propagation.\n"
            "Smaller = more accurate, but slower.\n"
            "Typical range: 0.05 – 0.20 a.u.\n"
            "Must satisfy stability: dt / (2 * mu * dx²) << 1.")
        self._dx = self._ds(_PROFILES[0]['dx'], 0.001, 1.0, 4, "a.u.")
        self._dx.setToolTip(
            "Spatial grid step (atomic units).\n"
            "Spacing between adjacent grid points in internuclear distance R.\n"
            "Grid span = N × dx  (e.g. 2048 × 0.100 = 204.8 a.u.).\n"
            "Set automatically when you change the Source profile.\n"
            "Smaller dx = sharper momentum peaks, but requires larger N.")
        v.addWidget(_SBRow("dt:", self._dt))
        v.addWidget(_SBRow("dx:", self._dx))

        # ── Laser Pulse
        v.addWidget(_sec("Laser Pulse"))
        self._field  = self._ds(0.005,  0.0001, 0.5,   4, "a.u.")
        self._field.setToolTip(
            "Peak electric field amplitude (atomic units).\n"
            "For Option 1 (field scan): this is the base field.\n"
            "  Run k uses F = field × k  (k = 1 … nfields).\n"
            "Conversion: 1 a.u. = 5.14 × 10¹¹ V/m.\n"
            "Typical range: 0.005 – 0.05 a.u. for perturbative dissociation.")
        self._om     = self._ds(0.10,   0.001,  2.0,   4, "a.u.")
        self._om.setToolTip(
            "Laser angular frequency (atomic units).\n"
            "Photon energy = omega (a.u.) × 27.2 eV.\n"
            "omega = 0.1 a.u. → photon energy ≈ 2.72 eV.\n"
            "Sets the spacing between N-photon dissociation peaks:\n"
            "  KER_peak(N) = KER_threshold + N × omega.")
        self._phi    = self._ds(0.00,   0.0,    6.30,  4, "rad")
        self._phi.setToolTip(
            "Carrier-envelope phase (CEP) in radians.\n"
            "Shifts the electric field oscillation relative to the envelope.\n"
            "phi = 0 → sine-like pulse.  phi = pi/2 → cosine-like pulse.\n"
            "Used directly in Option 3 (CEP scan).")
        self._cycles = self._ds(20.0,   1.0,    500.0, 1, "")
        self._cycles.setToolTip(
            "Number of optical cycles in the pulse.\n"
            "Total pulse duration = cycles × (2π / omega) a.u.\n"
            "  20 cycles, omega=0.1 → duration ≈ 1257 a.u. ≈ 30 fs.\n"
            "nprop must be large enough that the pulse ends before\n"
            "the simulation stops (nprop × dt > delay + duration).")
        self._delay  = self._ds(3000.0, 0.0, 500000.0, 0, "a.u.")
        self._delay.setToolTip(
            "Time delay before the laser pulse starts (atomic units).\n"
            "The pulse envelope is centered at t = delay.\n"
            "3000 a.u. ≈ 73 fs pre-delay.\n"
            "Make sure: nprop × dt >> delay + pulse_duration.")
        v.addWidget(_SBRow("field:", self._field))
        v.addWidget(_SBRow("omega:", self._om))
        v.addWidget(_SBRow("phi:", self._phi))
        v.addWidget(_SBRow("cycles:", self._cycles))
        v.addWidget(_SBRow("delay:", self._delay))

        # ── Propagation
        v.addWidget(_sec("Propagation"))
        self._nrelax = self._is(2500,  100, 100000)
        self._nrelax.setToolTip(
            "Number of imaginary-time relaxation steps.\n"
            "Used to find the ground vibrational state before the pulse.\n"
            "Each step damps excited components: psi → exp(-H dt) psi.\n"
            "2500 steps is usually sufficient for v=0 convergence.\n"
            "Increase if the relaxation energy curve has not flattened.")
        self._nprop  = self._is(35000, 1000, 500000)
        self._nprop.setToolTip(
            "Number of real-time propagation steps.\n"
            "Total propagation time = nprop × dt (atomic units).\n"
            "  35000 × 0.2 = 7000 a.u. total.\n"
            "Must be long enough to cover the full laser pulse:\n"
            "  nprop × dt > delay + cycles × (2π / omega).\n"
            "For omega=0.1, 20 cycles, delay=3000: need ~9300 a.u. total\n"
            "  → nprop ≈ 46500 at dt=0.2. Use 50000 for safety.")
        v.addWidget(_SBRow("nrelax:", self._nrelax))
        v.addWidget(_SBRow("nprop:", self._nprop))

        # ── Output
        v.addWidget(_sec("Output"))
        self._iprint = QComboBox()
        self._iprint.addItems([
            "Quick  —  final spectra only",
            "Full   —  + wavefunction snapshots",
        ])
        self._iprint.setCurrentIndex(1)
        self._iprint.setToolTip(
            "Quick:  writes only the final momentum distributions.\n"
            "  Faster run, small files (~KB). Momentum Distributions tab works.\n"
            "\n"
            "Full:  also saves the wavefunction at every 100 time steps.\n"
            "  Enables Real-space Evolution and Momentum Evolution p(t) tabs.\n"
            "  Warning: output files can be 50–200 MB for N=8192.\n"
            "  Use Full when you want to see HOW the peaks build up over time.")
        self._cmap_line = QComboBox()
        self._cmap_line.addItems(["tab10", "orange (WG1)", "tab20", "plasma", "viridis", "cool"])
        self._cmap_2d = QComboBox()
        self._cmap_2d.addItems(["hot", "inferno", "magma", "plasma", "viridis", "coolwarm", "RdBu_r", "twilight"])
        self._cmap_line.currentIndexChanged.connect(self._refresh_all)
        self._cmap_2d.currentIndexChanged.connect(self._refresh_all)
        v.addWidget(_row("iprint:", self._iprint))
        v.addWidget(_row("colors:", self._cmap_line))
        v.addWidget(_row("2D map:", self._cmap_2d))

        # ── Buttons
        v.addWidget(self._divider())
        self._run_btn  = QPushButton("Run Option 1")
        self._stop_btn = QPushButton("Stop")
        self._run_btn.setObjectName("run_btn")
        self._stop_btn.setObjectName("stop_btn")
        self._stop_btn.setEnabled(False)
        self._run_btn.clicked.connect(self._run)
        self._stop_btn.clicked.connect(self._stop)
        v.addWidget(self._run_btn)
        v.addWidget(self._stop_btn)
        refresh_btn = QPushButton("Refresh Plots")
        refresh_btn.clicked.connect(self._refresh_all)
        v.addWidget(refresh_btn)
        v.addWidget(self._divider())

        # ── Progress
        v.addWidget(_sec("Progress"))
        self._prog_bar = QProgressBar()
        self._prog_bar.setRange(0, 1000)
        self._prog_bar.setValue(0)
        self._prog_bar.setFormat("%p%")
        self._prog_bar.setFixedHeight(16)
        v.addWidget(self._prog_bar)
        self._prog_phase = QLabel("Idle")
        self._prog_phase.setStyleSheet("color:#64c8ff; font-weight:bold; font-size:11px;")
        self._prog_elapsed = QLabel("")
        self._prog_elapsed.setStyleSheet("color:#7090b0; font-size:10px;")
        v.addWidget(_row("Phase:", self._prog_phase))
        v.addWidget(_row("Elapsed:", self._prog_elapsed))

        # Smooth timer
        self._smooth_timer = QTimer(self)
        self._smooth_timer.timeout.connect(self._smooth_tick)
        self._prog_state = {'last_step':0,'last_total':1,'last_wall':0.0,'rate':0.0,'phase':'idle'}

        v.addStretch()
        return outer

    # ── Main area ─────────────────────────────────────────────
    def _make_main(self):
        self.tabs = QTabWidget()
        self.tabs.setObjectName("main_tabs")
        self.tabs.currentChanged.connect(self._on_tab_changed)

        from PyQt6.QtGui import QColor

        # Option tabs
        self.tabs.addTab(self._make_opt1_tab(), " Option 1 — Dissociation ")
        self.tabs.addTab(self._make_opt2_tab(), " Option 2 — Pump-Probe ")
        self.tabs.addTab(self._make_opt3_tab(), " Option 3 — CEP Scan ")

        # Shared tabs
        self._c_pot = Canvas(1, 2, (11, 5))
        self.tabs.addTab(_wrap(self._c_pot, self), "Potentials")

        self._c_las = Canvas(1, 2, (11, 5))
        self.tabs.addTab(_wrap(self._c_las, self), "Laser")

        self._log = QTextEdit()
        self._log.setReadOnly(True)
        self._log.setFont(QFont("Consolas", 10))
        self.tabs.addTab(self._log, "Log")

        self.tabs.addTab(self._make_reference_tab(), "Reference")
        self.tabs.addTab(self._make_info_tab(), "Info")

        # Per-tab accent colors
        tb = self.tabs.tabBar()
        tb.setTabTextColor(0, QColor('#64c8ff'))   # Opt1 cyan
        tb.setTabTextColor(1, QColor('#50e880'))   # Opt2 green
        tb.setTabTextColor(2, QColor('#ffb040'))   # Opt3 amber
        tb.setTabTextColor(3, QColor('#b090ff'))   # Potentials violet
        tb.setTabTextColor(4, QColor('#ff6080'))   # Laser rose
        tb.setTabTextColor(5, QColor('#7090b0'))   # Log grey-blue
        tb.setTabTextColor(6, QColor('#a0c880'))   # Reference sage
        tb.setTabTextColor(7, QColor('#60d8d8'))   # Info teal

        return self.tabs

    # ── Option 1 tab ──────────────────────────────────────────
    def _make_opt1_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(6)

        desc = QLabel("Start in vibrational level v, apply a single laser pulse, observe dissociation into H\u207a + H. "
                       "Scan over multiple field strengths to see N-photon processes in the momentum spectrum.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:#90b8d8; font-size:11px; padding:4px;")
        v.addWidget(desc)

        strip = QWidget()
        h = QHBoxLayout(strip)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(15)
        gb, fl = self._grp("Option 1 Parameters")
        self._nfields = self._is(10, 1, 100)
        self._nfields.setFixedWidth(80)
        self._nfields.setToolTip(
            "Number of field strengths to scan (Option 1).\n"
            "Run k uses field amplitude F = field × k.\n"
            "Example: field=0.005, nfields=10\n"
            "  → scans F = 0.005, 0.010, 0.015, ..., 0.050 a.u.\n"
            "Total run time scales linearly with nfields.")
        self._ivsel1  = self._is(0, 0, 14)
        self._ivsel1.setFixedWidth(80)
        self._ivsel1.setToolTip(
            "Initial vibrational level v of H2+ before the pulse.\n"
            "v=0: ground state (lowest energy, most tightly bound).\n"
            "v=1,2,...: excited vibrational states (higher energy, easier to dissociate).\n"
            "Found by imaginary-time relaxation (nrelax steps per level).\n"
            "v=0 is the standard starting point for dissociation experiments.")
        fl.addRow("nfields:", self._nfields)
        fl.addRow("ivselect (v):", self._ivsel1)
        h.addWidget(gb)
        h.addWidget(self._make_load_strip(1))
        
        # Preview Box
        self._preview_opt1 = QLabel("No run loaded.")
        self._preview_opt1.setObjectName("param_preview")
        self._preview_opt1.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self._preview_opt1.setWordWrap(True)
        self._preview_opt1.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        h.addWidget(self._preview_opt1, stretch=1)
        
        strip.setMaximumHeight(110)
        v.addWidget(strip)

        self._inner_opt1 = QTabWidget()
        self._c_mom = Canvas(1, 2, (11, 5))
        self._inner_opt1.addTab(_wrap(self._c_mom, w), "Momentum Distributions")
        self._c_te  = Canvas(1, 2, (11, 5))
        self._inner_opt1.addTab(_wrap(self._c_te, w),  "Real-space Evolution")
        self._c_mom_te = Canvas(1, 2, (11, 5))
        self._inner_opt1.addTab(_wrap(self._c_mom_te, w), "Momentum Evolution p(t)")
        
        self._param_text_opt1 = QTextEdit()
        self._param_text_opt1.setReadOnly(True)
        self._param_text_opt1.setFont(QFont("Consolas", 10))
        self._inner_opt1.addTab(self._param_text_opt1, "Run Parameters")
        
        v.addWidget(self._inner_opt1)
        return w

    # ── Option 2 tab ──────────────────────────────────────────
    def _make_opt2_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(6)

        desc = QLabel("Gaussian wavepacket on H\u2082\u207a ground state (created by pump pulse). "
                       "Propagate freely, or scan probe delays. "
                       "Observe dephasing/rephasing and vibrational frequencies via Fourier transform.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:#90b8d8; font-size:11px; padding:4px;")
        v.addWidget(desc)

        strip = QWidget()
        h = QHBoxLayout(strip)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(15)
        gb, fl = self._grp("Option 2 Parameters")
        self._ndelays = self._is(1,     1,    2000)
        self._ndelays.setFixedWidth(80)
        self._dtdelay = self._ds(100.0, 0.1, 100000.0, 1, "a.u.")
        self._dtdelay.setFixedWidth(110)
        fl.addRow("ndelays:", self._ndelays)
        fl.addRow("dtdelay:", self._dtdelay)
        h.addWidget(gb)
        h.addWidget(self._make_load_strip(2))
        
        # Preview Box
        self._preview_opt2 = QLabel("No run loaded.")
        self._preview_opt2.setObjectName("param_preview")
        self._preview_opt2.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self._preview_opt2.setWordWrap(True)
        self._preview_opt2.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        h.addWidget(self._preview_opt2, stretch=1)
        
        strip.setMaximumHeight(110)
        v.addWidget(strip)

        self._inner_opt2 = QTabWidget()
        self._c_wp = Canvas(2, 1, (11, 8))
        self._inner_opt2.addTab(_wrap(self._c_wp, w), "Wavepacket")

        # ── New sub-tabs for Option 2 ──
        self._c_o2_spectrum = Canvas(1, 1, (11, 5))
        self._inner_opt2.addTab(_wrap(self._c_o2_spectrum, w), "Spectrum (R,\u03c9)")

        self._c_o2_realspace = Canvas(1, 2, (11, 5))
        self._inner_opt2.addTab(_wrap(self._c_o2_realspace, w), "Real-Space Evolution")

        self._c_o2_momevol = Canvas(1, 2, (11, 5))
        self._inner_opt2.addTab(_wrap(self._c_o2_momevol, w), "Momentum Evolution")

        self._c_o2_momdist = Canvas(1, 2, (11, 5))
        self._inner_opt2.addTab(_wrap(self._c_o2_momdist, w), "Momentum Distributions")

        self._param_text_opt2 = QTextEdit()
        self._param_text_opt2.setReadOnly(True)
        self._param_text_opt2.setFont(QFont("Consolas", 10))
        self._inner_opt2.addTab(self._param_text_opt2, "Run Parameters")
        
        v.addWidget(self._inner_opt2)
        return w

    # ── Option 3 tab ──────────────────────────────────────────
    def _make_opt3_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 6, 6, 6)
        v.setSpacing(6)

        desc = QLabel("H\u2082\u207a starts on the ungerade state (Gaussian at R\u2248 1.5 a.u.). "
                       "Vary the carrier-envelope phase (CEP) of the IR pulse. "
                       "Measure electron localization asymmetry A\u202f=\u202f(L\u2212R)\u202f/\u202f(L+R) as a function of CEP.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:#90b8d8; font-size:11px; padding:4px;")
        v.addWidget(desc)

        strip = QWidget()
        h = QHBoxLayout(strip)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(15)
        gb, fl = self._grp("Option 3 Parameters")
        self._ncep   = self._is(21, 2, 360)
        self._ncep.setFixedWidth(80)
        self._ivsel3 = self._is(0,  0, 14)
        self._ivsel3.setFixedWidth(80)
        fl.addRow("ncep (0\u20132\u03c0):", self._ncep)
        fl.addRow("ivselect (v):", self._ivsel3)
        h.addWidget(gb)
        h.addWidget(self._make_load_strip(3))
        
        # Preview Box
        self._preview_opt3 = QLabel("No run loaded.")
        self._preview_opt3.setObjectName("param_preview")
        self._preview_opt3.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self._preview_opt3.setWordWrap(True)
        self._preview_opt3.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        h.addWidget(self._preview_opt3, stretch=1)
        
        strip.setMaximumHeight(110)
        v.addWidget(strip)

        # Reorganize into 2 columns top (Momenta) and 1 wide bottom (Asymmetry) layout
        self._c_cep_mom = Canvas(1, 2, (11, 4))
        self._c_cep_asym = Canvas(1, 1, (11, 4))
        
        self._inner_cep = QTabWidget()
        self._inner_cep.addTab(_wrap(self._c_cep_mom, w), "Momentum Distributions (vs CEP)")
        self._inner_cep.addTab(_wrap(self._c_cep_asym, w), "Asymmetry A(p, CEP)")
        
        self._param_text_opt3 = QTextEdit()
        self._param_text_opt3.setReadOnly(True)
        self._param_text_opt3.setFont(QFont("Consolas", 10))
        self._inner_cep.addTab(self._param_text_opt3, "Run Parameters")
        
        v.addWidget(self._inner_cep)
        
        return w

    # ── Load from runs/ strip ─────────────────────────────────
    def _make_load_strip(self, opt_num):
        gb, fl = self._grp(f"Load Run")
        lbl_attr = f'_load_lbl_opt{opt_num}'
        lbl = QLabel("(live data)")
        lbl.setStyleSheet("color:#7090b0; font-size:10px;")
        setattr(self, lbl_attr, lbl)
        btn = QPushButton("Load from runs/")
        btn.setFixedWidth(130)
        btn.clicked.connect(lambda _, n=opt_num, l=lbl: self._load_run(n, l))
        fl.addRow(btn)
        fl.addRow(lbl)
        return gb

    def _load_run(self, opt_num, badge_lbl):
        """Pick a run folder for opt_num and redirect plots there."""
        from PyQt6.QtWidgets import QFileDialog
        import os
        suffix = f'_opt{opt_num}'
        candidates = sorted(
            [d for d in os.listdir(RUNS_DIR)
             if os.path.isdir(os.path.join(RUNS_DIR, d)) and d.endswith(suffix)],
            reverse=True)
        if not candidates:
            badge_lbl.setText("No runs found")
            return
        folder = QFileDialog.getExistingDirectory(
            self, f"Select Option {opt_num} run", RUNS_DIR)
        if not folder:
            return
        _ACTIVE_DATA_DIR[0] = folder
        badge_lbl.setText(os.path.basename(folder))
        badge_lbl.setStyleSheet("color:#50e880; font-size:10px; font-weight:bold;")
        self._refresh_all()

    # ── Helpers ───────────────────────────────────────────────
    def _grp(self, title):
        gb = QGroupBox(title)
        fl = QFormLayout(); fl.setSpacing(5); fl.setContentsMargins(8, 4, 8, 6)
        gb.setLayout(fl)
        return gb, fl

    def _grp_c(self, title, color):
        """GroupBox with custom accent color and larger parameter font."""
        gb = QGroupBox(title)
        gb.setStyleSheet(f"""
            QGroupBox {{
                color:{color}; border:1px solid {color}55;
                border-radius:6px; margin-top:14px;
                padding:10px 10px 10px 10px; font-weight:bold; font-size:14px;
            }}
            QGroupBox::title {{
                color:{color}; subcontrol-origin:margin;
                subcontrol-position:top left; left:12px; top:-2px; padding:0 8px;
            }}
        """)
        fl = QFormLayout()
        fl.setSpacing(10)
        fl.setContentsMargins(14, 10, 14, 12)
        fl.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        gb.setLayout(fl)
        return gb, fl

    def _opt_label(self, text, color):
        """Colored label for option descriptions."""
        lbl = QLabel(text)
        lbl.setWordWrap(True)
        lbl.setStyleSheet(f"color:{color}; font-size:12px; padding:6px 4px 2px 4px;")
        return lbl

    def _ds(self, val, lo, hi, dec, unit=""):
        s = QDoubleSpinBox()
        s.setDecimals(dec); s.setRange(lo, hi); s.setValue(val)
        if unit: s.setSuffix(f"  {unit}")
        return s

    def _is(self, val, lo, hi):
        s = QSpinBox(); s.setRange(lo, hi); s.setValue(val)
        return s

    def _divider(self):
        f = QFrame(); f.setObjectName("divider")
        f.setFrameShape(QFrame.Shape.HLine)
        f.setStyleSheet("background:#2e4a6a; max-height:1px;")
        return f

    def _on_tab_changed(self, idx):
        if idx in (0, 1, 2):
            self._current_opt = idx + 1
            self._run_btn.setText(f"Run Option {self._current_opt}")

    def _on_profile_changed(self, idx):
        """Switch source profile."""
        self._profile_idx = idx
        p = _PROFILES[idx]
        self._dx.setValue(p['dx'])
        self._src_lbl.setText(f"{p['file']}  •  N={p['nsize1']}")

    @property
    def _nsize1(self):
        return _PROFILES[self._profile_idx]['nsize1']

    @property
    def _source_path(self):
        return os.path.join(_WG4_DIR, _PROFILES[self._profile_idx]['file'])

    # ── Build input.dat ───────────────────────────────────────
    def _build_input(self):
        opt   = self._current_opt
        ivsel = self._ivsel1.value() if opt != 3 else self._ivsel3.value()
        return "\n".join([
            str(opt),
            f"{self._dt.value():.4f}",
            f"{self._dx.value():.5f}",
            f"{self._field.value():.6f}",
            f"{self._om.value():.6f}",
            f"{self._phi.value():.6f}",
            f"{self._cycles.value():.2f}",
            f"{self._delay.value():.2f}",
            str(self._nrelax.value()),
            str(self._nprop.value()),
            str(self._nfields.value()),
            str(self._ndelays.value()),
            str(self._ncep.value()),
            f"{self._dtdelay.value():.2f}",
            str(ivsel),
            str(self._iprint.currentIndex()),
        ]) + "\n"

    # ── Save run outputs ───────────────────────────────────────
    def _save_run(self, opt):
        """Copy output .dat + input.dat to runs/timestamp_optN/."""
        stamp = self._run_stamp
        folder = os.path.join(RUNS_DIR, f'{stamp}_opt{opt}')
        os.makedirs(folder, exist_ok=True)
        saved = []
        # Save input.dat
        src = _dat('input.dat')
        if os.path.exists(src):
            shutil.copy2(src, folder); saved.append('input.dat')
        # Save standard outputs
        for f in _OUTPUT_DATS:
            src = _dat(f)
            if os.path.exists(src) and os.path.getsize(src) > 0:
                shutil.copy2(src, folder); saved.append(f)
        # Save per-variant files (now all land in OUTPUT_DIR)
        for f in os.listdir(OUTPUT_DIR):
            if f.endswith('.dat') and f not in _OUTPUT_DATS and f != 'input.dat':
                if (f.startswith('psig') or f.startswith('psiu') or
                    f.startswith('psigproj')):
                    src = os.path.join(OUTPUT_DIR, f)
                    if os.path.getsize(src) > 0:
                        shutil.copy2(src, folder); saved.append(f)
        self._append_log(f"[runs] {len(saved)} files saved to runs/{stamp}_opt{opt}/")

    # ── Run / Stop ────────────────────────────────────────────
    def _run(self):
        self._log.clear()
        inp   = self._build_input()
        opt   = self._current_opt
        ivsel = self._ivsel1.value() if opt != 3 else self._ivsel3.value()
        nvar  = (self._nfields if opt == 1 else
                 self._ndelays if opt == 2 else
                 self._ncep).value()

        self._run_stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        _ACTIVE_DATA_DIR[0] = OUTPUT_DIR   # plots read from output/

        self._append_log("=== input.dat ===")
        self._append_log(inp.strip())
        self._append_log("=================")
        self._run_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)

        ps = self._prog_state
        ps.update(last_step=0, rate=0.0, phase='compile', last_wall=time.time(),
                  last_total=max(self._nrelax.value()*(ivsel+1) + nvar*self._nprop.value(), 1))
        self._prog_bar.setValue(0)
        self._prog_phase.setText("Compiling...")
        self._prog_elapsed.setText("")
        self._run_start_time = time.time()
        self._smooth_timer.start(200)

        self._worker = FortranWorker(inp,
            nrelax=self._nrelax.value(), nprop=self._nprop.value(),
            nvar=nvar, ivselect=ivsel,
            source_path=self._source_path,
            precompiled_exe=_PROFILES[self._profile_idx].get('exe', 'h2new_2048.exe'))
        self._worker.log_line.connect(self._append_log)
        self._worker.progress_update.connect(self._on_progress)
        self._worker.finished.connect(self._on_done)
        self._worker.start()
        self.tabs.setCurrentIndex(5)   # switch to Log

    def _stop(self):
        if self._worker and self._worker.isRunning():
            self._worker.terminate()
            self._append_log("[STOP] Terminated by user.")
        self._smooth_timer.stop()
        self._prog_phase.setText("Stopped")
        self._prog_eta.setText("")
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)

    def _on_done(self, ok, msg):
        self._smooth_timer.stop()
        self._append_log(f"[{'OK' if ok else 'ERR'}] {msg}")
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        if ok:
            self._save_run(self._current_opt)
            self._prog_bar.setValue(1000)
            self._prog_phase.setText("Done")
            el = time.time() - self._run_start_time
            self._prog_elapsed.setText(f"{int(el//60)}m {int(el%60)}s")
            self._refresh_all()
        else:
            self._prog_phase.setText("Error / Stopped")

    def _on_progress(self, phase, step, total):
        ps = self._prog_state
        now = time.time()
        d_step = step - ps['last_step']
        d_wall = now  - ps['last_wall']
        if d_step > 0 and d_wall > 0.05:
            new_rate = d_step / d_wall
            ps['rate'] = 0.7*ps['rate'] + 0.3*new_rate if ps['rate'] > 0 else new_rate
            ps['last_wall'] = now
        ps['last_step'] = step; ps['last_total'] = max(total,1); ps['phase'] = phase
        self._prog_phase.setText({'relaxation':'Relaxation','propagation':'Propagation',
                                   'done':'Done','compile':'Compiling'}.get(phase, phase))

    def _smooth_tick(self):
        ps = self._prog_state
        if ps['phase'] == 'compile':
            self._prog_bar.setValue(min(self._prog_bar.value()+2, 50))
        elif ps['phase'] not in ('idle','done'):
            dt_wall = time.time() - ps['last_wall']
            est_step = min(ps['last_step'] + ps['rate']*dt_wall, ps['last_total'])
            self._prog_bar.setValue(min(int(1000*est_step/ps['last_total']), 999))
        # Update elapsed time
        if hasattr(self, '_run_start_time'):
            el = time.time() - self._run_start_time
            self._prog_elapsed.setText(f"{int(el//60)}m {int(el%60)}s")

    def _append_log(self, txt):
        self._log.append(txt)
        self._log.moveCursor(QTextCursor.MoveOperation.End)

    # ══════════════════════════════════════════════════════════
    #  Plot refresh
    # ══════════════════════════════════════════════════════════
    def _refresh_all(self):
        full_text, pdict = _read_active_parameters()
        self._active_pdict = pdict
        
        # Build preview string with a more structured HTML layout
        if pdict:
            def _item(lbl, val):
                return f"<td style='padding-right:20px;'><span style='color:#7090b0; font-size:11px;'>{lbl}</span><br><span style='color:#c8d8e8; font-weight:bold; font-size:13px;'>{val}</span></td>"
            
            pv_html = "<table style='border:none; margin-top:2px;'><tr>"
            
            pv_html += _item("Omega (w)", pdict.get('Omega w (a.u.)', '?'))
            pv_html += _item("Field (F)", pdict.get('Base Field F (a.u.)', '?'))
            pv_html += _item("Cycles", pdict.get('Cycles', '?'))
            pv_html += _item("Delay", pdict.get('Delay (a.u.)', '?'))
            pv_html += _item("v Level", pdict.get('ivselect (v)', '?'))
            pv_html += _item("dt", pdict.get('dt (a.u.)', '?'))
            pv_html += _item("dx", pdict.get('dx (a.u.)', '?'))
            
            opt = pdict.get('Option', '1')
            if opt == '1':
                pv_html += _item("nfields", pdict.get('nfields (Opt1)', '?'))
            elif opt == '2':
                pv_html += _item("ndelays", pdict.get('ndelays (Opt2)', '?'))
            elif opt == '3':
                pv_html += _item("ncep", pdict.get('ncep (Opt3)', '?'))
                
            pv_html += "</tr></table>"
        else:
            pv_html = "<div style='color:#7090b0; margin-top:4px;'>No run loaded.</div>"

        self._param_text_opt1.setPlainText(full_text)
        self._param_text_opt2.setPlainText(full_text)
        self._param_text_opt3.setPlainText(full_text)
        
        title_html = "<div style='color:#b090ff; font-weight:bold; font-size:13px; margin-bottom:4px; border-bottom:1px solid #302050; padding-bottom:4px;'>Active Run Parameters</div>"
        
        self._preview_opt1.setText(f"{title_html}{pv_html}")
        self._preview_opt2.setText(f"{title_html}{pv_html}")
        self._preview_opt3.setText(f"{title_html}{pv_html}")

        self._plot_potentials()
        self._plot_laser()
        opt = self._current_opt
        if opt == 1:
            self._plot_momentum()
            self._plot_tevol()
            self._plot_mom_tevol()
            self.tabs.setCurrentIndex(0)
        elif opt == 2:
            self._plot_wavepacket()
            self._plot_o2_spectrum()
            self._plot_o2_realspace()
            self._plot_o2_momevol()
            self._plot_o2_momdist()
            self.tabs.setCurrentIndex(1)
        elif opt == 3:
            self._plot_cep()
            self.tabs.setCurrentIndex(2)

    # ── Helpers ───────────────────────────────────────────────
    def _line_cols(self, n):
        """Return n distinct colors from the selected line colormap."""
        cm = self._cmap_line.currentText()
        if cm == "orange (WG1)":
            import matplotlib.colors as mcolors
            cmap = mcolors.LinearSegmentedColormap.from_list('wg1_orange', ['#ffc090', '#ff9040', '#cc5000'])
            return [cmap(v) for v in np.linspace(0.1, 0.9, max(n, 1))]
        cmap = plt.get_cmap(cm)
        if cm in ('tab10', 'tab20'):
            return [cmap(i % cmap.N) for i in range(n)]
        return [cmap(v) for v in np.linspace(0.1, 0.9, max(n, 1))]

    def _cm2d(self):
        return self._cmap_2d.currentText()

    # ── Potentials ────────────────────────────────────────────
    def _plot_potentials(self):
        ax1, ax2 = self._c_pot.fresh_axes()
        pot = _load(_dat('potentials.dat'))
        vib = _load(_dat('vibrational_states.dat'))

        if pot is not None and pot.shape[1] >= 3:
            R, Vg, Vu = pot[:,0], pot[:,1], pot[:,2]
            m = (R > 0) & (R <= 12.0)
            ax1.plot(R[m], Vg[m], color='#ffb870', lw=1.5, label=r'$V_g$ (gerade)')
            ax1.plot(R[m], Vu[m], color='#ff7040', lw=1.5, label=r'$V_u$ (ungerade)')
            if vib is not None and vib.shape[1] >= 2:
                Rv = vib[:,0]; vm = (Rv > 0) & (Rv <= 12.0)
                nv = min(vib.shape[1]-1, 10)
                cols = self._line_cols(nv)
                for iv in range(1, nv+1):
                    E = -0.097 + (iv-1)*0.0093
                    ax1.plot(Rv[vm], E + 0.008*vib[vm,iv], color=cols[iv-1], lw=0.9, alpha=0.9)
                    ax1.axhline(E, color=cols[iv-1], lw=0.4, ls='--', alpha=0.4)
            ax1.set_xlim(0.5,12); ax1.set_ylim(-0.15,0.3)
            ax1.set_xlabel(r'$R$ (a.u.)'); ax1.set_ylabel(r'$V$ (a.u.)')
            ax1.set_title(r'Potential Energy Curves + Vibrational Levels')
            ax1.legend(fontsize=9)
        else:
            ax1.text(0.5,0.5,'potentials.dat not found',ha='center',va='center',
                     transform=ax1.transAxes,color='#ff8040')

        if vib is not None and vib.shape[1] >= 2:
            Rv = vib[:,0]; vm = (Rv>0)&(Rv<=8.0)
            nv = min(vib.shape[1]-1, 10)
            cols = self._line_cols(nv)
            E_scale = 0.004  # wavefunction amplitude in energy units
            for iv in range(1, nv+1):
                psi = vib[vm, iv]
                psi_max = np.max(np.abs(psi))
                if psi_max < 1e-10:
                    continue
                psi_norm = psi / psi_max  # normalize each level to [-1, 1]
                E_level = -0.097 + (iv-1)*0.0093
                ax2.plot(Rv[vm], E_level + E_scale*psi_norm, color=cols[iv-1], lw=1.2, label=f'v={iv-1}')
                ax2.axhline(E_level, color=cols[iv-1], lw=0.4, ls='--', alpha=0.35)
            ax2.set_xlabel(r'$R$ (a.u.)'); ax2.set_ylabel(r'$E$ (a.u.)')
            ax2.set_title(r'Vibrational Wavefunctions (energy-offset)')
            ax2.set_xlim(0.5, 8.0)
            ax2.set_ylim(-0.105, -0.097 + (nv-1)*0.0093 + 0.008)
            ax2.legend(fontsize=8, ncol=2)
        else:
            ax2.text(0.5,0.5,'vibrational_states.dat not found',ha='center',va='center',
                     transform=ax2.transAxes,color='#ff8040')
        self._c_pot.fig.tight_layout(); self._c_pot.draw()

    # ── Laser ─────────────────────────────────────────────────
    def _plot_laser(self):
        ax1, ax2 = self._c_las.fresh_axes()
        las = _load(_dat('laserfield.dat'))
        if las is not None and las.shape[1] >= 2:
            ax1.plot(las[:,0], las[:,1], color='#ff9040', lw=0.8)
            ax1.set_xlabel(r'$t$ (a.u.)'); ax1.set_ylabel(r'$\mathcal{E}(t)$ (a.u.)')
            ax1.set_title(r'Laser Field $\mathcal{E}(t)$')
        else:
            ax1.text(0.5,0.5,'laserfield.dat not found',ha='center',va='center',
                     transform=ax1.transAxes,color='#ff8040')
        rel = _load(_dat('relaxation.dat'))
        if rel is not None and rel.shape[1] >= 2:
            ax2.plot(rel[:,0], rel[:,1], color='#ffb870', lw=1.2)
            ax2.set_xlabel('Step'); ax2.set_ylabel(r'$E$ (a.u.)')
            ax2.set_title(r'Relaxation Convergence  $E \to E_0$')
        else:
            ax2.text(0.5,0.5,'relaxation.dat not found',ha='center',va='center',
                     transform=ax2.transAxes,color='#ff8040')
        self._c_las.fig.tight_layout(); self._c_las.draw()

    # ── Option 1: Momentum ────────────────────────────────────
    def _plot_momentum(self):
        ax1, ax2 = self._c_mom.fresh_axes()
        nvar = self._nfields.value()
        cols = self._line_cols(max(nvar, 1))

        def _draw(ax, dat, title):
            if dat is None or dat.shape[1] < 2:
                ax.text(0.5,0.5,'not found',ha='center',va='center',
                        transform=ax.transAxes,color='#ff8040'); return
            p = dat[:,0]; pm = p <= 35.0
            for iv in range(1, dat.shape[1]):
                y = np.where(dat[pm,iv] > 0, dat[pm,iv], 1e-20)
                ax.semilogy(p[pm], y, color=cols[min(iv-1, len(cols)-1)], lw=1.1,
                            label=f'F={iv*self._field.value():.3f} a.u.')
            ax.set_xlabel(r'Momentum $p$ (a.u.)'); ax.set_ylabel(r'Intensity (arb.)')
            ax.set_title(title); ax.set_xlim(0, 35)
            if nvar <= 12: ax.legend(fontsize=8, ncol=2)

        _draw(ax1, _load(_dat('psigmom_final.dat')), r'$|\psi_g(p)|^2$  —  gerade')
        _draw(ax2, _load(_dat('psiumom_final.dat')), r'$|\psi_u(p)|^2$  —  ungerade')
        self._c_mom.fig.tight_layout(); self._c_mom.draw()

    # ── Option 1: Time Evolution ──────────────────────────────
    def _plot_tevol(self):
        ax1, ax2 = self._c_te.fresh_axes()
        try: dx = float(getattr(self, '_active_pdict', {}).get("dx (a.u.)", self._dx.value()))
        except: dx = self._dx.value()
        try: dt = float(getattr(self, '_active_pdict', {}).get("dt (a.u.)", self._dt.value()))
        except: dt = self._dt.value()
        
        for ax, fname, title in [
                (ax1, 'psig1.dat', r'$|\psi_g(R,t)|^2$  —  gerade'),
                (ax2, 'psiu1.dat', r'$|\psi_u(R,t)|^2$  —  ungerade')]:
            dat = _load(_dat(fname), max_rows=2000)
            if dat is not None:
                nsize = dat.shape[1]
                R = np.arange(1, nsize+1) * dx
                rm = R <= 100.0
                if np.any(rm):
                    img = np.log10(dat[:,rm] + 1e-14)
                    ax.imshow(img, aspect='auto', origin='lower',
                              extent=[R[rm][0], R[rm][-1], 0, dat.shape[0]*100*dt],
                              cmap=self._cm2d(),
                              vmin=np.nanpercentile(img,5), vmax=np.nanpercentile(img,99))
                ax.set_xlabel(r'$R$ (a.u.)'); ax.set_ylabel(r'$t$ (a.u.)'); ax.set_title(title)
            else:
                ax.text(0.5,0.5,f'{fname} not found',
                        ha='center',va='center',transform=ax.transAxes,color='#ff8040')
        self._c_te.fig.tight_layout(); self._c_te.draw()

    # ── Option 1: Momentum Evolution p(t) ────────────────────
    def _plot_mom_tevol(self):
        ax1, ax2 = self._c_mom_te.fresh_axes()
        try: dx = float(getattr(self, '_active_pdict', {}).get("dx (a.u.)", self._dx.value()))
        except: dx = self._dx.value()
        try: dt = float(getattr(self, '_active_pdict', {}).get("dt (a.u.)", self._dt.value()))
        except: dt = self._dt.value()
        for ax, fname, title in [
                (ax1, 'psigmom1.dat', r'$|\psi_g(p,t)|^2$  —  gerade'),
                (ax2, 'psiumom1.dat', r'$|\psi_u(p,t)|^2$  —  ungerade')]:
            dat = _load(_dat(fname), max_rows=2000)
            if dat is not None and dat.shape[1] >= 2:
                ncols = dat.shape[1]
                # p axis: 0 to pi/dx with ncols points (Nyquist = pi/dx)
                p = np.linspace(0, np.pi / dx, ncols)
                pm = p <= 35.0
                t_max = dat.shape[0] * 100 * dt
                img = np.log10(dat[:, pm] + 1e-20)
                ax.imshow(img, aspect='auto', origin='lower',
                          extent=[p[pm][0], p[pm][-1], 0, t_max],
                          cmap=self._cm2d(),
                          vmin=np.nanpercentile(img, 5),
                          vmax=np.nanpercentile(img, 99))
                ax.set_xlabel(r'Momentum $p$ (a.u.)')
                ax.set_ylabel(r'$t$ (a.u.)')
                ax.set_title(title)
            else:
                ax.text(0.5, 0.5, f'{fname} not found\n(requires iprint = Full)',
                        ha='center', va='center',
                        transform=ax.transAxes, color='#ff8040')
        self._c_mom_te.fig.tight_layout(); self._c_mom_te.draw()

    # ── Option 2: Wavepacket ──────────────────────────────────
    def _plot_wavepacket(self):
        ax1, ax2 = self._c_wp.fresh_axes()
        try: dx = float(getattr(self, '_active_pdict', {}).get("dx (a.u.)", self._dx.value()))
        except: dx = self._dx.value()
        try: dt = float(getattr(self, '_active_pdict', {}).get("dt (a.u.)", self._dt.value()))
        except: dt = self._dt.value()
        four = _load(_dat('psigfour.dat'))
        if four is not None:
            R_ax = np.arange(1, four.shape[0]+1) * dx
            t_ax = np.arange(1, four.shape[1]+1) * 100 * dt
            ax1.pcolormesh(t_ax, R_ax, four, cmap=self._cm2d(),
                           vmin=0, vmax=np.percentile(four,99), shading='auto')
            ax1.set_xlabel(r'$t$ (a.u.)'); ax1.set_ylabel(r'$R$ (a.u.)')
            ax1.set_title(r'$|\psi_g(R,t)|^2$  —  wavepacket motion')
            ax1.set_ylim(0, min(R_ax[-1], 6.0))
        else:
            ax1.text(0.5,0.5,'psigfour.dat not found',ha='center',va='center',
                     transform=ax1.transAxes,color='#ff8040')
        sumft = _load(_dat('sumft.dat'))
        if sumft is not None and sumft.shape[1] >= 2:
            E = sumft[1:, 0]   # Skip DC
            S = sumft[1:, 1]
            ax2.semilogy(E, S, color='#ff9040', lw=1.2)
            ax2.set_xlim(0, E[-1])
            ax2.set_ylim(S[S > 0].min(), S.max() * 3)
            ax2.set_xlabel(r'Energy $\omega$ (a.u.)')
            ax2.set_ylabel(r'$\sum_R |\tilde{\psi}_g(R,\omega)|^2$')
            ax2.set_title(r'Line-by-line FFT  (summed over $R$)')
        else:
            ax2.text(0.5,0.5,'sumft.dat not found',ha='center',va='center',
                     transform=ax2.transAxes,color='#ff8040')
        self._c_wp.fig.tight_layout(); self._c_wp.draw()

    # ── Option 2: Spectrum (R, ω) ─────────────────────────────
    def _plot_o2_spectrum(self):
        ax, = self._c_o2_spectrum.fresh_axes()
        try: dt = float(getattr(self, '_active_pdict', {}).get("dt (a.u.)", self._dt.value()))
        except: dt = self._dt.value()
        try: dx = float(getattr(self, '_active_pdict', {}).get("dx (a.u.)", self._dx.value()))
        except: dx = self._dx.value()
        sumft = _load(_dat('sumft.dat'))
        fourft = _load(_dat('psigfourft.dat'))
        if fourft is not None:
            nR = fourft.shape[0]
            nw = fourft.shape[1]
            R_ax = np.arange(1, nR + 1) * dx
            w_ax = np.arange(nw) * np.pi / (100 * dt) / nw * 2
            rm = R_ax <= 8.0
            img = np.log10(fourft[rm, :] + 1e-20)
            ax.imshow(img.T, aspect='auto', origin='lower',
                      extent=[R_ax[rm][0], R_ax[rm][-1], 0, w_ax[-1]],
                      cmap=self._cm2d(),
                      vmin=np.nanpercentile(img, 5),
                      vmax=np.nanpercentile(img, 99))
            ax.set_xlabel(r'$R$ (a.u.)')
            ax.set_ylabel(r'$\omega$ (a.u.)')
            ax.set_title(r'$|\tilde{\psi}_g(R,\omega)|^2$  —  per-$R$ Fourier Spectrum')
            ax.set_ylim(0, 0.15)
        else:
            ax.text(0.5, 0.5, 'psigfourft.dat not found', ha='center', va='center',
                    transform=ax.transAxes, color='#ff8040')
        self._c_o2_spectrum.fig.tight_layout(); self._c_o2_spectrum.draw()

    # ── Option 2: Real-Space Evolution ────────────────────────
    def _plot_o2_realspace(self):
        ax1, ax2 = self._c_o2_realspace.fresh_axes()
        try: dx = float(getattr(self, '_active_pdict', {}).get("dx (a.u.)", self._dx.value()))
        except: dx = self._dx.value()
        try: dt = float(getattr(self, '_active_pdict', {}).get("dt (a.u.)", self._dt.value()))
        except: dt = self._dt.value()
        for ax, fname, title in [
                (ax1, 'psig1.dat',  r'$|\psi_g(R,t)|^2$  —  gerade'),
                (ax2, 'psiu1.dat',  r'$|\psi_u(R,t)|^2$  —  ungerade')]:
            dat = _load(_dat(fname), max_rows=2000)
            if dat is not None:
                nsize = dat.shape[1]
                R = np.arange(1, nsize + 1) * dx
                rm = R <= 15.0
                if np.any(rm):
                    img = np.log10(dat[:, rm] + 1e-14)
                    ax.imshow(img, aspect='auto', origin='lower',
                              extent=[R[rm][0], R[rm][-1], 0, dat.shape[0] * 100 * dt],
                              cmap=self._cm2d(),
                              vmin=np.nanpercentile(img, 5),
                              vmax=np.nanpercentile(img, 99))
                ax.set_xlabel(r'$R$ (a.u.)'); ax.set_ylabel(r'$t$ (a.u.)'); ax.set_title(title)
            else:
                ax.text(0.5, 0.5, f'{fname} not found\n(requires iprint = Full)',
                        ha='center', va='center', transform=ax.transAxes, color='#ff8040')
        self._c_o2_realspace.fig.tight_layout(); self._c_o2_realspace.draw()

    # ── Option 2: Momentum Evolution ─────────────────────────
    def _plot_o2_momevol(self):
        ax1, ax2 = self._c_o2_momevol.fresh_axes()
        try: dx = float(getattr(self, '_active_pdict', {}).get("dx (a.u.)", self._dx.value()))
        except: dx = self._dx.value()
        try: dt = float(getattr(self, '_active_pdict', {}).get("dt (a.u.)", self._dt.value()))
        except: dt = self._dt.value()
        for ax, fname, title in [
                (ax1, 'psigmom1.dat',  r'$|\psi_g(p,t)|^2$  —  gerade'),
                (ax2, 'psiumom1.dat',  r'$|\psi_u(p,t)|^2$  —  ungerade')]:
            dat = _load(_dat(fname), max_rows=2000)
            if dat is not None and dat.shape[1] >= 2:
                ncols = dat.shape[1]
                p = np.linspace(0, np.pi / dx, ncols)
                pm = p <= 35.0
                t_max = dat.shape[0] * 100 * dt
                img = np.log10(dat[:, pm] + 1e-20)
                ax.imshow(img, aspect='auto', origin='lower',
                          extent=[p[pm][0], p[pm][-1], 0, t_max],
                          cmap=self._cm2d(),
                          vmin=np.nanpercentile(img, 5),
                          vmax=np.nanpercentile(img, 99))
                ax.set_xlabel(r'Momentum $p$ (a.u.)'); ax.set_ylabel(r'$t$ (a.u.)'); ax.set_title(title)
            else:
                ax.text(0.5, 0.5, f'{fname} not found\n(requires iprint = Full)',
                        ha='center', va='center', transform=ax.transAxes, color='#ff8040')
        self._c_o2_momevol.fig.tight_layout(); self._c_o2_momevol.draw()

    # ── Option 2: Momentum Distributions (final) ─────────────
    def _plot_o2_momdist(self):
        ax1, ax2 = self._c_o2_momdist.fresh_axes()
        for ax, fname, title, clr in [
                (ax1, 'psigmom_final.dat', r'$|\psi_g(p)|^2$  —  gerade (final)',   '#ff9040'),
                (ax2, 'psiumom_final.dat', r'$|\psi_u(p)|^2$  —  ungerade (final)', '#64c8ff')]:
            dat = _load(_dat(fname))
            if dat is not None and dat.shape[1] >= 2:
                p = dat[:, 0]
                pm = p <= 35.0
                ax.semilogy(p[pm], dat[pm, 1], color=clr, lw=1.2)
                ax.set_xlabel(r'Momentum $p$ (a.u.)'); ax.set_ylabel(r'Intensity (arb.)');
                ax.set_title(title); ax.set_xlim(0, 35)
            else:
                ax.text(0.5, 0.5, f'{fname} not found',
                        ha='center', va='center', transform=ax.transAxes, color='#ff8040')
        self._c_o2_momdist.fig.tight_layout(); self._c_o2_momdist.draw()

    # ── Option 2: Total Population ────────────────────────────
    def _plot_o2_totpop(self):
        ax, = self._c_o2_totpop.fresh_axes()
        dat = _load(_dat('sumtot.dat'))
        if dat is not None:
            if dat.ndim == 1:
                ax.bar([1], [dat[1] if len(dat)>1 else dat[0]], color='#50e880', width=0.5)
                ax.set_ylabel(r'Total dissociation probability')
                ax.set_title(r'Total Population $\sum|\psi|^2$')
            elif dat.shape[1] >= 2:
                ax.plot(dat[:, 0], dat[:, 1], 'o-', color='#50e880', lw=1.5, markersize=5)
                ax.set_xlabel(r'Field amplitude (a.u.)'); ax.set_ylabel(r'Total probability')
                ax.set_title(r'Total Population $\sum|\psi|^2$')
        else:
            ax.text(0.5, 0.5, 'sumtot.dat not found', ha='center', va='center',
                    transform=ax.transAxes, color='#ff8040')
        self._c_o2_totpop.fig.tight_layout(); self._c_o2_totpop.draw()

    # ── Option 3: CEP Scan ────────────────────────────────────
    def _plot_cep(self):
        ax_mom1, ax_mom2 = self._c_cep_mom.fresh_axes()
        ax_asym, = self._c_cep_asym.fresh_axes()
        
        psig = _load(_dat('psigmom_final.dat'))
        psiu = _load(_dat('psiumom_final.dat'))
        asym = _load(_dat('asymmetry.dat'))

        def _show2d(ax, dat, title, cmap, v0=None, v1=None):
            if dat is None or dat.shape[1] < 2:
                ax.text(0.5,0.5,'not found',ha='center',va='center',
                        transform=ax.transAxes,color='#ff8040'); return
            p = dat[:,0]; pm = p <= 35.0
            mat = dat[:,1:].T
            cep = np.linspace(0, 2*np.pi, mat.shape[0]+1)
            im = ax.pcolormesh(p[pm], cep[:-1], mat[:,pm],
                               cmap=cmap, vmin=v0, vmax=v1, shading='auto')
            self._c_cep_mom.fig.colorbar(im, ax=ax, shrink=0.8)
            ax.set_xlabel(r'Momentum $p$ (a.u.)'); ax.set_ylabel(r'CEP $\phi$ (rad)')
            ax.set_title(title)

        _show2d(ax_mom1, psiu, r'$|\psi_u(p)|^2$  —  ungerade', self._cm2d())
        _show2d(ax_mom2, psig, r'$|\psi_g(p)|^2$  —  gerade',   self._cm2d())
        self._c_cep_mom.fig.tight_layout(); self._c_cep_mom.draw()
        
        if asym is not None and asym.shape[1] >= 2:
            # First column of asymmetry.dat is momentum, rest are CEP phases
            p_ref = asym[:,0]
            pm = p_ref <= 35.0
            mat = asym[:,1:].T
            cep = np.linspace(0, 2*np.pi, mat.shape[0]+1)
            im = ax_asym.pcolormesh(p_ref[pm], cep[:-1], mat[:,pm],
                                    cmap='RdBu_r', vmin=-1, vmax=1, shading='auto')
            self._c_cep_asym.fig.colorbar(im, ax=ax_asym, shrink=0.8)
            ax_asym.set_xlabel(r'Momentum $p$ (a.u.)'); ax_asym.set_ylabel(r'CEP $\phi$ (rad)')
            ax_asym.set_title(r'Asymmetry  $A = (L - R)\,/\,(L + R)$')
        else:
            ax_asym.text(0.5,0.5,'asymmetry.dat not found',ha='center',va='center',
                         transform=ax_asym.transAxes,color='#ff8040')
        self._c_cep_asym.fig.tight_layout(); self._c_cep_asym.draw()


    # ── Reference tab ─────────────────────────────────────────
    def _make_reference_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setSpacing(18)
        v.setContentsMargins(16, 12, 16, 16)

        # PDF button
        pdf_path = os.path.join(REF_DIR, 'Running of H2NEW 9-3-2026.pdf')
        if os.path.exists(pdf_path):
            btn = QPushButton("  Open: Running of H2NEW 9-3-2026.pdf")
            btn.setStyleSheet("font-size:12px; padding:8px 18px;")
            btn.clicked.connect(lambda: os.startfile(pdf_path))
            v.addWidget(btn)
            v.addWidget(self._divider())

        # Images in natural display order
        images = [
            ('26030705 - test5 - option1.png',
             'Option 1 — Test run: real-space |psi|^2, momentum, relaxation energy, laser field'),
            ('26030801 - Option 1 - omega 0.1 - v=0.png',
             'Option 1 — Final momentum distributions (omega=0.1, v=0, 10 field strengths, log scale)'),
            ('26030902 - Option 2 - pump-probe scan.png',
             'Option 2 — Pump-probe scan: wavepacket motion (top) + probe KE spectrum vs delay (bottom)'),
            ('26030805 - option 3 - CEP-scan.png',
             'Option 3 — CEP scan: PSIUMOM / PSIGMOM / Asymmetry A=(L-R)/(L+R)'),
        ]

        for fname, caption in images:
            path = os.path.join(REF_DIR, fname)
            if not os.path.exists(path):
                v.addWidget(QLabel(f"[missing] {fname}"))
                continue

            lbl_cap = QLabel(caption)
            lbl_cap.setStyleSheet("color:#64c8ff; font-weight:bold; font-size:12px; padding:2px 0;")
            v.addWidget(lbl_cap)

            pix = QPixmap(path)
            if not pix.isNull():
                max_w = min(pix.width(), 1200)
                pix = pix.scaledToWidth(max_w, Qt.TransformationMode.SmoothTransformation)
                lbl_img = QLabel()
                lbl_img.setPixmap(pix)
                lbl_img.setAlignment(Qt.AlignmentFlag.AlignHCenter)
                v.addWidget(lbl_img)
            else:
                v.addWidget(QLabel(f"[could not load] {fname}"))

            v.addWidget(self._divider())

        v.addStretch()
        scroll.setWidget(inner)
        return scroll


    # ── Info tab ──────────────────────────────────────────────
    def _make_info_tab(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setSpacing(10)
        v.setContentsMargins(20, 14, 20, 20)

        def _section(title, color='#64c8ff'):
            lbl = QLabel(title)
            lbl.setStyleSheet(
                f"color:{color}; font-size:14px; font-weight:bold;"
                " padding:6px 0 2px 0; border-bottom:1px solid #2e4a6a;")
            v.addWidget(lbl)

        def _body(text):
            lbl = QLabel(text)
            lbl.setWordWrap(True)
            lbl.setStyleSheet(
                "color:#c8d8e8; font-size:12px; padding:2px 0 6px 12px;"
                " line-height:160%;")
            v.addWidget(lbl)

        def _table(rows):
            """rows: list of (col1, col2) tuples."""
            html = (
                '<table style="border-collapse:collapse; width:100%;">'
            )
            for i, (k, val) in enumerate(rows):
                bg = '#1a2840' if i % 2 == 0 else '#1e3050'
                html += (
                    f'<tr style="background:{bg};">'
                    f'<td style="padding:5px 12px; color:#64c8ff; font-weight:bold;'
                    f' white-space:nowrap; vertical-align:top;">{k}</td>'
                    f'<td style="padding:5px 12px; color:#c8d8e8;">{val}</td>'
                    f'</tr>'
                )
            html += '</table>'
            lbl = QLabel(html)
            lbl.setTextFormat(Qt.TextFormat.RichText)
            lbl.setWordWrap(True)
            lbl.setStyleSheet("padding:2px 0 8px 0;")
            v.addWidget(lbl)

        # ── Title ─────────────────────────────────────────────
        title = QLabel("H2+ Wavepacket Code — WG4  |  User Guide")
        title.setStyleSheet(
            "color:#60d8d8; font-size:16px; font-weight:bold; padding:4px 0 8px 0;")
        v.addWidget(title)
        v.addWidget(self._divider())

        # ── Headline breakdown ────────────────────────────────
        _section("Plot Headline Breakdown", '#60d8d8')
        _body(
            "The plot title encodes all run parameters. "
            "Example:  25030705 - Option 1 - Test 5 - 5000x0.1, 70000x0.1, 8192x0.025, "
            "w=0.1, F=0.01, 20 cycles, v=0"
        )
        _table([
            ("25030705",    "Date: 2025-03-07, test number 5"),
            ("Option 1",    "Run mode: dissociation field-strength scan"),
            ("5000x0.1",    "nrelax = 5000 steps, dt = 0.1 a.u.  (imaginary-time relaxation)"),
            ("70000x0.1",   "nprop = 70000 steps, dt = 0.1 a.u.  (real-time propagation)"),
            ("8192x0.025",  "Grid: N = 8192 points, dx = 0.025 a.u.  (Full resolution)"),
            ("w=0.1",       "omega = 0.1 a.u.  →  photon energy ≈ 2.72 eV"),
            ("F=0.01",      "Base field amplitude = 0.01 a.u.  (each run multiplies by ivar)"),
            ("20 cycles",   "Pulse length = 20 optical cycles  (≈ 1257 a.u. ≈ 30 fs)"),
            ("v=0",         "Initial vibrational level: ground state"),
        ])

        v.addWidget(self._divider())

        # ── Source / Grid ─────────────────────────────────────
        _section("Source  (Grid Size)", '#b090ff')
        _table([
            ("Fast  (N=2048)",   "dx = 0.100 a.u.  |  span = 204.8 a.u.  |  ~1 min per field<br>"
                                 "Quick exploratory runs. Momentum peaks are broad."),
            ("Medium (N=4096)",  "dx = 0.050 a.u.  |  span = 204.8 a.u.  |  ~3 min per field<br>"
                                 "Good balance of speed and resolution."),
            ("Full  (N=8192)",   "dx = 0.025 a.u.  |  span = 204.8 a.u.  |  ~10 min per field<br>"
                                 "High resolution. Use for final/presentation results."),
        ])
        _body(
            "dx is updated automatically when you switch profile. "
            "The grid must be large enough that the wavefunction is absorbed before reaching "
            "the boundary (absorbing boundary starts at index N-200)."
        )

        v.addWidget(self._divider())

        # ── Grid parameters ───────────────────────────────────
        _section("Grid Parameters", '#b090ff')
        _table([
            ("dt",  "Time step in atomic units (a.u.).<br>"
                    "Controls how finely time is sliced during propagation.<br>"
                    "Smaller = more accurate but slower. Typical: 0.05 – 0.20 a.u.<br>"
                    "Stability condition: dt / (2 × mu × dx²) must be small."),
            ("dx",  "Spatial grid step in atomic units.<br>"
                    "Spacing between adjacent grid points in internuclear distance R.<br>"
                    "Determines momentum resolution: dp ~ 2π / (N × dx).<br>"
                    "Set automatically with the Source profile."),
        ])

        v.addWidget(self._divider())

        # ── Laser Pulse parameters ────────────────────────────
        _section("Laser Pulse Parameters", '#ff9060')
        _table([
            ("field",   "Peak electric field amplitude (a.u.).<br>"
                        "1 a.u. = 5.14 × 10¹¹ V/m  ≈  3.51 × 10¹⁶ W/cm².<br>"
                        "In Option 1: base value. Run k uses F = field × k.<br>"
                        "Typical range for perturbative dissociation: 0.005 – 0.05 a.u."),
            ("omega",   "Laser angular frequency (a.u.).<br>"
                        "Photon energy = omega × 27.2 eV.<br>"
                        "omega = 0.1 → photon energy ≈ 2.72 eV.<br>"
                        "Sets peak spacing in momentum spectrum: each extra photon shifts peak by omega."),
            ("phi",     "Carrier-envelope phase (CEP) in radians.<br>"
                        "phi = 0: sine pulse (field = 0 at envelope center).<br>"
                        "phi = π/2: cosine pulse (field maximum at center).<br>"
                        "Only matters for few-cycle pulses. Used in Option 3 (CEP scan)."),
            ("cycles",  "Number of optical cycles in the pulse.<br>"
                        "Pulse duration = cycles × 2π / omega (a.u.).<br>"
                        "20 cycles, omega=0.1 → duration ≈ 1257 a.u. ≈ 30 fs.<br>"
                        "nprop must cover: delay + duration + margin."),
            ("delay",   "Time before pulse center (a.u.).<br>"
                        "The pulse envelope is centered at t = delay.<br>"
                        "3000 a.u. ≈ 73 fs. After the pulse ends, the spectrum freezes."),
        ])

        v.addWidget(self._divider())

        # ── Propagation parameters ────────────────────────────
        _section("Propagation Parameters", '#50e880')
        _table([
            ("nrelax",  "Imaginary-time relaxation steps.<br>"
                        "Finds the ground vibrational state before the pulse starts.<br>"
                        "Each step damps excited components exponentially.<br>"
                        "2500 steps is enough for v=0. Watch the relaxation energy curve flatten.<br>"
                        "Increase to 5000 for higher vibrational states (v ≥ 3)."),
            ("nprop",   "Real-time propagation steps.<br>"
                        "Total time = nprop × dt (a.u.).<br>"
                        "35000 × 0.2 = 7000 a.u.  (may be too short for delay=3000, 20 cycles).<br>"
                        "Required: nprop × dt > delay + cycles × 2π/omega.<br>"
                        "For omega=0.1, 20 cycles, delay=3000 → need ~9300 a.u. → use nprop ≥ 50000."),
        ])

        v.addWidget(self._divider())

        # ── Option 1 parameters ───────────────────────────────
        _section("Option 1 Parameters  (Dissociation)", '#64c8ff')
        _table([
            ("nfields",       "Number of field strengths to compute.<br>"
                              "Run k uses F = field × k  (k = 1 to nfields).<br>"
                              "Example: field=0.005, nfields=10 → scans 0.005, 0.010, ..., 0.050 a.u.<br>"
                              "Runtime scales linearly with nfields."),
            ("ivselect (v)",  "Starting vibrational level of H2+.<br>"
                              "v=0: ground state (most tightly bound, standard choice).<br>"
                              "v=1,2,...: excited levels (higher energy, dissociate more easily).<br>"
                              "The code runs nrelax extra relaxation steps per level to find each state."),
        ])

        v.addWidget(self._divider())

        # ── Output parameters ─────────────────────────────────
        _section("Output Parameters", '#7090b0')
        _table([
            ("Quick  —  final spectra only",       "Writes only the final momentum distributions (psig/umom_final.dat).<br>"
                                                   "Fast run, small files. Momentum Distributions tab works.<br>"
                                                   "Real-space Evolution and Momentum Evolution tabs will show 'not found'."),
            ("Full   —  + wavefunction snapshots", "Also saves psig1.dat, psiu1.dat, psigmom1.dat, psiumom1.dat every 100 steps.<br>"
                                                   "All three sub-tabs in Option 1 are populated after the run.<br>"
                                                   "Files can be 50–200 MB for N=8192. Use for final results."),
        ])

        v.addWidget(self._divider())

        _section("Storage &amp; Runtime by Grid", '#7090b0')
        _table([
            ("Fast  (N=2048)<br>dx=0.100 a.u.",
             "<b>Quick mode:</b> ~2 MB total (psig/umom_final.dat only).<br>"
             "<b>Full mode:</b> ~15–25 MB (psig1, psiu1, psigmom1, psiumom1 + finals).<br>"
             "<b>Runtime:</b> ~1 min per field strength.<br>"
             "Momentum peaks are broad. Good for fast parameter scans."),
            ("Medium (N=4096)<br>dx=0.050 a.u.",
             "<b>Quick mode:</b> ~4 MB total.<br>"
             "<b>Full mode:</b> ~50–80 MB.<br>"
             "<b>Runtime:</b> ~3–5 min per field strength.<br>"
             "Peaks are sharper. Best balance of speed and quality."),
            ("Full   (N=8192)<br>dx=0.025 a.u.",
             "<b>Quick mode:</b> ~8 MB total.<br>"
             "<b>Full mode:</b> ~150–250 MB per field strength.<br>"
             "<b>Runtime:</b> ~10–15 min per field strength.<br>"
             "Highest momentum resolution. Use for final/presentation runs."),
        ])

        v.addStretch()
        scroll.setWidget(inner)
        return scroll


# ══════════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 11))
    win = H2GUI()
    win.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
