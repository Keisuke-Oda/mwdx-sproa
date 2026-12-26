# MWDX SPROA

中波キャリアの狭帯域複素IQから、Matrix Pencil法で極と留数を推定する参考実装です。入力は、対象周波数を基準に帯域制限・間引きした1窓分のIQです。

## 合成IQで再現する

Python 3.10以降とNumPyを使います。この README と `sproa.py` のある `mwdx-sproa/` ディレクトリで実行してください。

```sh
python -m pip install "numpy>=1.26"
python -m examples.two_carriers --save-iq two-carriers.npz
```

594 kHzを基準とした −140 mHz、+60 mHz の2成分を合成します。複素留数の大きさは0.72と0.08です。サンプルは30秒、10複素サンプル/秒です。固定シードの雑音を加えた場合も、周波数の推定値を検証します。ここでの許容値はこの合成例の検証条件です。

## 解析結果の読み方

- `beta_iq_hz` はIQの基準周波数からの偏差です。公称周波数からの偏差は、これにIQ基準周波数と公称周波数の差を加えて求めます。
- 極の絶対値が1未満のとき、`sigma_per_second` は負です。複素留数の基準時刻は窓の中央です。
- `ga` は窓内で最大の留数振幅に対する比です。
- `relative_residual` は再構成誤差のL2ノルムを入力IQのL2ノルムで割った値です。特異値とあわせて当てはめを確認できます。
- モデル次数は呼び出し側で指定します。観測データの適切な次数や周波数精度は、信号条件と受信機の校正に依存します。

## 対応範囲

この版は狭帯域IQの1窓分の解析と、合成サンプルの生成・検証を対象とします。KiwiSDR／Web-888／PERSEUSの録音ファイル入力、帯域変換、GNSS時刻・GPSDO補正と長時間追跡は今後の統合対象です。

解析の計算手順は、印西の2地点観測で使用中のMatrix Pencil処理から切り出しました。偏差と相対留数の定義にはSPROA v0.1の仕様を反映しています。

参考文献は [Hua and Sarkar, Matrix pencil method for estimating parameters of exponentially damped/undamped sinusoids in noise](https://doi.org/10.1109/29.56027) です。


## Experimental branch: precision pencil / 精密解析（試験版）

The default call to `matrix_pencil(...)` still uses 64 rows and rejects an invalid pole.
既定の呼び出しは従来どおり。精密モードは明示的に選択します。

```python
from precision import fit_precision
result = fit_precision(iq, fs=5, order=7)
result = fit_precision(iq, fs=5, order=12, rows=100)
```

`iq` must already be band-limited, DC-corrected only if justified, and sampled at the
specified rate. With `rows=None`, the precision helper picks floor(N/3), subject to
resource bounds (400 rows, 500,000 Hankel elements). Invalid-radius poles may be
excluded before the residue fit; numerical rank failures still reject the fit.
For long windows, `narrow_5hz` provides an optional 100→5 Sa/s FIR conversion with
adequate surrounding samples to preserve ±2 Hz.

The experimental consensus helper uses orders 6–12 as the denominator, counts each
order once and requires a 5 mHz full cluster diameter and at least 50% support.
`stable_candidates` adds a noise-density-derived amplitude screen;
`adjacent_candidates` adds neighboring-window consistency. These are hypotheses,
not station identifications; retain all fitted poles and use timestamps to check gaps.
DC subtraction is optional because a genuine carrier at receiver DC can be removed.

Reproduce the synthetic benchmark (SciPy required):
```sh
python -m pip install numpy scipy
OPENBLAS_NUM_THREADS=1 python -m tests.precision_benchmark
python -m unittest discover -s tests
```

See [validation summary](integration/validation-20261226.md) and
[server integration notes](integration/README.md). Production deployment is not
part of this branch and requires independent review and regression approval.

### Interpretation safeguard / 推定成分の解釈

Claude independent review (2026-12-26, e0d0a6d) reproduced the numerical
results, but showed that a single time-varying or fading source can generate
several stable estimated components even after cross-order and adjacent-window
agreement. Never label them station candidates. The opt-in integration flags
possible splitting when two distinct estimated poles lie within 40 mHz in the
same window and order, regardless of amplitude, marking both poles. This is a
provisional proximity warning: even independent sources can be flagged. No pole
is removed; unflagged poles are not proof of distinct sources. See [local stationarity and identifiability](https://research.sproa.jp/academic/local-stationarity.html).
Long-term spacing/independent appearance, calibrated multi-site observations or
other independent evidence are needed for physical identification.

A second Claude review found the previous 2:1 amplitude-ratio rule missed
similarly strong split poles. Comparing stationary two-tone fits against a
single drifting-tone fit is a research question only, not a deployed feature.
