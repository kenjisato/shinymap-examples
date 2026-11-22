"""都道府県をクリックすると、その県の基本データを表示するアプリ。

実行方法（このフォルダで）:
    shiny run app.py

使っているもの:
- japan.json        都道府県の地図（shinymap の Outline 形式）
- ssdse_e_2026.csv  統計センター SSDSE-E-2026 を加工したデータ
- ssdse_e_2026_items.csv  各項目の調査年
"""

from pathlib import Path

import pandas as pd
from shiny import App, render, ui
from shinymap import input_map
from shinymap.outline import Outline

HERE = Path(__file__).parent

# ---------------------------------------------------------------------------
# 1. データを読み込む
# ---------------------------------------------------------------------------
# 都道府県コードは "01" のように 0 で始まるので、文字列として読む
data = pd.read_csv(HERE / "ssdse_e_2026.csv", dtype={"都道府県コード": str})
data = data.set_index("都道府県コード")

# 項目ごとの調査年（例: 総人口 → 2024）
items = pd.read_csv(HERE / "ssdse_e_2026_items.csv", dtype=str)
year_of = dict(zip(items["項目名"], items["年度"]))

# 地図。地域 ID は都道府県コード（"01"〜"47"）
japan = Outline.from_json(HERE / "japan.json")

# 地図にマウスを乗せたときに出る名前
tooltips = data["都道府県"].to_dict()

# ---------------------------------------------------------------------------
# 2. 表示する指標を決める
#    (見出し, 計算方法, 表示の形, 調査年を調べる項目名)
#    ここを書き換えると、表示する指標を増やしたり変えたりできる
# ---------------------------------------------------------------------------
INDICATORS = [
    ("総人口", lambda r: r["総人口"], "{:,.0f} 人", "総人口"),
    (
        "65歳以上の割合",
        lambda r: r["65歳以上人口"] / r["総人口"] * 100,
        "{:.1f} %",
        "65歳以上人口",
    ),
    ("合計特殊出生率", lambda r: r["合計特殊出生率"], "{:.2f}", "合計特殊出生率"),
    (
        "面積",
        # 元データの単位は ha。100 ha = 1 km²
        lambda r: r["総面積（北方地域及び竹島を除く）"] / 100,
        "{:,.0f} km²",
        "総面積（北方地域及び竹島を除く）",
    ),
    (
        "人口密度",
        lambda r: r["総人口"] / (r["総面積（北方地域及び竹島を除く）"] / 100),
        "{:,.0f} 人/km²",
        "総面積（北方地域及び竹島を除く）",
    ),
    (
        "1人当たり県民所得",
        lambda r: r["1人当たり県民所得（平成27年基準）"],
        "{:,.0f} 千円",
        "1人当たり県民所得（平成27年基準）",
    ),
]

# ---------------------------------------------------------------------------
# 3. 画面（UI）
# ---------------------------------------------------------------------------
app_ui = ui.page_fluid(
    ui.h2("都道府県をクリックしてみよう"),
    ui.layout_columns(
        # mode="single": ラジオボタンのように 1 つだけ選べる地図
        input_map("pref", japan, mode="single", tooltips=tooltips, height="560px"),
        ui.card(ui.card_header("選んだ都道府県"), ui.output_ui("info")),
        col_widths=(8, 4),
    ),
    ui.p(
        "出典：独立行政法人統計センター「SSDSE-E-2026」を加工して作成。"
        "地図：Wikimedia Commons「Japan template large.svg」（CC BY-SA 3.0）を加工。",
        class_="text-muted small",
    ),
)


# ---------------------------------------------------------------------------
# 4. サーバー（動き）
# ---------------------------------------------------------------------------
def server(input, output, session):
    @render.ui
    def info():
        code = input.pref()  # 選ばれた都道府県コード（未選択なら None）
        if code is None:
            return ui.p("地図の都道府県をクリックしてください。")

        row = data.loc[code]
        rows = [
            ui.tags.tr(
                ui.tags.th(label),
                ui.tags.td(fmt.format(calc(row))),
                ui.tags.td(f"{year_of[item]}年", class_="text-muted"),
            )
            for label, calc, fmt, item in INDICATORS
        ]
        return ui.TagList(
            ui.h3(row["都道府県"]),
            ui.tags.table(ui.tags.tbody(*rows), class_="table table-sm"),
        )


app = App(app_ui, server)
