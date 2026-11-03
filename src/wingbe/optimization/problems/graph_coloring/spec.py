"""グラフ彩色問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

割り当て型(assignment)は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ
UNSUPPORTED)。色型(color)は頂点の色を整数変数で持ち、隣の違いを ≠(all_different)で書く定式化で、
大域制約を書けるモデラー(CP-SAT・wingopt)だけが持つ。関連:common/problem_spec.py、
docs/problems/graph_coloring.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.graph_coloring.data_loaders.random import RandomLoader
from wingbe.optimization.problems.graph_coloring.dtos import ColoringOutput
from wingbe.optimization.problems.graph_coloring.validator import ColoringValidator
from wingbe.optimization.problems.graph_coloring.view import ColoringView

_FORMULATIONS = "wingbe.optimization.problems.graph_coloring.formulations"
_ASSIGNMENT = "割り当て型:x[v,c](頂点 v に色 c)と w[c](色 c を使う)の 0-1 変数"
_COLOR = "色型:c[v](頂点 v の色)と k(色の数)の整数変数と、辺ごとの ≠(all_different)"


def _formulation(kind: str, description: str, modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"{kind}/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.{kind}_{modeler.value}:{cls}",
        description=description,
        doc="graph_coloring.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="graph_coloring",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _formulation("assignment", _ASSIGNMENT, ModelerName.PULP, "AssignmentPulp"),
                _formulation(
                    "assignment", _ASSIGNMENT, ModelerName.PYSCIPOPT, "AssignmentPyscipopt"
                ),
                _formulation("assignment", _ASSIGNMENT, ModelerName.CPSAT, "AssignmentCpsat"),
                _formulation("assignment", _ASSIGNMENT, ModelerName.WINGOPT, "AssignmentWingopt"),
                _formulation("assignment", _ASSIGNMENT, ModelerName.HIGHSPY, "AssignmentHighspy"),
                _formulation("assignment", _ASSIGNMENT, ModelerName.ORTOOLS, "AssignmentOrtools"),
                _formulation("assignment", _ASSIGNMENT, ModelerName.GLPK, "AssignmentGlpk"),
                _formulation("color", _COLOR, ModelerName.CPSAT, "ColorCpsat"),
                _formulation("color", _COLOR, ModelerName.WINGOPT, "ColorWingopt"),
            ]
        },
        validator=ColoringValidator(),
        view=ColoringView(),
        default_constraints=("adjacent_differ", "color_limit"),
        default_objective=({"num_colors": 1.0},),
        output_type=ColoringOutput,
    )
)
