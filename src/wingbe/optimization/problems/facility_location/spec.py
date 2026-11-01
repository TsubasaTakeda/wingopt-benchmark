"""施設配置問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

定式化は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ UNSUPPORTED)。
関連:common/problem_spec.py、docs/problems/facility_location.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.facility_location.data_loaders.random import RandomLoader
from wingbe.optimization.problems.facility_location.dtos import FacilityLocationOutput
from wingbe.optimization.problems.facility_location.validator import FacilityLocationValidator
from wingbe.optimization.problems.facility_location.view import FacilityLocationView

_FORMULATIONS = "wingbe.optimization.problems.facility_location.formulations"
_FLOW = "流量型:y[i](施設 i を開く。0-1)と x[i,j](施設 i → 顧客 j の輸送量。連続)"


def _flow(modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"flow/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.flow_{modeler.value}:{cls}",
        description=_FLOW,
        doc="facility_location.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="facility_location",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _flow(ModelerName.PULP, "FlowPulp"),
                _flow(ModelerName.PYSCIPOPT, "FlowPyscipopt"),
                _flow(ModelerName.CPSAT, "FlowCpsat"),
                _flow(ModelerName.WINGOPT, "FlowWingopt"),
                _flow(ModelerName.HIGHSPY, "FlowHighspy"),
                _flow(ModelerName.ORTOOLS, "FlowOrtools"),
                _flow(ModelerName.GLPK, "FlowGlpk"),
            ]
        },
        validator=FacilityLocationValidator(),
        view=FacilityLocationView(),
        default_constraints=("demand", "capacity", "strong_linking"),
        default_objective=({"fixed_cost": 1.0, "transport_cost": 1.0},),
        output_type=FacilityLocationOutput,
    )
)
