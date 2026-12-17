"""都道府県クイズ：「〇〇が多い上位 5 つ」を地図で選んで答え合わせするアプリ。

実行方法（このフォルダで）:
    shiny run app.py

使っているもの:
- shinymapjp.tile_grid()  1 県 1 マスの日本地図（小さな県も押しやすい）
- ssdse_e_2026.csv        統計センター SSDSE-E-2026 を加工したデータ
"""

from pathlib import Path

import pandas as pd
from shiny import App, reactive, render, ui
from shinymap import Map, input_map, output_map, render_map, update_map
from shinymap.mode import Multiple
from shinymapjp import tile_grid

HERE = Path(__file__).parent
N = 5  # 何県を当てるか

# ---------------------------------------------------------------------------
# 1. データと地図
# ---------------------------------------------------------------------------
data = pd.read_csv(HERE / "ssdse_e_2026.csv", dtype={"都道府県コード": str})
data = data.set_index("都道府県コード")

# 元データにない指標は、列を計算して足す
data["面積"] = data["総面積（北方地域及び竹島を除く）"] / 100  # ha → km²
data["65歳以上の割合"] = data["65歳以上人口"] / data["総人口"] * 100

# 地域 ID は都道府県コード（"01"〜"47"）。マスに県名が書いてある
grid = tile_grid()

# ---------------------------------------------------------------------------
# 2. 問題：(問題文, 列名, 表示の形)。ここに行を足すと問題が増える
# ---------------------------------------------------------------------------
QUESTIONS = [
    ("人口が多い", "総人口", "{:,.0f} 人"),
    ("面積が広い", "面積", "{:,.0f} km²"),
    ("65歳以上の割合が高い", "65歳以上の割合", "{:.1f} %"),
    ("合計特殊出生率が高い", "合計特殊出生率", "{:.2f}"),
    ("1人当たり県民所得が高い", "1人当たり県民所得（平成27年基準）", "{:,.0f} 千円"),
]

# 答え合わせの色と、その説明
COLORS = {
    "hit": ("#22c55e", "正解"),
    "miss": ("#ef4444", "はずれ"),
    "missed": ("#facc15", "選ばなかった正解"),
}

# ---------------------------------------------------------------------------
# 3. 画面（UI）
# ---------------------------------------------------------------------------
app_ui = ui.page_fluid(
    ui.h2("都道府県クイズ"),
    ui.input_select(
        "question", None, {str(i): f"{q[0]}都道府県を {N} つ選ぼう" for i, q in enumerate(QUESTIONS)}
    ),
    ui.layout_columns(
        ui.card(
            ui.card_header("あなたの答え"),
            # Multiple(max_selection=N): N 個まで選べる地図
            input_map("answer", grid, mode=Multiple(max_selection=N), height="460px"),
            ui.div(
                ui.input_action_button("check", "答え合わせ", class_="btn-primary"),
                ui.input_action_button("retry", "もう一度"),
                class_="d-flex gap-2",
            ),
        ),
        ui.card(ui.card_header("結果"), ui.output_ui("result")),
    ),
    ui.p(
        "出典：独立行政法人統計センター「SSDSE-E-2026」を加工して作成。地図：shinymapjp のタイル地図。",
        class_="text-muted small",
    ),
)


# ---------------------------------------------------------------------------
# 4. サーバー（動き）
# ---------------------------------------------------------------------------
def server(input, output, session):
    checked = reactive.value(None)  # 答え合わせしたときに選んでいた県。まだなら None

    @reactive.calc
    def question():
        return QUESTIONS[int(input.question())]

    @reactive.calc
    def top():
        """正解：上位 N 県の値（大きい順）"""
        return data[question()[1]].sort_values(ascending=False).head(N)

    @reactive.effect
    @reactive.event(input.check)
    def _():
        checked.set(set(input.answer()))  # input.answer() は選んだ県コードのタプル

    @reactive.effect
    @reactive.event(input.retry, input.question)
    def _():
        checked.set(None)
        update_map("answer", value={})  # 地図の選択を消す

    @render.ui
    def result():
        picks = checked()
        if picks is None:
            return ui.p(f"地図で {N} つ選んで「答え合わせ」を押してください。")
        fmt = question()[2]
        rows = [
            ui.tags.tr(
                ui.tags.td(f"{rank}位"),
                ui.tags.td("✔" if code in picks else ""),  # 自分で選んだ県
                ui.tags.th(data.loc[code, "都道府県"]),
                ui.tags.td(fmt.format(value)),
            )
            for rank, (code, value) in enumerate(top().items(), start=1)
        ]
        keys = [
            ui.span(ui.span("■", style=f"color:{color}"), f" {text}", class_="me-3")
            for color, text in COLORS.values()
        ]
        return ui.TagList(
            ui.h3(f"{len(picks & set(top().index))} / {N} 正解"),
            output_map("result_map", grid, height="300px"),
            ui.div(*keys, class_="small my-2"),
            ui.tags.table(ui.tags.tbody(*rows), class_="table table-sm"),
        )

    @render_map
    def result_map():
        picks, answer = checked() or set(), set(top().index)
        fill = {code: COLORS["hit"][0] for code in picks & answer}
        fill |= {code: COLORS["miss"][0] for code in picks - answer}
        fill |= {code: COLORS["missed"][0] for code in answer - picks}
        return Map(fill_color=fill)  # 県コード → 色 の辞書で塗る


app = App(app_ui, server)
