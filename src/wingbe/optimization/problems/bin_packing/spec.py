"""箱詰め問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

関連:common/problem_spec.py、docs/problems/bin_packing.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName, SolverName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.bin_packing.data_loaders.random import RandomLoader
from wingbe.optimization.problems.bin_packing.dtos import BinPackingOutput
from wingbe.optimization.problems.bin_packing.validator import BinPackingValidator
from wingbe.optimization.problems.bin_packing.view import BinPackingView

_FORMULATIONS = "wingbe.optimization.problems.bin_packing.formulations"
_ASSIGNMENT = "割り当て型:x[i,b](品物 i を箱 b へ)と y[b](箱 b を使う)の 0-1 変数"

SPEC = register(
    ProblemSpec(
        name="bin_packing",
        loaders={"random": RandomLoader()},
        formulations={
            "assignment/pulp": Formulation(
                id="assignment/pulp",
                modeler=ModelerName.PULP,
                optimizer=f"{_FORMULATIONS}.assignment_pulp:AssignmentPulp",
                description=_ASSIGNMENT,
                doc="bin_packing.md#定式化",
            ),
            "assignment/pyscipopt": Formulation(
                id="assignment/pyscipopt",
                modeler=ModelerName.PYSCIPOPT,
                optimizer=f"{_FORMULATIONS}.assignment_pyscipopt:AssignmentPyscipopt",
                description=_ASSIGNMENT,
                doc="bin_packing.md#定式化",
            ),
            "assignment/cpsat": Formulation(
                id="assignment/cpsat",
                modeler=ModelerName.CPSAT,
                optimizer=f"{_FORMULATIONS}.assignment_cpsat:AssignmentCpsat",
                description=_ASSIGNMENT,
                doc="bin_packing.md#定式化",
            ),
            "assignment/wingopt": Formulation(
                id="assignment/wingopt",
                modeler=ModelerName.WINGOPT,
                optimizer=f"{_FORMULATIONS}.assignment_wingopt:AssignmentWingopt",
                description=_ASSIGNMENT,
                doc="bin_packing.md#定式化",
                # 0-1 変数を使うため、LP のエンジン(wingopt.lp)では解けない
                supported=frozenset({SolverName.WINGOPT_MIP}),
            ),
        },
        validator=BinPackingValidator(),
        view=BinPackingView(),
        default_constraints=("item_is_assigned", "capacity"),
        default_objective=({"num_bins": 1.0},),
        output_type=BinPackingOutput,
    )
)
