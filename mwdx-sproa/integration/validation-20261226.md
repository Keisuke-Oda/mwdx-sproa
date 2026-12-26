# Preliminary validation 2026-12-26 / 予備検証
Source: Claude PDF p.133–134 and follow-up review p.2–4. No production changes.

## Synthetic (60 s, 30 trials per cell)
Six tones: +239, -197, -895, +584, -110, -79 mHz; first four C/N0 30,28,24,24 dBHz.
Complex white noise with E|n|² = fs, unit two-sided PSD; random independent carrier phases,
paired across 10 Sa/s methods (5 Sa/s samples use independent noise).
Success: each of the two target frequencies has a distinct estimate within 8 mHz.
At target C/N0 18 dBHz:

| Mode | Order 7 | 9 | 11 | 12 |
|---|---:|---:|---:|---:|
| 10 Sa/s, 64 rows (legacy algorithm; >7 experimental only) | 19/30 | 15/30 | 11/30 | 12/30 |
| 10 Sa/s, L=200 | 29/30 | 27/30 | 29/30 | 28/30 |
| 5 Sa/s, L=100 | 30/30 | 30/30 | 29/30 | 30/30 |

100 noise-only windows at 5 Sa/s: frequency consensus only 4.91 candidates/window;
PSD-derived amplitude screen 0.09/window (before temporal continuity).
Not a calibrated false-alarm probability.
FIR numerical response: min/max within ±2Hz -0.000163/+0.000333 dB;
peak stopband >=2.5Hz -89.15 dB at 100 Sa/s.

## Real IQ (private files retained on PC193)
Same selected 60s windows, 30s step, shared 12s edge exclusions in each 30min file.
Legacy=10 Sa/s, L=64. Precision=5 Sa/s, L=100, DC subtraction off.
594 kHz 2026-12-15 06:00–07:00 JST, home receiver, center 593.900 kHz,
mixed +100 Hz. 116 windows, principal pole difference (precision minus legacy)
median -0.040/-1.373 mHz per half-hour, 95th percentile of absolute differences
7.857/7.970 mHz. Dominant selection uses maximum residue; may switch identity.
Do not claim mHz-level equivalence for the precision algorithm.
630 kHz 2026-12-26 04:00–05:00 JST, uncorrected offsets -110/-79 mHz.
Order 7: 0/116 legacy vs 17/116 precision. Precision order 9: 41/116,
11: 58/116, 12: 67/116. Criterion ±8 mHz for both, not a confirmed station.
Changing the rate and L jointly prevents attributing all effects to L alone.
Residuals are evaluated in different band-limited streams, not directly comparable.

The existing deterministic two-carrier example passed, including 0.017 mHz maximum
error with its seeded noise example. No changes to observation jobs.
The before/after real CSVs are private, not in GitHub. They include full fitted
in-band candidates, support before temporal filtering and midpoint timestamps.
Claude independent review, live UI/API testing, and production deployment remain pending.

## Additional staging checks
Original VPS analysis.py and original GitHub sproa.py compared to patched analysis.py
and changed sproa.py on the VPS demo WAV: complete returned dictionaries equal for
legacy mode at 3 s (48 windows), 30 s (4 windows), 60 s (3 windows), multi-order 1–7.
Precision 60 s / 5 Sa/s / 100 rows / order 1–12: 3 windows returned; optional DC-on path
executed successfully. Four core unit tests passed. Remote analysis-settings parsing
was exercised with mocked capture dependencies (no live capture); HTML field checks
and JavaScript syntax check passed. Browser interaction was not tested because the
local Chromium executable was unavailable. No production restart or deployment.

## Claude independent review and interpretation revision (2026-12-26)
Claude independently reproduced 630 kHz precision counts 17/41/58/67 of 116
windows (orders 7/9/11/12), and found 0/116 for six control pairs. Core legacy
outputs matched in 400/400 random trials. In 594 kHz the source frequency varied
(median 11.8, max 51 mHz/min), and the dominant pole can switch under a stationary
multi-pole fit. A single drifting/fading source can produce multiple stable
estimated components; agreement is not source identification.

The revised draft marks possible splitting within 30 mHz of a >=2x stronger
midpoint residue in the same order/window. This provisional amplitude ratio
is not a validated discriminator, and the warning does not reject poles or
change numerical estimation. Unit tests include a deterministic single-source
chirp and distance/amplitude/order checks. CSV retains all fitted poles and
includes the flag in precision mode only. Still pending: real browser interaction,
VPS concurrent-load checks, SVD sharing, and direct real-IQ evaluation of the
warning including false positives/negatives. No production deployment.
