"""配合問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

密な LP のベンチマークに使う。

CP-SAT は連続変数と小数の係数を扱えないため、同じ問題を表せない(UNSUPPORTED として残す)。
関連:common/problem_spec.py、docs/problems/blending.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.blending.data_loaders.random import RandomLoader
from wingbe.optimization.problems.blending.dtos import BlendingOutput
from wingbe.optimization.problems.blending.validator import BlendingValidator
from wingbe.optimization.problems.blending.view import BlendingView

_FORMULATIONS = "wingbe.optimization.problems.blending.formulations"
_MIXTURE = "割合型:原料の配合の割合 x の連続変数による LP(制約行列は密)"
_DOC = "blending.md#定式化"


def _mixture(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"mixture/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.mixture_{modeler.value}:{cls}",
        description=_MIXTURE,
        doc=_DOC,
    )


SPEC = register(
    ProblemSpec(
        name="blending",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _mixture(ModelerName.PULP, "MixturePulp"),
                _mixture(ModelerName.PYSCIPOPT, "MixturePyscipopt"),
                _mixture(ModelerName.WINGOPT, "MixtureWingopt"),
                _mixture(ModelerName.HIGHSPY, "MixtureHighspy"),
                _mixture(ModelerName.ORTOOLS, "MixtureOrtools"),
                _mixture(ModelerName.GLPK, "MixtureGlpk"),
                Formulation.not_representable(
                    "mixture/cpsat",
                    ModelerName.CPSAT,
                    "CP-SAT は連続変数と小数の係数を扱えず、同じ LP を表せない"
                    "(整数に丸めると別の問題になるため解かない)",
                    _DOC,
                ),
            ]
        },
        validator=BlendingValidator(),
        view=BlendingView(),
        default_constraints=("nutrient_min", "nutrient_max", "total"),
        default_objective=({"ingredient_cost": 1.0},),
        output_type=BlendingOutput,
    )
)
