"""都道府県の地図を指標で塗り分け、データと地図の出典を添えるアプリ。

地図の出典は、地図の下にいつも表示する（地図が見えている間は見えるように）。
データの出典は「ⓘ 出典」ボタンの中に入れ、表示している指標と調査年に合わせて作り直す。
「出典をコピー」で、レポートなどに貼れる形の文章をコピーできる。

実行方法（このフォルダで）:
    shiny run app.py
"""

from pathlib import Path

import pandas as pd
from shiny import App, render, ui
from shinymap import Legend, Map, output_map, render_map
from shinymap.aes.color import scale_continuous
from shinymapjp import prefectures

HERE = Path(__file__).parent

# ---------------------------------------------------------------------------
# 1. データと地図
# ---------------------------------------------------------------------------
data = pd.read_csv(HERE / "ssdse_e_2026.csv", dtype={"都道府県コード": str})
data = data.set_index("都道府県コード")
items = pd.read_csv(HERE / "ssdse_e_2026_items.csv")
year_of = dict(zip(items["項目名"], items["年度"]))  # 項目ごとの調査年

# 塗り分けに使う指標：{見出し: (値, 表示の形, 調査年を調べる項目名)}
AREA = data["総面積（北方地域及び竹島を除く）"] / 100  # ha → km²
INDICATORS = {
    "総人口（人）": (data["総人口"], "{:,.0f}", "総人口"),
    "65歳以上の割合（%）": (data["65歳以上人口"] / data["総人口"] * 100, "{:.1f}", "65歳以上人口"),
    "合計特殊出生率": (data["合計特殊出生率"], "{:.2f}", "合計特殊出生率"),
    "人口密度（人/km²）": (data["総人口"] / AREA, "{:,.0f}", "総人口"),
}

# 国土数値情報から作った地図。出典の表示が必要（CC BY 4.0）
japan = prefectures(source="n03")
names = japan.metadata["names"]["ja"]

# ---------------------------------------------------------------------------
# 2. 出典
#    地図の出典は、地図データが持っている文章（metadata["credit"]）をそのまま使う。
#    データの出典は、表示している指標と調査年を入れて作る。どちらも URL を含める。
# ---------------------------------------------------------------------------
SSDSE_URL = "https://www.nstac.go.jp/use/literacy/ssdse/"


def credits(label):
    item = INDICATORS[label][2]
    return [
        (
            "データ",
            f"独立行政法人統計センター「SSDSE-E-2026」（{SSDSE_URL}）"
            f"の「{item}」（{year_of[item]}年）を加工して作成",
        ),
        ("地図", japan.metadata["credit"]),
    ]


# ---------------------------------------------------------------------------
# 3. 画面（UI）
# ---------------------------------------------------------------------------
# 「ⓘ 出典」ボタンを押すと開く中身：データと地図の出典、コピーのボタン
credit_popover = ui.popover(
    ui.tags.button("ⓘ 出典", class_="btn btn-sm btn-outline-secondary"),
    ui.output_ui("credit_list"),
    # コピーするのは、credit-text の中の文章（ブラウザの機能を使う）
    ui.tags.button(
        "出典をコピー",
        class_="btn btn-sm btn-primary",
        onclick="navigator.clipboard.writeText(document.getElementById('credit-text').textContent)",
    ),
    title="出典",
    placement="bottom",
)

app_ui = ui.page_fixed(
    ui.h2("都道府県を塗り分けて、出典を添える"),
    ui.card(
        ui.card_header(
            ui.div(
                ui.input_select("indicator", None, list(INDICATORS), width="240px"),
                credit_popover,
                class_="d-flex justify-content-between align-items-center w-100",
            )
        ),
        output_map("map", height="560px"),
        # 地図の出典は、地図が見えている間いつも見えるように、地図のすぐ下に置く
        ui.card_footer(ui.tags.small("地図：", japan.metadata["credit"], class_="text-muted")),
    ),
)


# ---------------------------------------------------------------------------
# 4. サーバー
# ---------------------------------------------------------------------------
def server(input, output, session):
    @render_map
    def map():
        label = input.indicator()
        values, fmt, _ = INDICATORS[label]
        values = values.to_dict()
        return Map(
            japan,
            fill_color=scale_continuous(values, list(japan.main_regions())),
            tooltips={code: f"{names[code]}：{fmt.format(v)}" for code, v in values.items()},
            legend=Legend(title=label),
        )

    @render.ui
    def credit_list():
        rows = credits(input.indicator())
        return ui.div(
            *[ui.p(ui.tags.b(f"{what}："), text, class_="small") for what, text in rows],
            # コピー用の文章。画面には出さない
            ui.div("\n".join(f"{what}：{text}" for what, text in rows), id="credit-text", hidden=True),
        )


app = App(app_ui, server)
