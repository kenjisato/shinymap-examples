"""ドット絵（ピクセルアート）を描いて、SVG 画像として保存するアプリ。

上のパレットで色を選び、マス目をクリックするとその色になる。
コードで作ったマス目とパレットを shinymap で使う作例。

実行方法（このフォルダで）:
    shiny run app.py
"""

from shiny import App, reactive, render, ui
from shinymap import Map, StillLife, aes, input_map, output_map, render_map
from shinymap.mode import Display
from shinymap.outline import Outline

SIZE = 16  # マス目の数（縦・横）
CELL = 10  # 1 マスの大きさ

# 使える色。最初の色が背景色
COLORS = ["#ffffff", "#111827", "#ef4444", "#f59e0b", "#fde047", "#22c55e", "#3b82f6", "#a855f7"]


def square(x, y, size):
    """左上が (x, y) の正方形の SVG パス"""
    return f"M {x} {y} h {size} v {size} h {-size} Z"


# ---------------------------------------------------------------------------
# 1. マス目とパレットの図形（Outline）を作る
# ---------------------------------------------------------------------------
# マス目：ID は "p0003"（0 行 3 列）のように行と列の番号
board = Outline.from_dict(
    {f"p{r:02d}{c:02d}": square(c * CELL, r * CELL, CELL) for r in range(SIZE) for c in range(SIZE)}
)
blank = {pid: COLORS[0] for pid in board.regions}  # 全部背景色

# パレット：色見本の正方形を横に並べる。ID は "c0", "c1", ...
palette = Outline.from_dict({f"c{i}": square(i * 12, 0, 10) for i in range(len(COLORS))})
# 色見本はいつも自分の色。選んだ色見本には黒い太枠を付ける
palette_aes = aes.ByGroup(
    **{
        f"c{i}": aes.ByState(
            base=aes.Shape(fill_color=color, stroke_color="#9ca3af"),
            select=aes.Shape(fill_color=color, stroke_color="#111827", stroke_width=2),
            hover=aes.Shape(stroke_width=1.5),
        )
        for i, color in enumerate(COLORS)
    }
)

# ---------------------------------------------------------------------------
# 2. 画面（UI）
# ---------------------------------------------------------------------------
app_ui = ui.page_fixed(
    ui.h2("ドット絵を描こう"),
    ui.p("色を選んでからマス目をクリックします。"),
    input_map("color", palette, mode="single", value={"c1": 1}, aes=palette_aes, height="50px"),
    # Display(clickable=True)：表示用だが、クリックされたマスを input.canvas_click() で受け取れる
    output_map("canvas", board, mode=Display(clickable=True), height="480px"),
    ui.div(
        ui.input_action_button("fill", "全部をこの色で塗る"),
        ui.download_button("save", "SVG で保存", class_="btn-primary"),
        class_="d-flex gap-2 mt-2",
    ),
)


# ---------------------------------------------------------------------------
# 3. サーバー（動き）
# ---------------------------------------------------------------------------
def server(input, output, session):
    pixels = reactive.value(blank)  # {マスの ID: 色}

    def current_color():
        picked = input.color() or "c0"  # 選んだ色見本の ID（"c3" など）
        return COLORS[int(picked[1:])]

    @reactive.effect
    @reactive.event(input.canvas_click)
    def _():
        pixels.set(pixels() | {input.canvas_click(): current_color()})

    @reactive.effect
    @reactive.event(input.fill)
    def _():
        pixels.set({pid: current_color() for pid in board.regions})

    def picture(line_color):
        # マス目の線を line_color で引いて塗る
        line = aes.Shape(stroke_color=line_color, stroke_width=0.3)
        return Map(board, fill_color=pixels(), aes=line)

    @render_map
    def canvas():
        return picture("#d1d5db")  # 描いている間はグレーの線

    @render.download_button(filename="pixel-art.svg")
    def save():
        yield StillLife(picture("#ffffff")).to_svg()  # 保存する絵は白い線


app = App(app_ui, server)
