# shinymap-examples

[shinymap](https://github.com/kenjisato/shinymap) を使った、小さな Shiny for Python アプリの作例集です。
どの作例も、100 行ほどのコードと、使う図形やデータが 1 つのフォルダに収まっています。
クローンして動かし、自由に書き換えて試してください。

| フォルダ | 内容 |
|---|---|
| [`01-prefecture-info/`](01-prefecture-info/) | 都道府県をクリックすると、人口などの基本データを表示する |
| [`02-prefecture-quiz/`](02-prefecture-quiz/) | 「人口が多い上位 5 つ」などを地図で選んで答え合わせする |
| [`03-paint-download/`](03-paint-download/) | 都道府県をクリックして色分けし、SVG 画像として保存する |
| [`04-pixel-art/`](04-pixel-art/) | 色を選んでマス目をクリックし、ドット絵を描いて SVG で保存する |
| [`05-kinki-drilldown/`](05-kinki-drilldown/) | 近畿の府県を人口で塗り分け、クリックするとその府県の市町村の人口地図にする |

## 動かし方

Python 3.12 以上が必要です。

### uv を使う場合

```bash
git clone https://github.com/kenjisato/shinymap-examples.git
cd shinymap-examples
uv sync
uv run shiny run --reload 01-prefecture-info/app.py
```

### pip を使う場合

```bash
git clone https://github.com/kenjisato/shinymap-examples.git
cd shinymap-examples
python -m venv .venv
source .venv/bin/activate   # Windows では .venv\Scripts\activate
pip install shiny shinymap shinymapjp pandas
shiny run --reload 01-prefecture-info/app.py
```

ブラウザで表示された URL（ふつうは http://127.0.0.1:8000 ）を開きます。
`--reload` を付けておくと、`app.py` を保存するたびに画面が更新されます。

## 自分の作品にするには

作例のフォルダをまるごとコピーして、名前を変えてから書き換えるのがおすすめです。
必要なファイルはすべてフォルダの中にあります。

## データと地図の出典・ライセンス

ファイルによってライセンスが異なります。

- **コード**（`*.py`）：[MIT License](LICENSE)
- **データ**（`ssdse_e_2026*.csv`）：独立行政法人統計センター「SSDSE-E-2026」
  （<https://www.nstac.go.jp/use/literacy/ssdse/>）を加工して作成。
  - 加工の内容：文字コードを UTF-8 に変更、見出しを 1 行（項目名）に整理、全国の行を削除、
    都道府県コードを 2 桁に変更、項目コードと調査年を別ファイル（`ssdse_e_2026_items.csv`）に分離
  - 本データは統計センターが作成したものではありません。利用条件は
    [統計センターのサイトポリシー](https://www.nstac.go.jp/info/site-policy/)（政府標準利用規約 第2.0版準拠）に従います。
  - 各項目の単位や出典は、統計センターの
    [SSDSE-E 解説（PDF）](https://www.nstac.go.jp/files/kaisetsu-E-2026.pdf) を参照してください。
- **地図**（`japan.json`）：Wikimedia Commons
  「[Japan template large.svg](https://commons.wikimedia.org/wiki/File:Japan_template_large.svg)」
  （作者 Monaneko、原図 Ningyou）を加工して作成。
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。
  - 加工の内容：パスの抽出、都道府県名を JIS X 0401 の都道府県コードに置換、島々のパスの統合、
    沖縄の拡大（1.4 倍）、区切り線を overlay・線として指定
  - 加工した地図データも CC BY-SA 3.0 で提供します。
- **タイル地図**（02 の `tile_grid()`）：[shinymapjp](https://pypi.org/project/shinymapjp/) が
  マスの配置から描いたもので、測量データは使っていません。MIT License。
- **地図**（03 の `prefectures()`）：[shinymapjp](https://pypi.org/project/shinymapjp/) が
  Natural Earth 1:10m（パブリックドメイン）を加工したもの。
- **データ**（`ssdse_a_2026_kinki.csv`）：独立行政法人統計センター「SSDSE-A-2026」
  （<https://www.nstac.go.jp/use/literacy/ssdse/>）を加工して作成。
  - 加工の内容：文字コードを UTF-8 に変更、見出しを 1 行（項目名）に整理、近畿 2 府 4 県の行と
    総人口（2020 年）の列だけを抜き出し、地域コードの先頭の「R」を削除
  - 本データは統計センターが作成したものではありません。利用条件は SSDSE-E と同じく
    [統計センターのサイトポリシー](https://www.nstac.go.jp/info/site-policy/)に従います。
- **地図**（05 の `prefectures(source="n03")` と `municipalities()`）：
  「国土数値情報（行政区域データ）」（国土交通省）
  （<https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html>）をもとに
  [shinymapjp](https://github.com/kenjisato/shinymap) 作成（2026年1月1日時点、加工あり）
  （測量法に基づく国土地理院長承認（複製）R 7JHf 351）。
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
