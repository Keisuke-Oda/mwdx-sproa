"""Estimate complex poles and residues from one narrowband IQ window."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PencilResult:
    poles: np.ndarray
    beta_iq_hz: np.ndarray
    sigma_per_second: np.ndarray
    residues: np.ndarray
    relative_residual: float
    singular_values: np.ndarray

    @property
    def ga(self) -> np.ndarray:
        amplitudes = np.abs(self.residues)
        return amplitudes / amplitudes.max()

    def beta_nominal_hz(self, iq_reference_hz: float, nominal_broadcast_hz: float) -> np.ndarray:
        return self.beta_iq_hz + (iq_reference_hz - nominal_broadcast_hz)


def matrix_pencil(samples: np.ndarray, fs_hz: float, order: int, pencil_rows: int | None = 64, *, discard_invalid: bool = False) -> PencilResult:
    """Fit a fixed model order. Residues refer to the midpoint of the window."""
    iq = np.asarray(samples, dtype=complex)
    if iq.ndim != 1 or not np.isfinite(iq).all():
        raise ValueError("samples must be a finite, one-dimensional IQ array")
    if not np.isfinite(fs_hz) or fs_hz <= 0:
        raise ValueError("fs_hz must be positive and finite")
    if pencil_rows is None:
        pencil_rows = iq.size // 3
    if not isinstance(order, int) or not isinstance(pencil_rows, int):
        raise ValueError("order and pencil_rows must be integers")
    if not 1 <= order < min(pencil_rows, iq.size - pencil_rows):
        raise ValueError("order must be smaller than both Hankel dimensions")

    hankel = np.lib.stride_tricks.sliding_window_view(iq, pencil_rows + 1).T
    h0, h1 = hankel[:-1], hankel[1:]
    left, singular, right_h = np.linalg.svd(h0, full_matrices=False)
    if singular[0] == 0 or singular[order - 1] <= 1e-8 * singular[0]:
        raise ValueError("the input has insufficient numerical rank for this order")

    reduced = left[:, :order].conj().T @ h1 @ right_h[:order].conj().T
    poles = np.linalg.eigvals(reduced / singular[:order])
    valid = np.isfinite(poles) & (np.abs(poles) > 0.8) & (np.abs(poles) < 1.2)
    if discard_invalid:
        poles = poles[valid]
        if not poles.size:
            raise ValueError("no valid fitted poles")
    elif not np.all(valid):
        raise ValueError("at least one fitted pole is outside the narrowband model's range")

    exponents = np.log(poles) * fs_hz
    frequency_hz = exponents.imag / (2 * np.pi)
    time_s = (np.arange(iq.size) - (iq.size - 1) / 2) / fs_hz
    design = np.exp(np.outer(time_s, exponents))
    residues, _, rank, _ = np.linalg.lstsq(design, iq, rcond=None)
    if rank != len(poles):
        raise ValueError("the fitted components cannot be separated in the residue fit")

    sort_index = np.argsort(frequency_hz)
    relative_residual = np.linalg.norm(iq - design @ residues) / np.linalg.norm(iq)
    return PencilResult(
        poles[sort_index], frequency_hz[sort_index], exponents.real[sort_index],
        residues[sort_index], float(relative_residual), singular,
    )

