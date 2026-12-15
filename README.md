# mwdx-sproa
SPROA code for MWDXers

中波キャリアの狭帯域IQから、Matrix Pencil法で複素極と留数を推定する参考実装です。

- [解析コードと再現手順](mwdx-sproa/README.md)
- [合成IQサンプル（NPZ）](mwdx-sproa/examples/data/two-carriers.npz)

クローン後、リポジトリ直下から次のコマンドで合成IQの解析を再現できます。

```sh
cd mwdx-sproa
python -m pip install "numpy>=1.26"
python -m examples.two_carriers
```
