"""近畿の府県を人口で塗り分け、府県をクリックするとその市町村の人口地図に切り替わるアプリ。

1 つの output_map に、府県の地図と市町村の地図を入れ替えて描く（ドリルダウン）。

実行方法（このフォルダで）:
    shiny run app.py
"""

import math
from pathlib import Path

import pandas as pd
from shiny import App, reactive, render, ui
from shinymap import Legend, Map, aes, output_map, render_map
from shinymap.aes.color import scale_continuous
from shinymap.mode import Display
from shinymapjp import municipalities, prefectures

HERE = Path(__file__).parent
KINKI = ["25", "26", "27", "28", "29", "30"]  # 滋賀・京都・大阪・兵庫・奈良・和歌山

# ---------------------------------------------------------------------------
# 1. データと地図
# ---------------------------------------------------------------------------
# 市町村の人口（2020 年）。地域コードは 5 桁、政令市は市全体で 1 行
data = pd.read_csv(HERE / "ssdse_a_2026_kinki.csv", dtype={"地域コード": str})
city_pop = dict(zip(data["地域コード"], data["総人口"]))
pref_pop = data.groupby(data["地域コード"].str[:2])["総人口"].sum().to_dict()

# 府県の地図。source="n03" にすると、府県の境界が市町村の地図とぴったり重なる
pref_map = prefectures(KINKI, source="n03")
pref_names = pref_map.metadata["names"]["ja"]
CREDIT = pref_map.metadata["credit"]

# 市町村の地図は府県ごとに作っておく。wards="special" で政令市を 1 つの区域にまとめる
city_maps = {p: municipalities(p, wards="special") for p in KINKI}


def log_colors(population, outline):
    """人口の対数で色を付ける（大阪市と小さな村の差が大きいため）。

    色の範囲は 10^2.5（約 300 人）〜 10^6.5（約 300 万人）に固定するので、
    どの府県の地図でも、同じ色なら同じくらいの人口。
    """
    logs = {code: math.log10(n) for code, n in population.items()}
    return scale_continuous(logs, list(outline.main_regions()), vmin=2.5, vmax=6.5)


def tooltips(population, names):
    return {code: f"{names[code]}：{population[code]:,} 人" for code in population}


# 凡例の目盛りは対数の値に置く。{対数の値: 表示する文字}
LOG_LABELS = {3: "1 千人", 4: "1 万人", 5: "10 万人", 6: "100 万人"}

# ---------------------------------------------------------------------------
# 2. 画面（UI）
# ---------------------------------------------------------------------------
app_ui = ui.page_fixed(
    ui.h2("近畿の人口地図"),
    ui.output_ui("heading"),
    # Display(clickable=True)：表示用の地図だが、クリックされた区域を input.map_click() で受け取れる
    output_map("map", mode=Display(clickable=True), height="520px"),
    ui.p(ui.tags.small("データ：統計センター SSDSE-A-2026（総人口、2020 年）。地図：", CREDIT)),
)


# ---------------------------------------------------------------------------
# 3. サーバー
# ---------------------------------------------------------------------------
def server(input, output, session):
    # いま開いている府県のコード。None なら近畿全体
    current = reactive.value(None)

    @reactive.effect
    @reactive.event(input.map_click)
    def _():
        code = input.map_click()
        if current() is None and code in KINKI:
            current.set(code)

    @reactive.effect
    @reactive.event(input.back)
    def _():
        current.set(None)

    @render.ui
    def heading():
        pref = current()
        if pref is None:
            return ui.p("府県をクリックすると、その府県の市町村の地図になります。")
        return ui.div(
            ui.p(f"{pref_names[pref]}（{pref_pop[pref]:,} 人）"),
            ui.input_action_button("back", "近畿に戻る"),
        )

    @render_map
    def map():
        pref = current()
        if pref is None:
            return Map(
                pref_map,
                fill_color=scale_continuous(pref_pop, KINKI),
                tooltips=tooltips(pref_pop, pref_names),
                legend=Legend(title="人口（人）"),
            )
        outline = city_maps[pref]
        names = outline.metadata["names"]["ja"]
        population = {code: city_pop[code] for code in outline.main_regions()}
        return Map(
            outline,
            fill_color=log_colors(population, outline),
            tooltips=tooltips(population, names),
            # 府県 1 つを拡大して描くので、線もそのぶん太くなる。細くしておく
            aes=aes.Shape(stroke_width=0.2),
            legend=Legend(title="人口", labels=LOG_LABELS),
        )


app = App(app_ui, server)
