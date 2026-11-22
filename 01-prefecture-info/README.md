# 01. 都道府県の基本データ

都道府県をクリックすると、その県の人口・高齢化率・出生率・面積・人口密度・県民所得を表示します。

```bash
uv run shiny run --reload 01-prefecture-info/app.py
```

## ファイル

| ファイル | 中身 |
|---|---|
| `app.py` | アプリ本体 |
| `japan.json` | 都道府県の地図。地域 ID は都道府県コード（`"01"`〜`"47"`） |
| `ssdse_e_2026.csv` | 47 都道府県 × 93 項目のデータ。1 列目が都道府県コード |
| `ssdse_e_2026_items.csv` | 各項目の項目コードと調査年 |

## いじってみよう

1. `app.py` の `INDICATORS` に行を足して、表示する指標を増やす。
   使える項目名は `ssdse_e_2026.csv` の 1 行目にあります（例：`"大学数"`、`"図書館数"`）。
2. `mode="single"` を `mode="multiple"` に変えて、複数の県を選べるようにする。
   `input.pref()` はリストになるので、合計や平均を表示してみる。
3. 地図の色を変える：`from shinymap import aes` として、
   `input_map(..., aes=aes.ByState(base=aes.Shape(fill_color="#fde68a")))` を試す。

## 出典・ライセンス

リポジトリ直下の [README](../README.md#データと地図の出典ライセンス) を参照してください。
データ：独立行政法人統計センター「SSDSE-E-2026」を加工して作成。
地図：Wikimedia Commons「Japan template large.svg」（Monaneko、CC BY-SA 3.0）を加工。
