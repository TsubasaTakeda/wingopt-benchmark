"""図の見た目の決まり(レポートとダッシュボードで共通。色はここ 1 か所だけで決める)。

色はソルバーの系統(wingopt・COIN-OR・HiGHS・Google・SCIP・GLPK)ごとに固定し、同じ系統の方式は
線の形と印で分ける。色の順は検証済みの 6 色(dataviz の既定のパレットの先頭 6 色。隣り合う組の色覚
多様性での差 ΔE >= 9.1、wingopt の青と各色の組は全て ΔE >= 13)。3 色は背景との対比が 3:1 未満の
ため、図には必ず凡例と、同じ値の表を添える。関連:figures.py、dashboard/。
"""

from __future__ import annotations

from wingbe.optimization.common.config import SolverName

# 図の背景・文字・補助線(明るい背景のみ。SVG に背景を描き込むので、暗い画面でも読める)
SURFACE = "#fcfcfb"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID = "#e4e3df"
# 解けなかったセルなど「値が無い」ところ
MISSING = "#d9d8d3"

# 系統 → 色(順は固定。wingopt を先頭の青にする)
FAMILY_COLORS: dict[str, str] = {
    "wingopt": "#2a78d6",
    "COIN-OR": "#eb6834",
    "HiGHS": "#1baf7a",
    "Google": "#eda100",
    "SCIP": "#e87ba4",
    "GLPK": "#008300",
}
FAMILY_OF: dict[SolverName, str] = {
    SolverName.WINGOPT_LP: "wingopt",
    SolverName.WINGOPT_MIP: "wingopt",
    SolverName.WINGOPT_CP: "wingopt",
    SolverName.WINGOPT_LS: "wingopt",
    SolverName.CBC: "COIN-OR",
    SolverName.CLP: "COIN-OR",
    SolverName.HIGHS: "HiGHS",
    SolverName.GLOP: "Google",
    SolverName.PDLP: "Google",
    SolverName.CPSAT: "Google",
    SolverName.SCIP: "SCIP",
    SolverName.GLPK: "GLPK",
}
# 同じ系統の中で方式を分ける線の形と印(系統の中での登場順に割り当てる)
# (1 枚の図の系列は 6 本までなので、6 通りあれば同じ系統の中で重ならない)
LINESTYLES: list[str | tuple[int, tuple[int, ...]]] = [
    "-", "--", ":", "-.", (0, (5, 1, 1, 1, 1, 1)), (0, (1, 3)),
]  # fmt: skip
MARKERS = ["o", "s", "^", "D", "v", "P"]

# 時間などの大きさを表す一色の濃淡(青。薄い → 濃い)
SEQUENTIAL = [
    "#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7",
    "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b",
]  # fmt: skip

# 状態の記号(色だけに頼らない)
STATUS_SYMBOL = {
    "optimal": "✓",
    "optimal_inexact": "✓",
    "feasible": "△",
    "not_found": "✗",
    "infeasible": "✗",
    "unbounded": "✗",
    "error": "✗",
    "unsupported": "—",
    "unavailable": "—",
    # ソルバーは最適と申告したが、このベンチが解けたと認めなかった回
    "violated": "✗",
    "over_time": "✗",
}
STATUS_LABEL = {
    "optimal": "最適",
    "optimal_inexact": "最適(誤差を申告)",
    "feasible": "実行可能(最適と未証明)",
    "not_found": "解なし(時間切れ)",
    "infeasible": "実行不能",
    "unbounded": "非有界",
    "error": "エラー",
    "unsupported": "非対応",
    "unavailable": "未導入",
    "violated": "検証で違反",
    "over_time": "時間超過",
}

# 日本語を表示できるフォント(先に見つかったものを使う)
FONTS = ["Yu Gothic", "Meiryo", "Hiragino Sans", "Noto Sans CJK JP", "IPAexGothic", "DejaVu Sans"]


def family(solver: str) -> str:
    return FAMILY_OF[SolverName(solver)]
