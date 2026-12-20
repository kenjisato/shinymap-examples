# 04. ドット絵を描く

上のパレットで色を選び、マス目をクリックするとその色になります。
「全部をこの色で塗る」で背景をまとめて塗り、「SVG で保存」で絵を SVG 画像としてダウンロードできます。

```bash
uv run shiny run --reload 04-pixel-art/app.py
```

![ハートを描いた画面](screenshot.png)

## ファイル

| ファイル | 中身 |
|---|---|
| `app.py` | アプリ本体 |

データファイルはありません。マス目とパレットは `app.py` の中で作っています。

## しくみ

shinymap が扱うのは、ID の付いた図形の集まり（`Outline`）です。地図に限らず、どんな図形でも使えます。

- `Outline.from_dict({ID: SVG パス})`：正方形を 16×16 個並べて、マス目を作ります。
  パレットも、色見本の正方形を横に並べた `Outline` です。
- パレットは `input_map(..., mode="single")`：1 つだけ選べます。`input.color()` は `"c3"` のような ID です。
- マス目は `output_map(..., mode=Display(clickable=True))`：クリックされたマスの ID が
  `input.canvas_click()` に届きます。サーバーが `{マスの ID: 色}` を覚えておき、
  `Map(fill_color=...)` で塗り直します。
- `StillLife(...).to_svg()`：絵を SVG の文字列にして、`render.download_button` で渡します。

## いじってみよう

1. `SIZE = 16` を `32` に変えて、細かいマス目にする。
2. `COLORS` に色を足す。パレットも自動で増えます。
3. `square()` の代わりに円や六角形のパスを作って、マスの形を変える。
4. 「左右対称」モードを作る：クリックしたマスと、左右反対のマスを同時に塗る。
5. マス目の線の色を変える：`picture("#d1d5db")`（描いている間）と `picture("#ffffff")`（保存する絵）。
   線を消すなら、`picture()` の `stroke_width=0.3` を `0` にします。
   表示の大きさによっては、マスの境目に細い筋が見えることがあります
   （shinymap で対応を検討中：[kenjisato/shinymap#244](https://github.com/kenjisato/shinymap/issues/244)）。
