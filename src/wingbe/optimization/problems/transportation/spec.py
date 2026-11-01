"""輸送問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。LP のベンチマークに使う。

関連:common/problem_spec.py、docs/problems/transportation.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.transportation.data_loaders.random import RandomLoader
from wingbe.optimization.problems.transportation.dtos import TransportationOutput
from wingbe.optimization.problems.transportation.validator import TransportationValidator
from wingbe.optimization.problems.transportation.view import TransportationView

_FORMULATIONS = "wingbe.optimization.problems.transportation.formulations"
_ROUTE = "経路型:x[i,j](工場 i → 店 j の輸送量)の連続変数による LP"


def _route(modeler: ModelerName, module: str, cls: str) -> Formulation:
    return Formulation(
        id=f"route/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.{module}:{cls}",
        description=_ROUTE,
        doc="transportation.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="transportation",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _route(ModelerName.PULP, "route_pulp", "RoutePulp"),
                _route(ModelerName.PYSCIPOPT, "route_pyscipopt", "RoutePyscipopt"),
                _route(ModelerName.WINGOPT, "route_wingopt", "RouteWingopt"),
                _route(ModelerName.CPSAT, "route_cpsat", "RouteCpsat"),
                _route(ModelerName.HIGHSPY, "route_highspy", "RouteHighspy"),
                _route(ModelerName.ORTOOLS, "route_ortools", "RouteOrtools"),
                _route(ModelerName.GLPK, "route_glpk", "RouteGlpk"),
            ]
        },
        validator=TransportationValidator(),
        view=TransportationView(),
        default_constraints=("supply", "demand"),
        default_objective=({"transport_cost": 1.0},),
        output_type=TransportationOutput,
    )
)
