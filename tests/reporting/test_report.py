"""レポートのテスト:小さな実験を実際に解き、必須の節と図がそろったレポートができること。
図が作れないとき(解けた回が無い)はエラーで止まること。
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from wingbe.benchmark.experiment import Experiment
from wingbe.benchmark.runner import run_experiment
from wingbe.reporting import figures
from wingbe.reporting.report import build

# docs/reports/README.md の「レポートの構成」と同じ順
SECTIONS = [
    "結論",
    "結論:方式ごとの要約",
    "問題",
    "比べた定式化とソルバー",
    "結果のまとめ:インスタンス × 方式",
    "結果のまとめ:性能プロファイル",
    "結果のまとめ:大きさごとの時間",
    "詳細:反復回数",
    "詳細:インスタンスごとの値",
    "実験条件",
]


def experiment(variants: list[dict[str, object]]) -> Experiment:
    return Experiment.model_validate(
        {
            "name": "report_test",
            "problem": "transportation",
            "run": {"timelimit": 10, "seeds": [0]},
            "instances": [
                {"name": "4x5", "loader": "random", "params": {"num_sources": 4, "num_sinks": 5}},
                {"name": "6x8", "loader": "random", "params": {"num_sources": 6, "num_sinks": 8}},
            ],
            "variants": variants,
        }
    )


def test_report_has_every_section_and_figure(tmp_path: Path) -> None:
    exp = experiment(
        [
            {"name": "wingopt", "formulation": "route/wingopt", "solver": "wingopt.lp"},
            {"name": "highs", "formulation": "route/highspy", "solver": "highs"},
            {"name": "glop", "formulation": "route/ortools", "solver": "glop"},
        ]
    )
    run_experiment(exp, tmp_path / "results")
    path = build(exp, tmp_path / "results", tmp_path / "reports")
    text = path.read_text(encoding="utf-8")
    headings = re.findall(r"^## (.+)$", text, flags=re.M)
    assert headings == SECTIONS
    assert text.startswith("---\nmarp: true")
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    # 解の例・ヒートマップ・性能プロファイル・大きさごとの時間・詳細(反復回数)
    assert len(images) == 5
    for image in images:
        assert (path.parent / image).exists(), image
    assert "正しさの食い違いはありません" in text


def test_report_fails_without_any_solved_run(tmp_path: Path) -> None:
    # LP 専用のソルバーだけで MIP を解くと、全て非対応で図が作れない
    exp = Experiment.model_validate(
        {
            "name": "report_unsolved",
            "problem": "bin_packing",
            "run": {"timelimit": 5, "seeds": [0]},
            "instances": [{"loader": "random", "params": {"num_items": 4}}],
            "variants": [{"name": "glop", "formulation": "assignment/ortools", "solver": "glop"}],
        }
    )
    run_experiment(exp, tmp_path / "results")
    with pytest.raises(figures.FigureError):
        build(exp, tmp_path / "results", tmp_path / "reports")
