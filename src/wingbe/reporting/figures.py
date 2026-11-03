"""レポートの図(matplotlib → SVG)。1 つの図 = 1 つの問い。

系列が 6 本を超える図は、系統ごとの小さな図に分ける。

- heatmap:インスタンス × 方式の時間と状態(全方式を 1 枚で見る)
- scaling:大きさ × 時間(系統ごとの小さな図。各図に wingopt を重ねる)
- profile:性能プロファイル(Dolan–Moré。最速の何倍以内に何割を解けたか)
- iterations:大きさ × 反復回数
- convergence:時間 × 暫定値(探索の途中経過がある方式だけ)
- solution:解のガントチャート(OutputView.segments)
色と記号は style.py。関連:report.py。
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import polars as pl
from matplotlib import font_manager
from matplotlib.axes import Axes
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.ticker import NullFormatter

from wingbe.optimization.common.output_view_base import Segment
from wingbe.reporting import style

# 入っているフォントだけを候補にする(無いフォントの警告を出さないため)
_INSTALLED = {f.name for f in font_manager.fontManager.ttflist}

plt.rcParams.update(
    {
        "font.family": [f for f in style.FONTS if f in _INSTALLED] or ["DejaVu Sans"],
        "svg.fonttype": "none",
        "axes.edgecolor": style.GRID,
        "axes.labelcolor": style.TEXT_SECONDARY,
        "axes.titlecolor": style.TEXT_PRIMARY,
        "xtick.color": style.TEXT_SECONDARY,
        "ytick.color": style.TEXT_SECONDARY,
        "axes.grid": True,
        "grid.color": style.GRID,
        "grid.linewidth": 0.8,
        "figure.facecolor": style.SURFACE,
        "axes.facecolor": style.SURFACE,
        "savefig.facecolor": style.SURFACE,
        "legend.frameon": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

# 1 つの小さな図に載せる系列の上限
MAX_SERIES = 6


class FigureError(RuntimeError):
    """図を作れなかった(レポートは図を必ず含むため、作れなければエラーにする)。"""


# ===== 方式の並びと見た目 =====


def variant_styles(frame: pl.DataFrame) -> dict[str, dict[str, Any]]:
    """方式 → 線の色・形・印。色は系統、形と印は系統の中での順で決める。"""
    styles: dict[str, dict[str, Any]] = {}
    seen: dict[str, int] = {}
    for variant, solver in (
        frame.select("variant", "solver").unique(maintain_order=True).iter_rows()
    ):
        fam = style.family(solver)
        k = seen.get(fam, 0)
        seen[fam] = k + 1
        styles[variant] = {
            "family": fam,
            "color": style.FAMILY_COLORS[fam],
            "linestyle": style.LINESTYLES[k % len(style.LINESTYLES)],
            "marker": style.MARKERS[k % len(style.MARKERS)],
        }
    return styles


# 他の系統の図に重ねる wingopt の方式の数(wingopt の方式が多いときは、良い順にこの数だけ)
WINGOPT_REFERENCES = 2


def panels(
    styles: dict[str, dict[str, Any]], ranking: list[str] | None = None
) -> list[tuple[str, list[str]]]:
    """小さな図の分け方。1 枚の系列は MAX_SERIES 本まで。

    - wingopt の方式が多い(他の系統を重ねる余地が無い)ときは、wingopt だけの図を先に作り、
      他の系統の図には ranking(良い順)の上位 WINGOPT_REFERENCES 本だけを重ねる
    - それ以外は、系統ごとに 1 枚(多ければ複数に分ける)で、各図に wingopt の全方式を重ねる
    """
    by_family: dict[str, list[str]] = {}
    for variant, s in styles.items():
        by_family.setdefault(s["family"], []).append(variant)
    wingopt = by_family.pop("wingopt", [])
    if not by_family:
        return _chunked("wingopt", [], wingopt, MAX_SERIES)
    result: list[tuple[str, list[str]]] = []
    reference = wingopt
    if MAX_SERIES - len(wingopt) < 2:
        order = [v for v in (ranking or []) if v in wingopt] + [
            v for v in wingopt if v not in (ranking or [])
        ]
        reference = order[:WINGOPT_REFERENCES]
        result += _chunked("wingopt", [], order, MAX_SERIES)
    for fam in style.FAMILY_COLORS:
        if fam in by_family:
            result += _chunked(fam, reference, by_family[fam], MAX_SERIES - len(reference))
    return result


def _chunked(
    family: str, reference: list[str], variants: list[str], room: int
) -> list[tuple[str, list[str]]]:
    """variants を room 本ずつに分け、各図の先頭に reference を重ねる。"""
    chunks = [variants[k : k + room] for k in range(0, len(variants), room)]
    named = []
    for k, chunk in enumerate(chunks, start=1):
        part = f"({k}/{len(chunks)})" if len(chunks) > 1 else ""
        title = f"{family}{part}" + (" と wingopt" if reference else "")
        named.append((title, reference + chunk))
    return named


def _small_multiples(
    frame: pl.DataFrame,
    path: Path,
    title: str,
    draw: Callable[[Axes, str, dict[str, Any]], bool],
    xlabel: str,
    ylabel: str,
    log_y: bool = True,
) -> Path:
    """系統ごとの小さな図を並べ、各図で draw(ax, 方式, 見た目) を呼ぶ。1 本も描けなければエラー。"""
    styles = variant_styles(frame)
    groups = panels(styles, ranking(frame))
    cols = min(3, len(groups))
    rows = math.ceil(len(groups) / cols)
    fig, axes = plt.subplots(
        rows, cols, figsize=(4.2 * cols, 3.2 * rows), squeeze=False, sharey=True
    )
    drawn = 0
    for ax, (name, series) in zip(axes.flat, groups, strict=False):
        in_panel = sum(int(draw(ax, variant, styles[variant])) for variant in series)
        drawn += in_panel
        ax.set_title(name, fontsize=10, loc="left")
        if log_y:
            ax.set_yscale("log")
        if in_panel:
            ax.legend(fontsize=8, loc="best")
        else:
            # この系統の方式は 1 本も描けなかった(全て未解決など)
            ax.text(
                0.5,
                0.5,
                "描ける値なし",
                transform=ax.transAxes,
                ha="center",
                color=style.TEXT_PRIMARY,
            )
    for ax in axes.flat[len(groups) :]:
        ax.set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel(xlabel)
    for ax in axes[:, 0]:
        ax.set_ylabel(ylabel)
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, color=style.TEXT_PRIMARY)
    if drawn == 0:
        plt.close(fig)
        raise FigureError(f"{title}:描ける値が 1 つも無い")
    return _save(fig, path)


def ranking(frame: pl.DataFrame) -> list[str]:
    """方式を良い順に並べる(解けた数の多い順 → 時間の幾何平均の小さい順。未解決は時間制限の値)。"""
    if "t_or_limit" not in frame.columns:
        return list(frame["variant"].unique(maintain_order=True))
    scores = frame.group_by("variant").agg(
        pl.col("solved").sum().alias("solved"),
        (pl.col("t_or_limit") + 1e-3).log().mean().alias("log_t"),
    )
    return scores.sort(["solved", "log_t"], descending=[True, False])["variant"].to_list()


def _save(fig: Any, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)
    return path


def _instances(frame: pl.DataFrame) -> list[tuple[int, str]]:
    return sorted(set(frame.select("instance_index", "instance").iter_rows()))


# ===== 図 =====


def heatmap(frame: pl.DataFrame, path: Path) -> Path:
    """インスタンス × 方式の、解けた回の時間のシフト付き幾何平均と状態。"""
    instances = _instances(frame)
    variants = list(variant_styles(frame))
    values: list[list[float]] = []
    labels: list[list[str]] = []
    for variant in variants:
        row_values, row_labels = [], []
        for index, _ in instances:
            part = frame.filter(pl.col("variant") == variant, pl.col("instance_index") == index)
            solved = part.filter(pl.col("solved"))
            if solved.height:
                t = solved["t"].to_list()
                value = math.exp(sum(math.log(v + 1e-3) for v in t) / len(t))
                row_values.append(value)
                row_labels.append(
                    f"{value:.3g}"
                    + ("" if solved.height == part.height else f"\n{solved.height}/{part.height}")
                )
            else:
                # outcome はソルバーの状態に、このベンチの判定(検証で違反・時間超過)を重ねたもの
                statuses = sorted(set(part["outcome"].to_list()))
                row_values.append(math.nan)
                row_labels.append("\n".join(style.STATUS_LABEL.get(s, s) for s in statuses[:2]))
        values.append(row_values)
        labels.append(row_labels)
    finite = [v for row in values for v in row if not math.isnan(v)]
    if not finite:
        raise FigureError("ヒートマップ:解けた回が 1 つも無い")
    low, high = math.log10(min(finite)), math.log10(max(finite))
    if high - low < 1e-9:
        high = low + 1
    steps = len(style.SEQUENTIAL)
    bounds = [10 ** (low + (high - low) * k / steps) for k in range(steps + 1)]
    cmap = ListedColormap(style.SEQUENTIAL).with_extremes(bad=style.MISSING)
    norm = BoundaryNorm(bounds, cmap.N)
    # インスタンスが少なくても題と色の目盛りの見出しが切れない幅にする
    width = max(8.0, 1.6 + 1.25 * len(instances))
    fig, ax = plt.subplots(figsize=(width, 0.9 + 0.42 * len(variants)))
    image = ax.imshow(values, cmap=cmap, norm=norm, aspect="auto")
    ax.grid(False)
    ax.set_xticks(range(len(instances)), [label for _, label in instances])
    ax.set_yticks(range(len(variants)), variants)
    ax.tick_params(length=0)
    for r, row in enumerate(labels):
        for c, text in enumerate(row):
            dark = not math.isnan(values[r][c]) and norm(values[r][c]) >= steps * 0.55
            ax.text(
                c,
                r,
                text,
                ha="center",
                va="center",
                fontsize=7,
                color=style.SURFACE if dark else style.TEXT_PRIMARY,
            )
    # セルの間に背景色の隙間を入れる
    ax.set_xticks([x - 0.5 for x in range(1, len(instances))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(variants))], minor=True)
    ax.grid(which="minor", color=style.SURFACE, linewidth=2)
    for spine in ax.spines.values():
        spine.set_visible(False)
    bar = fig.colorbar(image, ax=ax, fraction=0.04, pad=0.02)
    bar.set_label("時間 [秒](解けた回の幾何平均)")
    bar.ax.tick_params(labelsize=7)
    ax.set_title(
        "インスタンス × 方式の時間(灰色は解けなかった。n/m は解けた回数)", loc="left", fontsize=11
    )
    return _save(fig, path)


def scaling(frame: pl.DataFrame, path: Path) -> Path:
    """大きさ(変数の数)× 時間。解けた回だけの幾何平均。"""
    sizes = _sizes(frame)

    def draw(ax: Axes, variant: str, s: dict[str, Any]) -> bool:
        points = []
        for index, x in sizes:
            solved = frame.filter(
                pl.col("variant") == variant, pl.col("instance_index") == index, pl.col("solved")
            )
            if solved.height:
                t = solved["t"].to_list()
                points.append((x, math.exp(sum(math.log(v + 1e-3) for v in t) / len(t))))
        if not points:
            return False
        xs, ys = zip(*points, strict=True)
        ax.plot(
            xs,
            ys,
            label=variant,
            color=s["color"],
            linestyle=s["linestyle"],
            marker=s["marker"],
            linewidth=2,
            markersize=6,
            markeredgecolor=style.SURFACE,
        )
        ax.set_xscale("log")
        # 補助目盛りの数字(2×10³ など)は重なって読めないので出さない
        ax.xaxis.set_minor_formatter(NullFormatter())
        return True

    return _small_multiples(
        frame,
        path,
        "大きさごとの時間(解けた回のみ。点が無い大きさは解けなかった)",
        draw,
        "変数の数",
        "時間 [秒]",
    )


def profile(frame: pl.DataFrame, path: Path) -> Path:
    """性能プロファイル:各入力で最速の τ 倍以内に解けた割合 ρ(τ)。左上ほど良い。"""
    problems = sorted(set(frame.select("instance_index", "seed", "repeat").iter_rows()))
    best: dict[tuple[int, int, int], float] = {}
    for index, seed, repeat, t in (
        frame.filter(pl.col("solved")).select("instance_index", "seed", "repeat", "t").iter_rows()
    ):
        key = (index, seed, repeat)
        best[key] = min(best.get(key, math.inf), max(t, 1e-6))
    if not best:
        raise FigureError("性能プロファイル:解けた回が 1 つも無い")

    def draw(ax: Axes, variant: str, s: dict[str, Any]) -> bool:
        part = frame.filter(pl.col("variant") == variant)
        ratios = []
        for index, seed, repeat, t, solved in part.select(
            "instance_index", "seed", "repeat", "t", "solved"
        ).iter_rows():
            key = (index, seed, repeat)
            ratios.append(max(t, 1e-6) / best[key] if solved and key in best else math.inf)
        if not ratios:
            return False
        taus = sorted({r for r in ratios if math.isfinite(r)} | {1.0})
        xs, ys = [], []
        for tau in taus:
            xs.append(tau)
            ys.append(sum(r <= tau for r in ratios) / len(problems))
        ax.step(
            xs,
            ys,
            where="post",
            label=variant,
            color=s["color"],
            linestyle=s["linestyle"],
            linewidth=2,
        )
        ax.set_xscale("log", base=2)
        # 上に余白を取り、全てで最速の方式(ρ = 1 の水平線)が枠に隠れないようにする
        ax.set_ylim(0, 1.08)
        return True

    return _small_multiples(
        frame,
        path,
        "性能プロファイル(最速の τ 倍以内に解けた割合。左上ほど良い)",
        draw,
        "τ(最速の何倍か)",
        "解けた割合 ρ(τ)",
        log_y=False,
    )


def iterations(frame: pl.DataFrame, path: Path) -> Path:
    """大きさ(変数の数)× 反復回数(単体法・内点法などの合計)。"""
    sizes = _sizes(frame)

    def draw(ax: Axes, variant: str, s: dict[str, Any]) -> bool:
        points = []
        for index, x in sizes:
            part = frame.filter(
                pl.col("variant") == variant, pl.col("instance_index") == index, pl.col("solved")
            )
            values = part["iterations"].drop_nulls().to_list()
            if values:
                points.append((x, max(1.0, sum(values) / len(values))))
        if not points:
            return False
        xs, ys = zip(*points, strict=True)
        ax.plot(
            xs,
            ys,
            label=variant,
            color=s["color"],
            linestyle=s["linestyle"],
            marker=s["marker"],
            linewidth=2,
            markersize=6,
            markeredgecolor=style.SURFACE,
        )
        ax.set_xscale("log")
        # 補助目盛りの数字(2×10³ など)は重なって読めないので出さない
        ax.xaxis.set_minor_formatter(NullFormatter())
        return True

    return _small_multiples(
        frame,
        path,
        "大きさごとの反復回数(解けた回の平均。取れない方式は無し)",
        draw,
        "変数の数",
        "反復回数",
    )


# 収束の図の縦軸の上限(最良値との差 [%])。最初の粗い解で目盛りが潰れないよう、ここで切る
CONVERGENCE_MAX_GAP_PCT = 20.0


def convergence(
    series: dict[str, list[tuple[float, float]]], frame: pl.DataFrame, path: Path
) -> Path:
    """時間 × 暫定値の最良値との差 [%](方式ごとの探索の途中経過)。series は 方式 → [(時刻, 値)]。

    差 = (暫定値 − 全方式の最良値) / |最良値| × 100。最初の粗い解は差が大きく、そのままでは方式の
    違いが見えないので、縦軸は CONVERGENCE_MAX_GAP_PCT で切る(切った区間は上端に張り付く)。
    """
    best = min(value for points in series.values() for _, value in points)
    scale = max(abs(best), 1e-9)

    def draw(ax: Axes, variant: str, s: dict[str, Any]) -> bool:
        points = series.get(variant)
        if not points:
            return False
        xs = [t for t, _ in points]
        ys = [min(100 * (v - best) / scale, CONVERGENCE_MAX_GAP_PCT) for _, v in points]
        ax.step(xs, ys, where="post", label=variant, color=s["color"],
                linestyle=s["linestyle"], linewidth=2)  # fmt: skip
        ax.set_ylim(-0.02 * CONVERGENCE_MAX_GAP_PCT, CONVERGENCE_MAX_GAP_PCT * 1.05)
        return True

    return _small_multiples(
        frame,
        path,
        "暫定値の収束(最も大きいインスタンス・最初の seed。"
        f"{CONVERGENCE_MAX_GAP_PCT:.0f}% より上は上端で切る)",
        draw,
        "時間 [秒]",
        "最良値との差 [%]",
        log_y=False,
    )


def solution(segments: Sequence[Segment], title: str, path: Path, max_lanes: int = 12) -> Path:
    """解のガントチャート(行 = lane、棒 = 区間)。行が多いときは先頭の max_lanes 行だけ描く。"""
    lanes = list(dict.fromkeys(s.lane for s in segments))[:max_lanes]
    if not lanes:
        raise FigureError("解の図:区間が 1 つも無い")
    fig, ax = plt.subplots(figsize=(8, 0.9 + 0.36 * len(lanes)))
    for row, lane in enumerate(lanes):
        for k, seg in enumerate(s for s in segments if s.lane == lane):
            # 隣り合う棒は濃淡を交互にし、背景色の隙間で区切る
            color = style.SEQUENTIAL[7 if k % 2 == 0 else 4]
            ax.barh(
                row,
                seg.end - seg.start,
                left=seg.start,
                height=0.7,
                color=color,
                edgecolor=style.SURFACE,
                linewidth=2,
            )
            if seg.end - seg.start > 0.06 * max(s.end for s in segments):
                ax.text(
                    (seg.start + seg.end) / 2,
                    row,
                    seg.label,
                    ha="center",
                    va="center",
                    fontsize=7,
                    color=style.SURFACE if k % 2 == 0 else style.TEXT_PRIMARY,
                )
    ax.set_yticks(range(len(lanes)), lanes)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_title(title, loc="left", fontsize=11)
    return _save(fig, path)


def _sizes(frame: pl.DataFrame) -> list[tuple[int, float]]:
    """インスタンス → 大きさ(変数の数。方式で違えば最大)。"""
    sizes = (
        frame.filter(pl.col("num_vars").is_not_null())
        .group_by("instance_index")
        .agg(pl.col("num_vars").max())
        .sort("instance_index")
    )
    return [(int(i), float(v)) for i, v in sizes.iter_rows()]
