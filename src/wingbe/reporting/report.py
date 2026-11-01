"""実験の結果からレポート(Markdown + 図)を作る。

原稿は docs/reports/<実験>.md、図は docs/reports/<実験>/。

同じ Markdown を MkDocs(閲覧)と Marp(スライド)の両方で使う(区切りの --- がスライドの境目)。
地の文はテンプレート(templates/report.md.j2)の定型文だけで、数値と図は全て結果から作る。
図が 1 つでも作れなければエラーにする(規則は docs/reports/README.md)。
関連:figures.py、benchmark/results.py。
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import polars as pl
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from wingbe.benchmark.experiment import Experiment, load_experiment
from wingbe.benchmark.records import ROOT, RunRecord
from wingbe.benchmark.results import TIME_SHIFT_SEC, load_records, shifted_geomean, to_frame
from wingbe.benchmark.runner import results_dir
from wingbe.reporting import figures, style

REPORTS = ROOT / "docs" / "reports"
TEMPLATES = Path(__file__).resolve().parent / "templates"


@dataclass
class VariantSummary:
    name: str
    formulation: str
    solver: str
    family: str
    settings: str
    runs: int
    solved: int
    statuses: str
    time_solved: float | None
    time_penalized: float
    mean_iterations: float | None
    violations: int
    mismatches: int


@dataclass
class ReportData:
    experiment: Experiment
    frame: pl.DataFrame
    summaries: list[VariantSummary]
    conclusion: list[str]
    problems: list[str]
    problem_summary: list[str]
    detail_header: list[str]
    detail_rows: list[list[str]]
    environment: dict[str, Any]
    figures: dict[str, str] = field(default_factory=dict)
    problem_intro: str = ""
    problem_doc: str = ""
    period: str = ""


def measured(frame: pl.DataFrame) -> pl.DataFrame:
    """比べる時間 t を足す:ソルバー自身の時間(無ければ壁時計の求解時間)。"""
    optimal = pl.col("status").is_in(["optimal", "optimal_inexact"])
    return frame.with_columns(
        pl.coalesce(pl.col("solver_time_sec"), pl.col("solve_time_sec")).alias("t"),
        # 結果:ソルバーの状態に、このベンチの判定(検証で違反・時間超過)を重ねたもの
        pl.when(optimal & ~pl.col("feasible"))
        .then(pl.lit("violated"))
        .when(optimal & ~pl.col("within_timelimit"))
        .then(pl.lit("over_time"))
        .otherwise(pl.col("status"))
        .alias("outcome"),
    ).with_columns(
        pl.when(pl.col("solved"))
        .then(pl.col("t"))
        .otherwise(pl.col("timelimit_sec"))
        .alias("t_or_limit")
    )


def summarize(experiment: Experiment, frame: pl.DataFrame) -> list[VariantSummary]:
    """方式ごとの要約。並びは、解けた数の多い順 → シフト付き幾何平均の小さい順。"""
    summaries = []
    for variant in experiment.variants:
        part = frame.filter(pl.col("variant") == variant.name)
        if part.height == 0:
            continue
        solved = part.filter(pl.col("solved"))
        counts: dict[str, int] = {}
        for status in part["outcome"].to_list():
            counts[status] = counts.get(status, 0) + 1
        statuses = " ".join(
            f"{style.STATUS_SYMBOL.get(s, '?')}{style.STATUS_LABEL.get(s, s)} {n}"
            for s, n in sorted(counts.items(), key=lambda kv: -kv[1])
        )
        settings = ", ".join(f"{k}={v}" for k, v in variant.solver_params.items())
        if variant.constraints is not None:
            settings = ", ".join(filter(None, [settings, "制約=" + "+".join(variant.constraints)]))
        mean = solved["iterations"].drop_nulls().mean()
        summaries.append(
            VariantSummary(
                name=variant.name,
                formulation=variant.formulation,
                solver=variant.solver.value,
                family=style.family(variant.solver.value),
                settings=settings or "既定",
                runs=part.height,
                solved=solved.height,
                statuses=statuses,
                time_solved=_geomean(solved["t"].to_list()) if solved.height else None,
                time_penalized=shifted_geomean(part["t_or_limit"].to_list()),
                mean_iterations=float(mean) if isinstance(mean, int | float) else None,
                violations=int(part["num_violations"].fill_null(0).sum()),
                mismatches=int(part["num_mismatches"].fill_null(0).sum()),
            )
        )
    return sorted(summaries, key=lambda s: (-s.solved, s.time_penalized))


def _geomean(values: list[float]) -> float:
    return math.exp(sum(math.log(max(v, 1e-6)) for v in values) / len(values))


def conclusion(summaries: list[VariantSummary], frame: pl.DataFrame) -> list[str]:
    """結論の 3 行(定型文に数値を入れる)。"""
    best = summaries[0]
    lines = [
        f"最も良い方式は {best.name}(解けた数 {best.solved}/{best.runs}、"
        f"時間の幾何平均 {_sec(best.time_solved)})。"
    ]
    wingopt = [s for s in summaries if s.family == "wingopt" and s.solved]
    if not wingopt:
        lines.append("wingopt はどのインスタンスも解けなかった。")
    elif wingopt[0].name == best.name:
        lines.append(f"wingopt の {best.name} が最も良い方式。")
    else:
        w = wingopt[0]
        # 倍率は順位と同じ指標(シフト付き幾何平均。解けなかった回は時間制限の値)で比べる。
        # 解けた回だけの時間で比べると、易しい回だけを解いた方式が速く見えてしまうため
        ratio = w.time_penalized / best.time_penalized
        lines.append(
            f"wingopt で最も良いのは {w.name}(解けた数 {w.solved}/{w.runs}、"
            f"シフト付きの時間で {best.name} の {ratio:.1f} 倍)。"
        )
    largest = frame["instance_index"].max()
    big = frame.filter(pl.col("instance_index") == largest, pl.col("solved"))
    if big.height:
        fastest = big.group_by("variant").agg(pl.col("t").mean()).sort("t").row(0)
        label = frame.filter(pl.col("instance_index") == largest)["instance"][0]
        lines.append(f"最も大きい {label} で最速は {fastest[0]}({_sec(fastest[1])})。")
    return lines


def correctness_summary(frame: pl.DataFrame) -> list[str]:
    """正しさの食い違いを方式ごとに 1 行にまとめたもの(結論のすぐ下に出す)。"""
    lines = []
    for variant in frame["variant"].unique(maintain_order=True).to_list():
        part = frame.filter(pl.col("variant") == variant)
        violations = int(part["num_violations"].fill_null(0).sum())
        mismatches = int(part["num_mismatches"].fill_null(0).sum())
        errors = part.filter(pl.col("status") == "error").height
        bad = part.filter(
            (pl.col("num_violations").fill_null(0) > 0)
            | (pl.col("num_mismatches").fill_null(0) > 0)
            | (pl.col("status") == "error")
        ).height
        if bad:
            lines.append(
                f"{variant}:{bad}/{part.height} 回(制約の違反 計 {violations} 件・"
                f"目的値の食い違い 計 {mismatches} 件・エラー {errors} 回)"
            )
    return lines


def correctness_problems(frame: pl.DataFrame) -> list[str]:
    """正しさの食い違い(違反・目的値の再計算の不一致・エラー)。レポートの先頭に出す。"""
    rows = frame.filter(
        (pl.col("num_violations").fill_null(0) > 0)
        | (pl.col("num_mismatches").fill_null(0) > 0)
        | (pl.col("status") == "error")
    )
    problems = []
    for variant, instance, seed, status, violations, mismatches, reason in rows.select(
        "variant", "instance", "seed", "status", "num_violations", "num_mismatches", "reason"
    ).iter_rows():
        if status == "error":
            first_line = (reason or "").splitlines()[0][:80] if reason else ""
            problems.append(f"{variant} | {instance} | seed {seed}:エラー({first_line})")
        else:
            problems.append(
                f"{variant} | {instance} | seed {seed}:制約の違反 {violations or 0} 件、"
                f"目的値の食い違い {mismatches or 0} 件"
            )
    return problems


def detail_table(
    frame: pl.DataFrame, summaries: list[VariantSummary]
) -> tuple[list[str], list[list[str]]]:
    """方式 × インスタンスの表(状態の記号・時間の平均・解けた回数)。"""
    instances = sorted(set(frame.select("instance_index", "instance").iter_rows()))
    header = ["方式", *[label for _, label in instances]]
    rows = []
    for s in summaries:
        cells = [s.name]
        for index, _ in instances:
            part = frame.filter(pl.col("variant") == s.name, pl.col("instance_index") == index)
            solved = part.filter(pl.col("solved"))
            if solved.height:
                mark = "✓" if solved.height == part.height else "△"
                cells.append(
                    f"{mark} {_sec(_geomean(solved['t'].to_list()))}({solved.height}/{part.height})"
                )
            else:
                statuses = sorted(set(part["outcome"].to_list()))
                cells.append(
                    " ".join(
                        style.STATUS_SYMBOL.get(x, "?") + style.STATUS_LABEL.get(x, x)
                        for x in statuses
                    )
                )
        rows.append(cells)
    return header, rows


def convergence_series(records: list[RunRecord]) -> dict[str, list[tuple[float, float]]]:
    """最も大きいインスタンス・最初の seed の、方式ごとの (時刻, 暫定値)。"""
    if not records:
        return {}
    largest = max(r.run.instance_index for r in records)
    first_seed = min(r.run.request.seed for r in records if r.run.instance_index == largest)
    series: dict[str, list[tuple[float, float]]] = {}
    for r in records:
        if (
            r.run.instance_index != largest
            or r.run.request.seed != first_seed
            or r.run.repeat_index
        ):
            continue
        stages = r.result.log.stages
        points = [
            (row.time_sec, row.objective)
            for row in (stages[0].rows if stages else [])
            if row.objective is not None
        ]
        if len(points) >= 1:
            series[r.run.variant] = points
    return series


def build_figures(data: ReportData, records: list[RunRecord], out: Path) -> dict[str, str]:
    """全ての図を作り、名前 → レポートからの相対パスを返す。"""
    name = data.experiment.name
    rel = lambda path: f"{name}/{path.name}"  # noqa: E731
    frame = data.frame
    result = {
        "heatmap": rel(figures.heatmap(frame, out / "heatmap.svg")),
        "scaling": rel(figures.scaling(frame, out / "scaling.svg")),
        "profile": rel(figures.profile(frame, out / "profile.svg")),
    }
    # 詳細の図:反復回数(取れる方式があれば)と、暫定値の収束(途中経過が 2 点以上ある方式があれば)。
    # どちらも作れなければエラー(図を必ず入れるため)
    if frame["iterations"].drop_nulls().len():
        result["iterations"] = rel(figures.iterations(frame, out / "iterations.svg"))
    series = convergence_series(records)
    # 途中経過が 2 点以上ある方式が 2 つ以上あるときだけ(1 方式だけでは比べられない)。
    # 描くのはその方式だけ(空の小さな図を作らない)
    moving = {variant: points for variant, points in series.items() if len(points) > 1}
    if len(moving) >= 2:
        shown = frame.filter(pl.col("variant").is_in(list(moving)))
        result["convergence"] = rel(figures.convergence(moving, shown, out / "convergence.svg"))
    if "iterations" not in result and "convergence" not in result:
        raise figures.FigureError("詳細の図:反復回数も途中経過も無い")
    result["solution"] = rel(_solution_figure(data, records, out / "solution.svg"))
    return result


def _solution_figure(data: ReportData, records: list[RunRecord], path: Path) -> Path:
    """最も小さいインスタンスで、最も良い方式の解のガントチャート。"""
    spec = data.experiment.spec
    best_name = data.summaries[0].name
    candidates = [
        r
        for r in records
        if r.result.output is not None
        and r.result.validation is not None
        and r.result.validation.feasible
    ]
    if not candidates:
        raise figures.FigureError("解の図:検証を通った解が 1 つも無い")
    smallest = min(r.run.instance_index for r in candidates)
    chosen = min(
        (r for r in candidates if r.run.instance_index == smallest),
        key=lambda r: (r.run.variant != best_name, r.run.request.seed),
    )
    request = chosen.run.request
    data_in = spec.loaders[request.loader].load(request.loader_params, request.seed)
    output = spec.output_type.model_validate(chosen.result.output)
    segments = spec.view.segments(data_in, output)
    title = f"解の例:{chosen.run.instance_label} / seed {request.seed} / {chosen.run.variant}"
    return figures.solution(segments, title, path)


def problem_intro(problem: str) -> tuple[str, str]:
    """問題の解説の、最初の段落(要約)とファイル名。"""
    doc = ROOT / "docs" / "problems" / f"{problem}.md"
    text = doc.read_text(encoding="utf-8")
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip() and not p.startswith("#")]
    return paragraphs[0], doc.name


def environment_summary(records: list[RunRecord]) -> dict[str, Any]:
    env = records[0].environment
    return {
        "platform": env.platform,
        "processor": env.processor,
        "cpu_count": env.cpu_count,
        "python": env.python,
        "packages": {k: v for k, v in env.packages.items() if v},
        "commits": env.commits,
        "wingopt_build": env.wingopt_build.label
        if env.wingopt_build
        else "記録なし(editable install)",
    }


def build(experiment: Experiment, results_root: Path, reports_dir: Path = REPORTS) -> Path:
    """レポートを作り、Markdown のパスを返す(図は reports_dir/<実験>/)。"""
    out_dir = results_dir(results_root, experiment)
    records = load_records(experiment, out_dir)
    if not records:
        raise FileNotFoundError(f"{out_dir} に結果がありません。先に just bench を実行してください")
    frame = measured(to_frame(records))
    summaries = summarize(experiment, frame)
    header, rows = detail_table(frame, summaries)
    intro, doc_name = problem_intro(experiment.problem)
    started = sorted(r.started_at for r in records)
    data = ReportData(
        experiment=experiment,
        frame=frame,
        summaries=summaries,
        conclusion=conclusion(summaries, frame),
        problems=correctness_problems(frame),
        problem_summary=correctness_summary(frame),
        detail_header=header,
        detail_rows=rows,
        environment=environment_summary(records),
        problem_intro=intro,
        problem_doc=doc_name,
        period=f"{started[0]} 〜 {started[-1]}",
    )
    figure_dir = reports_dir / experiment.name
    # 図のディレクトリは生成物だけを置く。前回の図が残らないよう消してから作る
    for stale in figure_dir.glob("*.svg"):
        stale.unlink()
    data.figures = build_figures(data, records, figure_dir)
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["sec"] = _sec
    env.filters["num"] = lambda v: "-" if v is None else f"{v:,.0f}"
    text = env.get_template("report.md.j2").render(d=data, shift=TIME_SHIFT_SEC, params=json.dumps)
    path = reports_dir / f"{experiment.name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def build_from_config(config: Path, results_root: Path) -> Path:
    return build(load_experiment(config), results_root)


def _sec(value: float | None) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "-"
    if value < 0.01:
        return f"{value * 1000:.2f} ms"
    if value < 10:
        return f"{value:.3f} s"
    return f"{value:.1f} s"
