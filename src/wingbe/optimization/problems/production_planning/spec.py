"""生産計画の登録(ローダー・定式化・Validator・View・既定の制約と目的)。LP のベンチマークに使う。

CP-SAT は連続変数と小数の係数を扱えないため、同じ問題を表せない(UNSUPPORTED として残す)。
関連:common/problem_spec.py、docs/problems/production_planning.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.production_planning.data_loaders.random import RandomLoader
from wingbe.optimization.problems.production_planning.dtos import ProductionOutput
from wingbe.optimization.problems.production_planning.validator import ProductionValidator
from wingbe.optimization.problems.production_planning.view import ProductionView

_FORMULATIONS = "wingbe.optimization.problems.production_planning.formulations"
_INVENTORY = "在庫型:生産量 x・期末在庫 s・欠品量 u の連続変数による LP"
_DOC = "production_planning.md#定式化"


def _inventory(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"inventory/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.inventory_{modeler.value}:{cls}",
        description=_INVENTORY,
        doc=_DOC,
    )


SPEC = register(
    ProblemSpec(
        name="production_planning",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _inventory(ModelerName.PULP, "InventoryPulp"),
                _inventory(ModelerName.PYSCIPOPT, "InventoryPyscipopt"),
                _inventory(ModelerName.WINGOPT, "InventoryWingopt"),
                _inventory(ModelerName.HIGHSPY, "InventoryHighspy"),
                _inventory(ModelerName.ORTOOLS, "InventoryOrtools"),
                _inventory(ModelerName.GLPK, "InventoryGlpk"),
                Formulation.not_representable(
                    "inventory/cpsat",
                    ModelerName.CPSAT,
                    "CP-SAT は連続変数と小数の係数を扱えず、同じ LP を表せない"
                    "(整数に丸めると別の問題になるため解かない)",
                    _DOC,
                ),
            ]
        },
        validator=ProductionValidator(),
        view=ProductionView(),
        default_constraints=("balance", "capacity"),
        default_objective=({"production_cost": 1.0, "holding_cost": 1.0, "shortage_cost": 1.0},),
        output_type=ProductionOutput,
    )
)
