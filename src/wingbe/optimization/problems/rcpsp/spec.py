"""RCPSP の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

時刻添字型(time_indexed)は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、扱えなければ
UNSUPPORTED)。区間型(interval)は作業を区間にして資源ごとに cumulative を足す定式化で、
スケジューリングの制約を書けるモデラー(CP-SAT・wingopt)だけが持つ。
関連:common/problem_spec.py、docs/problems/rcpsp.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.rcpsp.data_loaders.random import RandomLoader
from wingbe.optimization.problems.rcpsp.dtos import RcpspOutput
from wingbe.optimization.problems.rcpsp.validator import RcpspValidator
from wingbe.optimization.problems.rcpsp.view import RcpspView

_FORMULATIONS = "wingbe.optimization.problems.rcpsp.formulations"
_TIME_INDEXED = "時刻添字型:x[j,t](作業 j を時刻 t に始める)の 0-1 変数と、時刻ごとの資源の行"
_INTERVAL = "区間型:開始時刻 s(整数)の区間と、資源ごとの cumulative"


def _formulation(kind: str, description: str, modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"{kind}/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.{kind}_{modeler.value}:{cls}",
        description=description,
        doc="rcpsp.md#定式化",
    )


def _time_indexed(modeler: ModelerName, cls: str) -> Formulation:
    return _formulation("time_indexed", _TIME_INDEXED, modeler, cls)


SPEC = register(
    ProblemSpec(
        name="rcpsp",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _time_indexed(ModelerName.PULP, "TimeIndexedPulp"),
                _time_indexed(ModelerName.PYSCIPOPT, "TimeIndexedPyscipopt"),
                _time_indexed(ModelerName.CPSAT, "TimeIndexedCpsat"),
                _time_indexed(ModelerName.WINGOPT, "TimeIndexedWingopt"),
                _time_indexed(ModelerName.HIGHSPY, "TimeIndexedHighspy"),
                _time_indexed(ModelerName.ORTOOLS, "TimeIndexedOrtools"),
                _time_indexed(ModelerName.GLPK, "TimeIndexedGlpk"),
                _formulation("interval", _INTERVAL, ModelerName.CPSAT, "IntervalCpsat"),
                _formulation("interval", _INTERVAL, ModelerName.WINGOPT, "IntervalWingopt"),
            ]
        },
        validator=RcpspValidator(),
        view=RcpspView(),
        default_constraints=("precedence", "resource", "completion"),
        default_objective=({"makespan": 1.0},),
        output_type=RcpspOutput,
    )
)
