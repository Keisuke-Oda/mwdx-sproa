# Server-side integration draft / サーバー統合試作（未配備）

The checked VPS files on 2026-12-26:
- sproa.py SHA256 f7e96902fd37a44f00e069734c17272baa737387f4d2a85d358d2c79f9235f3b (identical to the main GitHub version).
- analysis.py SHA256 2b8ccc1dad6b9ae75369840ac38a627d470dd74567fe13202e76f8f33badcdcb.
- remote_sdr.py SHA256 77989bc7aac6d9f67a3d95cf4afa7248db09f0d3f33088a3fe0b2cee34aadb2f.
- index.html SHA256 838fa6ca3bd8d039e8d1f566c5605689ea930a4c1eb265b8c5b0180b7cabecd1.
- iq.js SHA256 51439ca52f3e2fee386e6a9a387aa9211c05054f0e6b174965ceaf992a410f16.
- wsgi.py SHA256 d6c99456a7fa54e2ddc1fa3e7c7ff580135ee6ae64336033c476b5478ad39264.
- Both upload and remote capture/reanalysis call analysis.analyze. The latter has additional query validation.
- Existing rates: 50 Sa/s for windows <=5 s, 10 Sa/s otherwise; actual rows min(64,N//2).
- Existing PC mode scans 1–7; single-order backend accepts 1–8.

Apply these patches ONLY in a separately copied development directory after verifying
the above hashes, along with the new sproa.py and precision.py. Never run patch against
production until all tests and Claude's independent review have passed.
The UI patch adds bilingual opt-in fields, order 9–12 markers, filtered display
and full CSV candidate metadata. The WSGI remote form-field ceiling is raised from
15 to 18 (unchanged 2048-byte body limit). No receiver connection configuration,
access credentials or capture policy is changed. Nothing has been deployed.

Experimental API:
- analysis_mode=precision; window=30,60,120 (45 also remote), step >=15 seconds.
- order=1..12, order_series=pc (upload) or series=pc (remote), optional pencil_rows.
- dc_remove=off (default), on (one receiver-baseband mean before frequency shift).
- 5 Sa/s conversion with 12 s guards each end; precision capture requests include guard duration.
- At most 1,800 window-order fits per job.
- Result carries actual rate, pencil rows, preprocessing setting, candidate support
  and neighboring-window match; existing full pole results retained.
- Frequencies within ±2 Hz are displayed; invalid-radius poles excluded in precision mode;
  numerical rank failure still produces an unavailable window/order.
- The PSD screen and adjacent-window flags are provisional; they do not establish physical identity.

Before deployment: verify bilingual UI + CSV export in a real browser, stage backend and end-to-end upload/
remote capture/reanalysis (no live receiver use until approved), test CPU and concurrent
limits, compare original 3 s/30 s outputs, test DC on/off with actual zero-frequency tones,
run Claude independent cross-check, back up and verify rollback.
Do not deploy to the production VPS before the 2026-12-27 morning observation finishes.

Independent numerical review passed (see validation summary). The revised
display uses stable estimated components, not station candidates. Possible
splitting is annotated in precision mode only (both poles within 40 mHz in the
same order/window, regardless of residue amplitude); the warning is in the numeric table, frequency plot
and CSV. No estimate is discarded. The thresholds are provisional, and a
missing warning cannot demonstrate source independence. Production remains
pending browser and load validation and the 2026-12-27 morning observation.

The single-drifting-tone vs two-stationary-tone residual comparison is a research
proposal only; validate on actual 630/594 kHz IQ before considering integration.
