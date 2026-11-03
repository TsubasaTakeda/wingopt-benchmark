"""ジョブショップスケジューリング問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

選言型(disjunctive)は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ
UNSUPPORTED)。区間型(interval)は作業を区間にして機械ごとに no_overlap を足す定式化で、
スケジューリングの制約を書けるモデラー(CP-SAT・wingopt)だけが持つ。
関連:common/problem_spec.py、docs/problems/job_shop.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.job_shop.data_loaders.random import RandomLoader
from wingbe.optimization.problems.job_shop.dtos import JobShopOutput
from wingbe.optimization.problems.job_shop.validator import JobShopValidator
from wingbe.optimization.problems.job_shop.view import JobShopView

_FORMULATIONS = "wingbe.optimization.problems.job_shop.formulations"
_DISJUNCTIVE = "選言型:開始時刻 s(整数)と、同じ機械の作業の組の順序 y(0-1)の大きな M"
_INTERVAL = "区間型:開始時刻 s(整数)の区間と、機械ごとの no_overlap"


def _formulation(kind: str, description: str, modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"{kind}/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.{kind}_{modeler.value}:{cls}",
        description=description,
        doc="job_shop.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="job_shop",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _formulation("disjunctive", _DISJUNCTIVE, ModelerName.PULP, "DisjunctivePulp"),
                _formulation(
                    "disjunctive", _DISJUNCTIVE, ModelerName.PYSCIPOPT, "DisjunctivePyscipopt"
                ),
                _formulation("disjunctive", _DISJUNCTIVE, ModelerName.CPSAT, "DisjunctiveCpsat"),
                _formulation(
                    "disjunctive", _DISJUNCTIVE, ModelerName.WINGOPT, "DisjunctiveWingopt"
                ),
                _formulation(
                    "disjunctive", _DISJUNCTIVE, ModelerName.HIGHSPY, "DisjunctiveHighspy"
                ),
                _formulation(
                    "disjunctive", _DISJUNCTIVE, ModelerName.ORTOOLS, "DisjunctiveOrtools"
                ),
                _formulation("disjunctive", _DISJUNCTIVE, ModelerName.GLPK, "DisjunctiveGlpk"),
                _formulation("interval", _INTERVAL, ModelerName.CPSAT, "IntervalCpsat"),
                _formulation("interval", _INTERVAL, ModelerName.WINGOPT, "IntervalWingopt"),
            ]
        },
        validator=JobShopValidator(),
        view=JobShopView(),
        default_constraints=("precedence", "no_overlap", "completion"),
        default_objective=({"makespan": 1.0},),
        output_type=JobShopOutput,
    )
)
