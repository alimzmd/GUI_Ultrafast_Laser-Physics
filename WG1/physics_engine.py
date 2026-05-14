"""
Physics engine for Br2 vibrational wavepacket simulation.
Pure Python/NumPy reimplementation of wp.for (professor's Fortran code).
No scipy required.
"""

import warnings
import numpy as np

# suppress the Numerov overflow/NaN warnings that come from
# large potential values far outside the classically allowed region
warnings.filterwarnings('ignore', category=RuntimeWarning)


# ─────────────────────────────────────────────────────────────
#  Numerov / BWAVE solver  (mirrors BWAVE subroutine in wp.for)
# ─────────────────────────────────────────────────────────────

def _numerov_single(V, N, H, FAC, E):
    """
    Run one Numerov integration for energy E.
    Returns wavefunction array Y (length N+2).
    """
    Y = np.zeros(N + 2)

    # find classical turning points
    JMIN = 1
    JMAX = N + 1
    for j in range(1, N - 23):
        if JMIN == 1 and V[j + 25] <= E:
            JMIN = j
            break
    for jinv in range(26, N + 2):
        j = N + 27 - jinv
        if JMAX == N + 1 and j >= 25 and V[j - 25] <= E:
            JMAX = j
            break

    if JMIN >= JMAX:
        return Y

    # boundary conditions
    Y[JMIN] = 0.0
    Y[JMIN + 1] = 1.0 - FAC * H * H * (V[JMIN + 1] - E)

    vj = V[JMAX] - E
    vjm1 = V[JMAX - 1] - E
    if vj > 0 and vjm1 > 0:
        Y[JMAX] = 1.0 - FAC * H * H * vj
        try:
            Y[JMAX - 1] = (1.0 - FAC * H * H * vjm1) * np.exp(
                np.sqrt(FAC) * (
                    np.sqrt(abs(vj)) * (JMAX * H + 2.0) -
                    np.sqrt(abs(vjm1)) * ((JMAX - 1) * H + 2.0)
                )
            )
        except Exception:
            Y[JMAX - 1] = Y[JMAX]
    else:
        Y[JMAX] = 0.0
        Y[JMAX - 1] = 1e-10

    # inward integration — find matching point M
    M = 0
    Y[JMAX - 2] = H * H * Y[JMAX - 1] * (
        1.0 / H / H + FAC * (V[JMAX - 1] - E) /
        (1.0 - FAC * H * H * (V[JMAX - 1] - E) / 12.0)
    ) if abs(1.0 - FAC * H * H * (V[JMAX - 1] - E) / 12.0) > 1e-15 else 0.0

    _YMAX = 1.0e100   # clamp to prevent float overflow blowing up

    for jinv in range(JMIN + 1, JMAX - 2):
        j = JMIN + JMAX - 2 - jinv
        if M != 0:
            break
        denom = 1.0 - FAC * H * H * (V[j + 1] - E) / 12.0
        if abs(denom) < 1e-15:
            continue
        val = Y[j + 1] * (2.0 + FAC * H * H * (V[j + 1] - E) / denom) - Y[j + 2]
        if not np.isfinite(val):
            break
        Y[j] = np.clip(val, -_YMAX, _YMAX)
        if abs(Y[j]) <= abs(Y[j + 1]):
            M = j

    if M == 0:
        M = JMIN + 1

    if Y[M] == 0.0:
        M = M + 1

    # normalise inward part
    ym = Y[M]
    for j in range(M, JMAX + 1):
        Y[j] = Y[j] / ym if abs(ym) > 1e-300 else 0.0

    # outward integration
    for j in range(JMIN + 2, M + 1):
        denom = 1.0 - FAC * H * H * (V[j - 1] - E) / 12.0
        if abs(denom) < 1e-15:
            continue
        val = Y[j - 1] * (2.0 + FAC * H * H * (V[j - 1] - E) / denom) - Y[j - 2]
        if not np.isfinite(val):
            break
        Y[j] = np.clip(val, -_YMAX, _YMAX)

    ym = Y[M]
    for j in range(JMIN + 1, M + 1):
        Y[j] = Y[j] / ym if abs(ym) > 1e-300 else 0.0

    # energy correction (Newton step)
    SUM = 0.0
    for j in range(JMIN + 1, JMAX):
        d = 1.0 - FAC * H * H * (V[j] - E) / 12.0
        if abs(d) > 1e-15:
            SUM += (Y[j] / d) ** 2

    return Y, M, SUM, JMIN, JMAX


