# E131系 NewGRF（JP+ 欠け補完）

JR東日本E131系電車を OpenTTD / JGRPP に追加する NewGRF の開発リポジトリ。
JP+（Japan Train Set+）系統に未収録の形式を補う追加セット。

## ライセンスと出典（重要）

- 本セットのスプライトは、JP+（OpenTTD-JPplus）の E235系スプライトを土台にした派生物です。
- JP+ は **GPL v2** で公開されています。本リポジトリの派生物も **GPL v2** に従います。
- 土台の原作者クレジットは `src/lang/english.lng`・`src/lang/japanese.lng` の `STR_GRF_DESC` と
  `src/e131.nml` 冒頭コメントに明記してあります。クレジットを消さないこと。
- JP+ の原リポジトリ：https://github.com/OpenTTD-JPplus/JPplusMU （他に JPengines / JPplusPrivate / JPplusShinkansen）

## 現状（2026-12-27 時点）

- Muse が v1〜v23 まで作ったが、ユーザーの判定はすべて不合格（最終判定「全部×」）。
- 唯一の前向き評価は v16 の側面に対する「いい感じかも」。
- 2026-12-06 の方向サンプルで得た結論：**JP+ の絵にはほぼ触らず、帯の色だけ差し替える「最小限リカラー」**が
  JP+ 級に最も近づく。窓帯の作り直し・全面ベタ塗りの帯・斜めの写像はすべて裏目だった。
  （詳細は `docs/history.md`）
- このリポジトリは、別の AI（Astra）に作り直してもらうための資料集です。
  依頼文は `PROMPT_FOR_ASTRA.md` にあります。

## 収録予定

- 車両 4 種：クモハE131形（先頭・電動車）／モハE130形（中間・電動車）／サハE131形（中間・付随車）／クハE130形（先頭・付随車）
- 塗装リフィット 5 種：0番台 房総・鹿島／500番台 相模／600番台 日光・宇都宮／800番台 仙石／1000番台 鶴見
- 仕様の詳細は `SPEC.md`、色の値は `src/hand/build_deriv.py` の `LIVS` を見てください。

## ビルド（テキストのみ・バイナリは含まない）

このリポジトリには `.grf` や `.png` のバイナリは含みません。ビルドは手元で行います。

```sh
# JP+ の土台シートを取得（GPL v2）
curl -L -o /tmp/jpref/yoko.png \
  https://raw.githubusercontent.com/OpenTTD-JPplus/JPplusMU/master/gfx/JRE/emuE235/yokosuka.png
# nmlc と Pillow が必要（nmlc 0.9.0 で検証済み）
python3 src/hand/build_deriv.py
nmlc -c --grf e131.grf src/e131.nml
```

検証の型：nmlc 警告ゼロ ＋ OpenTTD 14.1（Linux, OpenGFX）で新規ゲーム開始（Map generated）まで確認。
OpenTTD 14.1: https://cdn.openttd.org/openttd-releases/14.1/openttd-14.1-linux-generic-amd64.tar.xz
OpenGFX 7.1: https://cdn.openttd.org/opengfx-releases/7.1/opengfx-7.1-all.zip

## ディレクトリ

- `src/e131.nml` — NewGRF 本体（NML）。車両定義・テンプレート・リフィット。
- `src/hand/` — スプライト生成スクリプト。`deriv.py`（JP+ 抽出・改変）、`build_deriv.py`（4 車種のシート生成）。
- `src/draw_sprites.py` — v1〜v12 時代の手描き生成スクリプト。**廃止済み・参考資料**。使わないこと。
- `src/lang/` — 英日言語ファイル。
- `docs/` — 調査・実測・経緯・参照 URL。
