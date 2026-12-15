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
