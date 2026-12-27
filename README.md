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
| [`06-credits/`](06-credits/) | 都道府県を指標で塗り分け、データと地図の出典をまとめて表示・コピーする |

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

## チャット AI に手伝ってもらうには

shinymap と shinymapjp は新しいライブラリなので、チャット AI はその使い方をよく知りません。頼むときは、次の 3 つを伝えてください。

- **使っているもの**：shinymap 0.5 と shinymapjp 0.2
- **説明書の場所**：https://kenjisato.github.io/shinymap/llms-full.txt
  （AI 向けにまとめた説明書で、shinymapjp の日本地図の説明も入っています。URL を読めない AI なら、元にする `app.py` を貼るだけでもかまいません）
- **元にするコード**：作例の `app.py` を、そのまま貼ります。

### 作例を書き換えたいとき

```
Shiny for Python と shinymap 0.5、shinymapjp 0.2 でアプリを作っています。
shinymap と shinymapjp の使い方は https://kenjisato.github.io/shinymap/llms-full.txt にあります。
知らない関数を使う前に、ここで確かめてください。

下の app.py は、都道府県をクリックすると人口や面積などを表示するアプリです。
これに「可住地面積」も表示するように書き換えてください。
変えたところと、その理由も教えてください。

（ここに 01-prefecture-info/app.py を貼る）
```

### 作例を組み合わせて新しいものを作りたいとき

```
Shiny for Python と shinymap 0.5、shinymapjp 0.2 で、次のようなアプリを作りたいです。
- 日本地図で、行ったことのある都道府県をクリックで選ぶ
- 選んだ数と、その人口の合計を表示する

shinymap と shinymapjp の使い方は https://kenjisato.github.io/shinymap/llms-full.txt にあります。
日本地図は shinymapjp のものを使い、自分で用意しないでください。
下の 2 つの作例の書き方に合わせて、100 行くらいの app.py にしてください。

（ここに 01-prefecture-info/app.py を貼る）
（ここに 03-paint-download/app.py を貼る）
```

### うまく動かないとき

エラーは、次の 3 か所のどこかに出ます。どこに出たかも含めて、AI に伝えてください。

1. **ターミナル**（`shiny run` を実行した画面）：Python のエラーです。
2. **アプリの画面**：赤い文字でエラーが出ることがあります。
3. **ブラウザのコンソール**：地図が出ない、クリックしても何も起きない、というのにターミナルには何も出ていないときは、ここを見ます。Chrome や Edge では F12 キー（Mac は Cmd+Option+I）を押し、「Console」タブを開きます。赤い行がエラーです。

```
shinymap 0.5 と shinymapjp 0.2 のアプリが、うまく動きません。
起きていること：（例：地図が表示されない／クリックしても色が変わらない）
原因と直し方を教えてください。

（ここに app.py を貼る）
（ターミナルに出たエラーを、最初から最後まで全部貼る）
（ブラウザのコンソールに出た赤い行を、全部貼る）
```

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
- **地図**（05・06 の `prefectures(source="n03")` と 05 の `municipalities()`）：
  「国土数値情報（行政区域データ）」（国土交通省）
  （<https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html>）をもとに
  [shinymapjp](https://github.com/kenjisato/shinymap) 作成（2026年1月1日時点、加工あり）
  （測量法に基づく国土地理院長承認（複製）R 7JHf 351）。
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
