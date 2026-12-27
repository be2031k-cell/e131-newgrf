# ソースについて

## 現行のビルド経路（`hand/`）

- `hand/deriv.py` — JP+ シートの抽出（`extract`・`BOXES`）と改変関数。
  `mod_side_yoko` / `mod_diag_yoko` / `mod_front` / `add_panto_side`。
  **注意：現行の `mod_side_yoko` は v23 の全面ベタ塗り版。`docs/history.md` の通り、
  これをそのまま使うのではなく「最小限リカラー」へ書き換えることが Astra への依頼の中心。**
- `hand/build_deriv.py` — 4 車種 × 5 塗装のシートを生成する。土台シートのパスは
  `SRC = "/tmp/jpref/yoko.png"` になっており、手元の /tmp 依存。Astra が使うときは
  `docs/references.md` の URL から取得し直すこと。
- `hand/build_hand.py` / `hand/maps.py` — 旧経路の部品。基本は参照のみ。
- `e131.nml` — 車両定義・テンプレート・リフィット。`tmpl_vehicle_basic` の切り出し位置は
  ビルドの貼り付け位置と一致させること（詳細は `docs/sprite-measurements.md`）。
- `lang/` — 英日言語ファイル。JP+ へのクレジット（`STR_GRF_DESC`）を消さないこと。

## 廃止済み（参考資料として残す）

- `draw_sprites.py` — v1〜v12 時代の手描き・プログラム描画スクリプト。
  ユーザー判定はすべて不合格。**使わないこと。** JP+ 派生へ転換した経緯は `docs/history.md`。

## ビルド

```sh
python3 hand/build_deriv.py
nmlc -c --grf e131.grf e131.nml
```

nmlc 0.9.0 で警告ゼロ、OpenTTD 14.1 で新規ゲーム開始まで確認するのが検証の型。