def bwave(V, R, N, H, MURED, n_levels, E_start, OMEU_start, EPS, ITMAX):
    """
    Calculate bound-state wavefunctions using Cooley-Numerov algorithm.
    Mirrors BWAVE subroutine from wp.for exactly.

    Returns:
        energies : array of eigenvalues (cm-1)
        psi      : array of normalised wavefunctions, shape (n_levels, N+2)
    """
    FAC = MURED / 16.86

    energies = []
    wavefunctions = []

    E = E_start
    OMEU = OMEU_start
    VIBC = 0   # vibrational level counter (how many found)
    VIB = 0    # current quantum number being searched
    IT = 0

    while VIBC < n_levels:
        # ---- single Numerov pass ----
        try:
            result = _numerov_single(V, N, H, FAC, E)
        except Exception:
            E += OMEU
            IT = 0
            continue

        if len(result) != 5:
            E += OMEU
            IT = 0
            continue

        Y, M, SUM, JMIN, JMAX = result

        if SUM < 1e-30:
            E += OMEU
            IT = 0
            continue

        # energy correction
        num = (-Y[M - 1] + 2.0 * Y[M] - Y[M + 1]) / (H * H * FAC) + V[M] - E
        DE = num / SUM
        E = E + DE
        IT += 1

        if abs(DE) > EPS:
            if IT < ITMAX:
                continue
            else:
                # not converged — skip, try next energy
                E += OMEU
                IT = 0
                continue

        # ---- converged: determine quantum number ----
        NO = 0
        INO = 0
        for i0 in range(JMIN + 1, JMAX + 1):
            if abs(Y[i0]) <= abs(Y[i0 - 1]) and INO == 0:
                NO += 1
                INO = 1
            elif abs(Y[i0]) > abs(Y[i0 - 1]) and INO == 1:
                INO = 0

        if n_levels == 1:
            pass
        elif NO == VIB + 1:
            pass
        elif NO > VIB + 1 and VIB > 0:
            E += energies[-1] / 2.0
            IT = 0
            continue
        elif NO > VIB + 1 and VIB == 0:
            E -= OMEU / 4.0
            IT = 0
            continue
        elif NO < VIB + 1:
            E += OMEU
            IT = 0
            continue

        # ---- store normalised wavefunction ----
        if VIBC > 0:
            OMEU = (E - energies[-1])

        VIB += 1
        VIBC += 1

        # normalise
        psi = np.zeros(N + 2)
        norm_sum = SUM
        for j in range(JMIN + 1, JMAX + 1):
            d = 1.0 - FAC * H * H * (V[j] - E) / 12.0
            if abs(d) > 1e-15 and norm_sum > 1e-30:
                psi[j] = Y[j] / d / np.sqrt(norm_sum) * np.sqrt((N + 1) * H)

        energies.append(E)
        wavefunctions.append(psi.copy())

        if VIBC >= n_levels:
            break

        E += OMEU
        IT = 0

    return np.array(energies), np.array(wavefunctions)


# ─────────────────────────────────────────────────────────────
#  Cooley-Tukey FFT  (mirrors four1 subroutine in wp.for)
# ─────────────────────────────────────────────────────────────

def _four1(data, nn, isign):
    """
    In-place FFT, exactly mirroring the four1 subroutine from Numerical Recipes.
    data: flat array of length 2*nn (alternating real/imag)
    """
    n = 2 * nn
    j = 1
    i = 1
    while i <= n - 1:
        if j > i:
            data[j - 1], data[i - 1] = data[i - 1], data[j - 1]
            data[j], data[i] = data[i], data[j]
        m = n // 2
        while m >= 2 and j > m:
            j -= m
            m //= 2
        j += m
        i += 2

    mmax = 2
    while n > mmax:
        istep = 2 * mmax
        theta = 6.28318530717959 / (isign * mmax)
        wpr = -2.0 * np.sin(0.5 * theta) ** 2
        wpi = np.sin(theta)
        wr = 1.0
        wi = 0.0
        for m in range(1, mmax, 2):
            for i in range(m, n + 1, istep):
                j = i + mmax
                tempr = wr * data[j - 1] - wi * data[j]
                tempi = wr * data[j] + wi * data[j - 1]
                data[j - 1] = data[i - 1] - tempr
                data[j] = data[i] - tempi
                data[i - 1] += tempr
                data[i] += tempi
            wtemp = wr
            wr = wr * wpr - wi * wpi + wr
            wi = wi * wpr + wtemp * wpi + wi
        mmax = istep
    return data


# ─────────────────────────────────────────────────────────────
#  Main simulation   (mirrors main program in wp.for)
# ─────────────────────────────────────────────────────────────

