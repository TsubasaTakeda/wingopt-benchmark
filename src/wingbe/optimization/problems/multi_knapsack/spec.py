"""多次元ナップサック問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
目的は価値の最大化なので、価値の合計に負の重みを付けて最小化する。
関連:common/problem_spec.py、docs/problems/multi_knapsack.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.multi_knapsack.data_loaders.random import RandomLoader
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackOutput
from wingbe.optimization.problems.multi_knapsack.validator import KnapsackValidator
from wingbe.optimization.problems.multi_knapsack.view import KnapsackView

_FORMULATIONS = "wingbe.optimization.problems.multi_knapsack.formulations"
_BINARY = "選ぶか選ばないかの 0-1 変数 x[j] だけを持つ定式化"


def _binary(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"binary/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.binary_{modeler.value}:{cls}",
        description=_BINARY,
        doc="multi_knapsack.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="multi_knapsack",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _binary(ModelerName.PULP, "BinaryPulp"),
                _binary(ModelerName.PYSCIPOPT, "BinaryPyscipopt"),
                _binary(ModelerName.CPSAT, "BinaryCpsat"),
                _binary(ModelerName.WINGOPT, "BinaryWingopt"),
                _binary(ModelerName.HIGHSPY, "BinaryHighspy"),
                _binary(ModelerName.ORTOOLS, "BinaryOrtools"),
                _binary(ModelerName.GLPK, "BinaryGlpk"),
            ]
        },
        validator=KnapsackValidator(),
        view=KnapsackView(),
        default_constraints=("capacity",),
        default_objective=({"total_value": -1.0},),
        output_type=KnapsackOutput,
    )
)
