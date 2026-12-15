"""Generate reproducible narrowband IQ and verify its fitted carrier parameters."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np

from sproa import matrix_pencil


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--save-iq", type=Path, help="save synthetic IQ and metadata as NPZ")
    args = parser.parse_args()

    fs_hz = 10.0
    iq_reference_hz = 594_000.0
    nominal_hz = 594_000.0
    beta_hz = np.array([-0.140, 0.060])
    sigma_s = np.array([0.0, -0.014])
    residues = np.array([0.72, 0.08]) * np.exp(1j * np.array([0.2, -0.7]))
    duration_samples = 300
    time_s = (np.arange(duration_samples) - (duration_samples - 1) / 2) / fs_hz
    iq = np.exp(np.outer(time_s, sigma_s + 2j * np.pi * beta_hz)) @ residues

    result = matrix_pencil(iq, fs_hz, order=2)
    np.testing.assert_allclose(result.beta_iq_hz, beta_hz, atol=1e-9, rtol=0)
    np.testing.assert_allclose(result.sigma_per_second, sigma_s, atol=1e-9, rtol=0)
    np.testing.assert_allclose(result.residues, residues, atol=1e-9, rtol=0)
    np.testing.assert_allclose(result.ga, [1.0, 1 / 9], atol=1e-9, rtol=0)
    if result.relative_residual > 1e-9:
        raise AssertionError("relative reconstruction residual exceeded tolerance")

    rng = np.random.default_rng(594)
    noise = 0.001 * (rng.standard_normal(iq.size) + 1j * rng.standard_normal(iq.size))
    noisy_result = matrix_pencil(iq + noise, fs_hz, order=2)
    np.testing.assert_allclose(noisy_result.beta_iq_hz, beta_hz, atol=0.001, rtol=0)

    if args.save_iq:
        np.savez(
            args.save_iq, iq=iq, fs_hz=fs_hz, iq_reference_hz=iq_reference_hz,
            nominal_broadcast_hz=nominal_hz, beta_iq_hz=beta_hz,
            sigma_per_second=sigma_s, residues=residues,
        )

    for beta, sigma, residue, ga in zip(
        result.beta_nominal_hz(iq_reference_hz, nominal_hz),
        result.sigma_per_second, result.residues, result.ga, strict=True,
    ):
        print(f"{beta * 1000:+.3f} mHz  sigma={sigma:+.5f}/s  |a|={abs(residue):.5f}  ga={ga:.5f}")
    print(f"相対再構成残差 {result.relative_residual:.3e}")
    print(f"合成雑音ありの最大偏差誤差 {1000 * np.max(np.abs(noisy_result.beta_iq_hz - beta_hz)):.3f} mHz")


if __name__ == "__main__":
    main()
