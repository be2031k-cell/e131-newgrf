# 参照 URL

## JP+（土台。すべて GPL v2）

- JPplusMU（Multiple Units）：https://github.com/OpenTTD-JPplus/JPplusMU
- JPengines（Engines & Wagons）：https://github.com/EmperorJake/JPengines
- JPplusPrivate：https://github.com/OpenTTD-JPplus/JPplusPrivate
- JPplusShinkansen：https://github.com/OpenTTD-JPplus/JPplusShinkansen
- 土台シート（山手色）：https://raw.githubusercontent.com/OpenTTD-JPplus/JPplusMU/master/gfx/JRE/emuE235/yamanote.png
- 土台シート（横須賀色・推奨）：https://raw.githubusercontent.com/OpenTTD-JPplus/JPplusMU/master/gfx/JRE/emuE235/yokosuka.png
- E235 の NML 例：`src/JRE/EMU/E235_series.pnml`（JPplusMU リポジトリ内）
- JP+ の欠けリストと棚卸しは `docs/jpplus-audit.md`（生データは `docs/jpplus-audit-raw.md`）を参照。

## 実車写真（Wikimedia Commons。ファイル名で検索すること）

- `Series-E131-R06.jpg`（0番台・房総色の側面。帯の位置と扉の関係の基準）
- `E131 series sets R09 at Onjuku Station.jpg`
- `JRE Series-E131-1000 T1.jpg`（1000番台・鶴見色）
- `Series E131 R01 in Narita Station 01.jpg`
- 写真の要点は `SPEC.md` にまとめてある。写真が暗く見えても車体は明るい銀色。

## ツール

- nmlc 0.9.0（NML コンパイラ）
- OpenTTD 14.1（Linux generic）：https://cdn.openttd.org/openttd-releases/14.1/openttd-14.1-linux-generic-amd64.tar.xz
- OpenGFX 7.1：https://cdn.openttd.org/opengfx-releases/7.1/opengfx-7.1-all.zip
- OpenTTD のスプライト仕様：車両は 8 view（前面・斜め1・側面・斜め2 とその反転）。
  側面 32×17、斜め 22×20、前面 8×24。詳細は `docs/sprite-measurements.md`。