def run_simulation(params, progress_callback=None):
    """
    Run the full Br2 pump-probe wavepacket simulation.

    params: dict with all physical parameters
    progress_callback: optional callable(percent, message)

    Returns dict with all results.
    """

    def progress(pct, msg):
        if progress_callback:
            progress_callback(pct, msg)

    # ── unpack parameters ──────────────────────────────────────
    RMIN   = params['RMIN']
    RMAX   = params['RMAX']
    N      = params['N']
    EPS    = params['EPS']
    ITMAX  = params['ITMAX']
    VMU    = params['VMU']
    VML    = params['VML']
    MURED  = params['MURED']

    DISSB  = params['DISSB']
    ALPHAB = params['ALPHAB']
    REB    = params['REB']
    TEB    = params['TEB']
    DISSI  = params['DISSI']
    ALPHAI = params['ALPHAI']
    REI    = params['REI']
    TEI    = params['TEI']

    BANDB  = params['BANDB']
    WAVEB  = params['WAVEB']
    BANDI  = params['BANDI']
    WAVEI  = params['WAVEI']
    TMAX   = params['TMAX']
    NSTEP  = params['NSTEP']
    TEMP   = params['TEMP']

    H = (RMAX - RMIN) / (N + 1)
    FREQB = 1.0e7 / WAVEB
    FREQI = 2.0e7 / WAVEI

    # NFOUR must be power of 2 <= NSTEP  (mirrors lines 104-107)
    RNSTEP = float(NSTEP)
    IFOUR = int(np.log(RNSTEP) / np.log(2.0))
    NFOUR = 2 ** IFOUR

    # ── spatial grid ──────────────────────────────────────────
    R = np.array([RMIN + i * H for i in range(N + 2)])

    # ── Morse potentials ──────────────────────────────────────
    progress(2, "Building Morse potentials...")
    ULO = TEB  + DISSB * (1.0 - np.exp(-ALPHAB * (R - REB))) ** 2
    UUP = TEI  + DISSI * (1.0 - np.exp(-ALPHAI * (R - REI))) ** 2

    OMINLO = float(np.min(ULO))
    OMINUP = float(np.min(UUP))

    # ── B-state wavefunctions ─────────────────────────────────
    progress(5, "Solving B-state wavefunctions (Cooley-Numerov)...")
    E_start_lo = OMINLO + 150.0 / 2.0
    EL, PSL = bwave(ULO, R, N, H, MURED, VML, E_start_lo, 150.0, EPS, ITMAX)

    progress(25, f"B-state: found {len(EL)} levels")

    # ── Ionic state wavefunctions ─────────────────────────────
    progress(28, "Solving ionic state wavefunctions...")
    E_start_up = OMINUP + 200.0 / 2.0
    EU, PSU = bwave(UUP, R, N, H, MURED, VMU, E_start_up, 200.0, EPS, ITMAX)

    progress(50, f"Ionic state: found {len(EU)} levels")

    n_lo = len(EL)
    n_up = len(EU)

    if n_lo == 0 or n_up == 0:
        raise RuntimeError("No bound states found — check Morse potential parameters.")

    # ── Franck-Condon factors ─────────────────────────────────
    progress(52, "Computing Franck-Condon factors...")
    FCF = np.zeros((n_lo, n_up))
    for i in range(n_lo):
        for j in range(n_up):
            FCF[i, j] = float(np.sum(PSL[i] * PSU[j]))  # discrete overlap, mirrors wp.for

    # ── B-state population (pump excitation) ──────────────────
    progress(55, "Computing B-state population (POPB)...")
    POPB = np.zeros(n_lo)
    for i in range(n_lo):
        POPB[i] = FCF[i, 0] * np.exp(-((EL[i] - FREQB) ** 2 / BANDB ** 2))

    # ── Ionic coupling coefficients ───────────────────────────
    progress(57, "Computing ionic coupling (COEF)...")
    COEF = np.zeros(n_lo)
    for i in range(n_lo):
        for j in range(n_up):
            COEF[i] += FCF[i, j] * np.exp(
                -((EU[j] - FREQI - EL[i]) ** 2 / BANDI ** 2)
            )

    # ── PREF and active level range ───────────────────────────
    PREF = COEF * POPB

    PMAX = float(np.max(np.abs(PREF))) if np.any(PREF != 0) else 1.0
    IPEAK = int(np.argmax(np.abs(PREF)))

    IMIN = 0
    for i in range(IPEAK + 1):
        if abs(PREF[i]) < PMAX / 1e6 and IMIN == i - 1:
            IMIN = i

    IMAX = n_lo - 1
    for i in range(n_lo - 1, IPEAK - 1, -1):
        if abs(PREF[i]) < PMAX / 1e6 and IMAX == i + 1:
            IMAX = i

    # ── Angular frequencies (rad/fs) ─────────────────────────
    OM = np.zeros(n_lo)
    for i in range(n_lo):
        OM[i] = 8.0 * np.arctan(1.0) * 3.0e-5 * (EL[i] - EL[IMIN])

    # ── Beat pattern ─────────────────────────────────────────
    progress(60, "Computing beat pattern...")
    TSTEP = TMAX / NSTEP
    BEAT = np.zeros(NSTEP + 60 + 1)   # extra padding for convolution

    for J in range(NSTEP + 1):
        TIME = J * TSTEP
        B1 = 0.0
        B2 = 0.0
        for i in range(IMIN, min(IMAX + 1, n_lo)):
            B1 += PREF[i] * np.cos(OM[i] * TIME)
            B2 += PREF[i] * np.sin(OM[i] * TIME)
        BEAT[J] = B1 ** 2 + B2 ** 2

    BEATMAX = float(np.max(BEAT[:NSTEP + 1]))
    if BEATMAX < 1e-30:
        BEATMAX = 1.0

    progress(75, "Convolving with laser pulse...")

    # ── Convolution with Gaussian pulse ──────────────────────
    CONV = np.array([np.exp(-(k * TSTEP / TEMP) ** 2) for k in range(-30, 31)])

    # zero-pad edges (mirrors wp.for lines 262-267)
    for i in range(-30, 1):
        BEAT[max(0, NSTEP + i)] = 0.0
    for i in range(NSTEP + 1, NSTEP + 31):
        BEAT[i] = 0.0

    wave_time = np.zeros(NSTEP + 1)
    wave_signal = np.zeros(NSTEP + 1)

    for J in range(NSTEP + 1):
        BCONV = 0.0
        for k_idx, k in enumerate(range(-30, 31)):
            idx = J + k
            if 0 <= idx < len(BEAT):
                BCONV += BEAT[idx] * CONV[k_idx]
        wave_time[J] = TSTEP * J
        wave_signal[J] = BCONV / BEATMAX

    progress(85, "Computing FFT power spectrum...")

    # ── Hanning window + FFT  (mirrors lines 277-294) ─────────
    dat = np.zeros(2 * NFOUR + 2)
    for i in range(1, NFOUR + 1):
        beat_i = BEAT[i] if i < len(BEAT) else 0.0
        window = 1.0 - np.cos(2.0 * 3.1415 * i / (NFOUR - 1))
        dat[2 * i - 1] = beat_i * window   # real part
        dat[2 * i] = 0.0                    # imaginary part

    dat = _four1(dat, NFOUR, 1)

    fft_freq = np.zeros(NFOUR)
    fft_power = np.zeros(NFOUR)
    for i in range(1, NFOUR + 1):
        SPECR = dat[2 * i - 1]
        SPECI = dat[2 * i]
        fft_power[i - 1] = np.sqrt(SPECR ** 2 + SPECI ** 2)
        fft_freq[i - 1] = 1.0 / NFOUR / 3.0e-5 / TSTEP * i

    progress(98, "Done.")

    return {
        # spatial grid
        'R': R,
        'ULO': ULO,
        'UUP': UUP,
        # wavefunctions
        'EL': EL,
        'EU': EU,
        'PSL': PSL,
        'PSU': PSU,
        # populations
        'POPB': POPB,
        'COEF': COEF,
        'PREF': PREF,
        'IMIN': IMIN,
        'IMAX': IMAX,
        # time domain
        'wave_time': wave_time,
        'wave_signal': wave_signal,
        'TSTEP': TSTEP,
        # frequency domain
        'fft_freq': fft_freq,
        'fft_power': fft_power,
        'NFOUR': NFOUR,
        # derived
        'FREQB': FREQB,
        'FREQI': FREQI,
    }


# ─────────────────────────────────────────────────────────────
#  Default parameters  (exact values from wp.for)
# ─────────────────────────────────────────────────────────────

DEFAULT_PARAMS = {
    # Grid
    'RMIN':   2.0,
    'RMAX':   7.0,
    'N':      1000,
    'EPS':    0.005,
    'ITMAX':  50,
    'VMU':    25,
    'VML':    25,
    'MURED':  126.9044 / 2.0,
    # B-state Morse
    'DISSB':  4381.5,
    'ALPHAB': 1.8431,
    'REB':    3.0247,
    'TEB':    15769.01,
    # Ionic state Morse
    'DISSI':  11210.5,
    'ALPHAI': 2.0808,
    'REI':    2.591,
    'TEI':    75097.87,
    # Laser & timing
    'BANDB':  500.0,
    'WAVEB':  581.0,
    'BANDI':  500.0,
    'WAVEI':  345.0,
    'TMAX':   60000.0,
    'NSTEP':  10000,
    'TEMP':   100.0,
}
