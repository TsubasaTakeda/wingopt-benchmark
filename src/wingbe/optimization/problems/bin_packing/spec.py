"""箱詰め問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
関連:common/problem_spec.py、docs/problems/bin_packing.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.bin_packing.data_loaders.random import RandomLoader
from wingbe.optimization.problems.bin_packing.dtos import BinPackingOutput
from wingbe.optimization.problems.bin_packing.validator import BinPackingValidator
from wingbe.optimization.problems.bin_packing.view import BinPackingView

_FORMULATIONS = "wingbe.optimization.problems.bin_packing.formulations"
_ASSIGNMENT = "割り当て型:x[i,b](品物 i を箱 b へ)と y[b](箱 b を使う)の 0-1 変数"


def _assignment(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"assignment/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.assignment_{modeler.value}:{cls}",
        description=_ASSIGNMENT,
        doc="bin_packing.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="bin_packing",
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
        validator=BinPackingValidator(),
        view=BinPackingView(),
        default_constraints=("item_is_assigned", "capacity"),
        default_objective=({"num_bins": 1.0},),
        output_type=BinPackingOutput,
    )
)
