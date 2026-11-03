"""集合被覆問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
関連:common/problem_spec.py、docs/problems/set_cover.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.set_cover.data_loaders.random import RandomLoader
from wingbe.optimization.problems.set_cover.dtos import SetCoverOutput
from wingbe.optimization.problems.set_cover.validator import SetCoverValidator
from wingbe.optimization.problems.set_cover.view import SetCoverView

_FORMULATIONS = "wingbe.optimization.problems.set_cover.formulations"
_BINARY = "集合を選ぶかの 0-1 変数 x[s] だけを持つ定式化(要素ごとに覆う制約 1 本)"


def _binary(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"binary/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.binary_{modeler.value}:{cls}",
        description=_BINARY,
        doc="set_cover.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="set_cover",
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
        validator=SetCoverValidator(),
        view=SetCoverView(),
        default_constraints=("cover",),
        default_objective=({"set_cost": 1.0},),
        output_type=SetCoverOutput,
    )
)
