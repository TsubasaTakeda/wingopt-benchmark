"""ロットサイジングの登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
段取りの制約は、強い M(setup)と弱い大きな M(setup_big_m)のどちらかを実験の constraints で選ぶ。
関連:common/problem_spec.py、docs/problems/lot_sizing.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.lot_sizing.data_loaders.random import RandomLoader
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingOutput
from wingbe.optimization.problems.lot_sizing.validator import LotSizingValidator
from wingbe.optimization.problems.lot_sizing.view import LotSizingView

_FORMULATIONS = "wingbe.optimization.problems.lot_sizing.formulations"
_SETUP = "段取り型:x[p,t](生産量。連続)・I[p,t](在庫。連続)・y[p,t](段取り。0-1)"


def _setup(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"setup/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.setup_{modeler.value}:{cls}",
        description=_SETUP,
        doc="lot_sizing.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="lot_sizing",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _setup(ModelerName.PULP, "SetupPulp"),
                _setup(ModelerName.PYSCIPOPT, "SetupPyscipopt"),
                _setup(ModelerName.CPSAT, "SetupCpsat"),
                _setup(ModelerName.WINGOPT, "SetupWingopt"),
                _setup(ModelerName.HIGHSPY, "SetupHighspy"),
                _setup(ModelerName.ORTOOLS, "SetupOrtools"),
                _setup(ModelerName.GLPK, "SetupGlpk"),
            ]
        },
        validator=LotSizingValidator(),
        view=LotSizingView(),
        default_constraints=("balance", "capacity", "setup"),
        default_objective=({"setup_cost": 1.0, "holding_cost": 1.0},),
        output_type=LotSizingOutput,
    )
)
