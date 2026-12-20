"""日本地図を色分けして、SVG 画像として保存するアプリ。

都道府県をクリックするたびに色が変わり、「SVG で保存」でその地図を画像として
ダウンロードできる。

実行方法（このフォルダで）:
    shiny run app.py

使っているもの:
- shinymapjp.prefectures()  都道府県の地図（Natural Earth、パブリックドメイン）
"""

from shiny import App, reactive, render, ui
from shinymap import StillLife, aes, default_wash, input_map, update_map
from shinymap.mode import Cycle
from shinymapjp import prefectures

# ---------------------------------------------------------------------------
# 1. 地図と色
# ---------------------------------------------------------------------------
# 地域 ID は都道府県コード（"01"〜"47"）
japan = prefectures()
tooltips = japan.metadata["names"]["ja"]  # {"01": "北海道", ...}

# クリックするたびに、この順で色が変わる（最後の次は最初に戻る）
# ここを書き換えると、色や色の数を変えられる
PALETTE = [
    ("#f1f5f9", "未選択"),
    ("#f87171", "赤"),
    ("#fbbf24", "黄"),
    ("#34d399", "緑"),
    ("#60a5fa", "青"),
]
colors = [color for color, _ in PALETTE]

# Cycle: クリックごとに 0 → 1 → … → n-1 → 0 と状態が進むモード
mode = Cycle(n=len(PALETTE), aes=aes.Indexed(fill_color=colors))

# ---------------------------------------------------------------------------
# 2. 画面（UI）
# ---------------------------------------------------------------------------
keys = [
    ui.span(ui.span("■", style=f"color:{color}"), f" {text}", class_="me-3")
    for color, text in PALETTE
]

app_ui = ui.page_fluid(
    ui.h2("日本地図を色分けして保存しよう"),
    ui.p("都道府県をクリックするたびに、色が順番に変わります。"),
    ui.div(*keys, class_="mb-2"),
    ui.layout_columns(
        input_map("paint", japan, mode=mode, tooltips=tooltips, height="600px"),
        ui.card(
            ui.card_header("保存"),
            ui.output_ui("summary"),
            ui.download_button("save", "SVG で保存", class_="btn-primary"),
            ui.input_action_button("clear", "ぜんぶ消す"),
        ),
        col_widths=(8, 4),
    ),
    ui.p(
        "地図：Natural Earth（パブリックドメイン）を shinymapjp が加工したもの。",
        class_="text-muted small",
    ),
)


# ---------------------------------------------------------------------------
# 3. サーバー（動き）
# ---------------------------------------------------------------------------
def server(input, output, session):
    def painted():
        """{県コード: 色の番号} のうち、色を付けた県だけ"""
        return {code: n for code, n in (input.paint() or {}).items() if n > 0}

    @render.ui
    def summary():
        counts = [
            f"{text}：{list(painted().values()).count(i)}"
            for i, (_, text) in enumerate(PALETTE)
            if i > 0
        ]
        return ui.p(f"色を付けた都道府県：{len(painted())}", ui.br(), "、".join(counts))

    @render.download_button(filename="my-japan-map.svg")
    def save():
        # 画面と同じ見た目の地図を作り、StillLife で SVG の文字列にする
        builder = default_wash.build(japan, mode=mode, value=painted())
        yield StillLife(builder).to_svg()

    @reactive.effect
    @reactive.event(input.clear)
    def _():
        update_map("paint", value={})


app = App(app_ui, server)
