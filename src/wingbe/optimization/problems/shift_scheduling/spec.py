"""シフト計画問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
関連:common/problem_spec.py、docs/problems/shift_scheduling.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.shift_scheduling.data_loaders.random import RandomLoader
from wingbe.optimization.problems.shift_scheduling.dtos import ShiftOutput
from wingbe.optimization.problems.shift_scheduling.validator import ShiftValidator
from wingbe.optimization.problems.shift_scheduling.view import ShiftView

_FORMULATIONS = "wingbe.optimization.problems.shift_scheduling.formulations"
_DAILY = (
    "日ごとの割当の 0-1 変数 x[i,d,s](メンバー i が日 d にシフト種別 s をするなら 1)と、"
    "選んだ目的項の補助変数を持つ定式化"
)


def _daily(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"daily_assignment/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.daily_assignment_{modeler.value}:{cls}",
        description=_DAILY,
        doc="shift_scheduling.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="shift_scheduling",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _daily(ModelerName.PULP, "DailyAssignmentPulp"),
                _daily(ModelerName.PYSCIPOPT, "DailyAssignmentPyscipopt"),
                _daily(ModelerName.CPSAT, "DailyAssignmentCpsat"),
                _daily(ModelerName.WINGOPT, "DailyAssignmentWingopt"),
                _daily(ModelerName.HIGHSPY, "DailyAssignmentHighspy"),
                _daily(ModelerName.ORTOOLS, "DailyAssignmentOrtools"),
                _daily(ModelerName.GLPK, "DailyAssignmentGlpk"),
            ]
        },
        validator=ShiftValidator(),
        view=ShiftView(),
        default_constraints=("coverage", "unavailable", "max_consecutive_work", "min_rest_days"),
        default_objective=(
            {"labor_cost": 1.0, "preference_violation": 50.0},
            {"fairness_workload": 1.0},
        ),
        output_type=ShiftOutput,
    )
)
