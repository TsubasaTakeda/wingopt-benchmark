"""一般化割当問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
関連:common/problem_spec.py、docs/problems/generalized_assignment.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.generalized_assignment.data_loaders.random import RandomLoader
from wingbe.optimization.problems.generalized_assignment.dtos import GapOutput
from wingbe.optimization.problems.generalized_assignment.validator import GapValidator
from wingbe.optimization.problems.generalized_assignment.view import GapView

_FORMULATIONS = "wingbe.optimization.problems.generalized_assignment.formulations"
_ASSIGNMENT = "割り当ての 0-1 変数 x[i,j](担当 i が仕事 j をするなら 1)だけを持つ定式化"


def _assignment(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"assignment/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.assignment_{modeler.value}:{cls}",
        description=_ASSIGNMENT,
        doc="generalized_assignment.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="generalized_assignment",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _assignment(ModelerName.PULP, "AssignmentPulp"),
                _assignment(ModelerName.PYSCIPOPT, "AssignmentPyscipopt"),
                _assignment(ModelerName.CPSAT, "AssignmentCpsat"),
                _assignment(ModelerName.WINGOPT, "AssignmentWingopt"),
                _assignment(ModelerName.HIGHSPY, "AssignmentHighspy"),
                _assignment(ModelerName.ORTOOLS, "AssignmentOrtools"),
                _assignment(ModelerName.GLPK, "AssignmentGlpk"),
            ]
        },
        validator=GapValidator(),
        view=GapView(),
        default_constraints=("job_is_assigned", "capacity"),
        default_objective=({"assignment_cost": 1.0},),
        output_type=GapOutput,
    )
)
