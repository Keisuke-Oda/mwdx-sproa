"""Experimental opt-in SPROA helpers; no changes to default legacy mode."""
from dataclasses import dataclass
import numpy as np
from sproa import matrix_pencil

MAX_ORDER = 12
MAX_ROWS = 400
MAX_MATRIX_ELEMENTS = 500_000

def choose_rows(n: int, order: int, manual: int | None = None) -> int:
    """Choose rows from the *post-decimation* sample count; reject oversized jobs."""
    rows = min(n // 3, MAX_ROWS) if manual is None else manual
    if not isinstance(rows, int) or not isinstance(order, int) or not 1 <= order <= MAX_ORDER:
        raise ValueError("invalid order or rows")
    if not order < min(rows, n - rows) or rows > MAX_ROWS or rows * (n-rows) > MAX_MATRIX_ELEMENTS:
        raise ValueError("pencil dimensions exceed precision limits")
    return rows

def narrow_5hz(samples_100hz):
    """100 -> 5 Sa/s, low-pass with 2 Hz passband. Requires >=8 s edge context."""
    from scipy.signal import firwin, resample_poly
    taps = firwin(1601, 2.25, fs=100, window=("kaiser", 8.6))
    return resample_poly(samples_100hz, 1, 20, window=taps)

def fit_precision(samples, fs, order, rows=None):
    samples = np.asarray(samples)
    return matrix_pencil(samples, fs, order, choose_rows(len(samples), order, rows),
                         discard_invalid=True)

@dataclass(frozen=True)
class StablePole:
    frequency_hz: float
    orders: tuple
    spread_hz: float
    support: float
    median_amplitude: float

def consensus(fits, *, eligible_orders=range(6,13), tolerance_hz=0.005,
              min_support=0.5, min_amplitude=0.0):
    """Frequency-only candidate annotation; not evidence of a real station.
    Count each order once; denominator includes attempted eligible orders, even failures.
    Complete-link diameter <= tolerance prevents bridging adjacent components.
    Absolute amplitude threshold has caller's IQ units (not a calibrated C/N0).
    """
    eligible = set(eligible_orders)
    if not eligible or not 0 < min_support <= 1 or tolerance_hz <= 0 or min_amplitude < 0:
        raise ValueError("invalid consensus thresholds")
    points = sorted((float(f), int(o), float(abs(a)))
                    for o,r in fits.items() if o in eligible and r is not None
                    for f,a in zip(r.beta_iq_hz,r.residues)
                    if np.isfinite(f) and np.isfinite(a) and abs(a) >= min_amplitude and abs(f)<=2)
    clusters = []
    for point in points:
        if not clusters or point[0]-clusters[-1][0][0] > tolerance_hz:
            clusters.append([])
        clusters[-1].append(point)
    out = []
    for c in clusters:
        midpoint = np.median([p[0] for p in c])
        unique = {o:min((p for p in c if p[1]==o),key=lambda p:abs(p[0]-midpoint))
                  for o in set(p[1] for p in c)}
        support = len(unique)/len(eligible)
        if support >= min_support:
            values = list(unique.values())
            freqs = [p[0] for p in values]
            out.append(StablePole(float(np.median(freqs)),tuple(sorted(unique)),
                                  max(freqs)-min(freqs),support,
                                  float(np.median([p[2] for p in values]))))
    return out

def noise_density(samples, fs):
    """Robust two-sided PSD proxy in 1.25–1.65 Hz side regions, IQ units²/Hz.
    A contaminated reference band can bias this estimate; not calibrated dBHz.
    """
    x = np.asarray(samples)
    w = np.hanning(len(x))
    f = np.fft.fftfreq(len(x), 1/fs)
    mask = (abs(f) >= 1.25) & (abs(f) <= 1.65)
    if not np.any(mask):
        raise ValueError("insufficient noise reference bins")
    psd = abs(np.fft.fft(x*w))**2 / (fs*np.sum(w*w))
    return float(np.median(psd[mask]) / np.log(2))

def stable_candidates(samples, fs, fits, *, eligible_orders=range(6,13), factor=6):
    """Experimental screening, not a station identification or false-alarm probability."""
    threshold = np.sqrt(factor * noise_density(samples, fs) / (len(samples)/fs))
    return consensus(fits, eligible_orders=eligible_orders, min_amplitude=threshold)

def adjacent_candidates(current, previous, following, *, tolerance_hz=0.005):
    """Require a matching candidate in an immediately adjacent valid window.
    Caller must check actual timestamps and never bridge missing windows.
    """
    return [p for p in current if any(abs(p.frequency_hz-q.frequency_hz)<=tolerance_hz
                                     for q in [*previous,*following])]


# Provisional warning only: never changes or removes estimated poles.
SPLIT_DISTANCE_MHZ = 30.0
SPLIT_AMPLITUDE_RATIO = 0.5

def possible_split_flags(poles, *, default_order):
    """Flag weaker nearby poles in the same window and model order.

    A positive flag is not proof of splitting; a negative flag does not prove
    independent sources. The amplitude ratio is based on midpoint residues.
    """
    flags = []
    for pole in poles:
        f, a = pole["offset_mhz"], pole["residue_abs"]
        order = pole.get("model_order", default_order)
        flags.append(any(
            other.get("model_order", default_order) == order
            and 0 < abs(other["offset_mhz"] - f) <= SPLIT_DISTANCE_MHZ
            and other["residue_abs"] > 0
            and a <= SPLIT_AMPLITUDE_RATIO * other["residue_abs"]
            for other in poles
        ))
    return flags
