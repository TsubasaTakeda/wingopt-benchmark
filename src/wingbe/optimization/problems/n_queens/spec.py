"""n クイーン問題の登録(ローダー・定式化・Validator・View・既定の制約と目的)。

0-1 型(binary)は全モデラーに用意する(向き不向きに関わらず全ソルバーで解き、
扱えなければ UNSUPPORTED)。
列型(column)は all_different と element を使う定式化で、大域制約を書けるモデラー(CP-SAT・wingopt)
だけが持つ。関連:common/problem_spec.py、docs/problems/n_queens.md。
"""

from __future__ import annotations

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.problem_spec import Formulation, ProblemSpec, register
from wingbe.optimization.problems.n_queens.data_loaders.random import RandomLoader
from wingbe.optimization.problems.n_queens.dtos import QueensOutput
from wingbe.optimization.problems.n_queens.validator import QueensValidator
from wingbe.optimization.problems.n_queens.view import QueensView

_FORMULATIONS = "wingbe.optimization.problems.n_queens.formulations"
_BINARY = "0-1 型:x[i,j](行 i・列 j に置く)の 0-1 変数と、列・斜めの線形制約"
_COLUMN = "列型:q[i](行 i のクイーンの列)の整数変数と、all_different 3 本・費用の element"


def _formulation(kind: str, description: str, modeler: ModelerName, cls: str) -> Formulation:
    return Formulation(
        id=f"{kind}/{modeler.value}",
        modeler=modeler,
        optimizer=f"{_FORMULATIONS}.{kind}_{modeler.value}:{cls}",
        description=description,
        doc="n_queens.md#定式化",
    )


SPEC = register(
    ProblemSpec(
        name="n_queens",
        loaders={"random": RandomLoader()},
        formulations={
            f.id: f
            for f in [
                _formulation("binary", _BINARY, ModelerName.PULP, "BinaryPulp"),
                _formulation("binary", _BINARY, ModelerName.PYSCIPOPT, "BinaryPyscipopt"),
                _formulation("binary", _BINARY, ModelerName.CPSAT, "BinaryCpsat"),
                _formulation("binary", _BINARY, ModelerName.WINGOPT, "BinaryWingopt"),
                _formulation("binary", _BINARY, ModelerName.HIGHSPY, "BinaryHighspy"),
                _formulation("binary", _BINARY, ModelerName.ORTOOLS, "BinaryOrtools"),
                _formulation("binary", _BINARY, ModelerName.GLPK, "BinaryGlpk"),
                _formulation("column", _COLUMN, ModelerName.CPSAT, "ColumnCpsat"),
                _formulation("column", _COLUMN, ModelerName.WINGOPT, "ColumnWingopt"),
            ]
        },
        validator=QueensValidator(),
        view=QueensView(),
        default_constraints=("column", "diagonal"),
        default_objective=({"placement_cost": 1.0},),
        output_type=QueensOutput,
    )
)
