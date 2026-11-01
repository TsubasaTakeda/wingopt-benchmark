"""OR-Tools の線形計画のモデラー基底 OrtoolsOptimizer(pywraplp)。GLOP・PDLP・CLP で解く。

3 つとも LP 専用。整数変数があるモデルは、黙って緩和を解かずに UNSUPPORTED にする。
solver_params は各ソルバーのパラメータ(protobuf のテキスト形式。例 GLOP の "use_dual_simplex")。
入れ子の項目は点で区切る(例 PDLP の
termination_criteria.simple_optimality_criteria.eps_optimal_relative)。
関連:optimizer_base.py。
"""

from __future__ import annotations

import time
from typing import Any

from ortools.linear_solver import pywraplp

from wingbe.optimization.common.config import (
    ModelerName,
    OptimizationConfig,
    ParamValue,
    SolverName,
)
from wingbe.optimization.common.optimizer_base import (
    Expr,
    StagedOptimizerBase,
    StageOutcome,
    UnsupportedModelError,
)
from wingbe.optimization.common.solve_log import OptimizationStatus

# このベンチのソルバー名 → pywraplp のソルバー名
_BACKENDS = {SolverName.GLOP: "GLOP", SolverName.PDLP: "PDLP", SolverName.CLP: "CLP"}
_S = pywraplp.Solver
_STATUS = {
    _S.OPTIMAL: OptimizationStatus.OPTIMAL,
    _S.FEASIBLE: OptimizationStatus.FEASIBLE,
    _S.INFEASIBLE: OptimizationStatus.INFEASIBLE,
    _S.UNBOUNDED: OptimizationStatus.UNBOUNDED,
    _S.ABNORMAL: OptimizationStatus.ERROR,
    _S.MODEL_INVALID: OptimizationStatus.ERROR,
    _S.NOT_SOLVED: OptimizationStatus.NOT_FOUND,
}


def _params_text(params: dict[str, ParamValue]) -> str:
    """solver_params を protobuf のテキスト形式にする。

    入れ子の項目は点で区切って書く(例 "termination_criteria.simple_optimality_criteria.
    eps_optimal_relative" → `termination_criteria { simple_optimality_criteria { … } }`)。
    """

    def text(value: ParamValue) -> str:
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)

    def field(path: list[str], value: ParamValue) -> str:
        head, *rest = path
        return f"{head}: {text(value)}" if not rest else f"{head} {{ {field(rest, value)} }}"

    return "\n".join(field(name.split("."), value) for name, value in params.items())


class OrtoolsOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.ORTOOLS
    # GLOP・CLP は 1 スレッド。PDLP の並列はこのベンチでは使わない
    max_threads = 1

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        """solver_params を、そのソルバーが受け付けるかを実際に設定して確かめる。"""
        if not config.solver_params:
            return
        probe = _S.CreateSolver(_BACKENDS[config.solver])
        if probe is None or not probe.SetSolverSpecificParametersAsString(
            _params_text(config.solver_params)
        ):
            raise ValueError(
                f"solver_params {config.solver_params} は {config.solver} のパラメータにできません"
            )

    def _create_model(self) -> None:
        # OR-Tools のモデル兼ソルバー。定式化はここに変数(NumVar)と制約(Add)を足す
        self.model = _S.CreateSolver(_BACKENDS[self.config.solver])
        if self.model is None:
            raise RuntimeError(f"OR-Tools に {self.config.solver} が入っていません")

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        m = self.model
        if any(v.integer() for v in m.variables()):
            raise UnsupportedModelError(
                f"{self.config.solver} は LP 専用で、整数変数を扱えません"
                "(緩和を解くと別の問題になるため解かない)"
            )
        m.Minimize(objective)
        m.SetTimeLimit(int(timelimit * 1000))
        if self.config.solver_params:
            m.SetSolverSpecificParametersAsString(_params_text(self.config.solver_params))
        start = time.perf_counter()
        code = m.Solve()
        solver_time = time.perf_counter() - start
        status = _STATUS.get(code, OptimizationStatus.ERROR)
        iterations = m.iterations()
        if code == _S.NOT_SOLVED and iterations == 0 and solver_time < 0.5 * timelimit:
            # 時間切れではなく、解き始める前に止まった(パラメータの組み合わせが不正など)。
            # 「解なし(時間切れ)」と区別するためエラーにする
            raise RuntimeError(
                f"{self.config.solver} が解かずに終わりました(1 反復も進まず、時間制限の前に停止)。"
                f"solver_params の組み合わせを確かめてください: {self.config.solver_params}"
            )
        if not status.has_solution:
            return StageOutcome(status, iterations=iterations, solver_time_sec=solver_time)
        value = self._value_of(objective)
        # LP なので、最適のときの限界は値そのもの
        bound = value if status == OptimizationStatus.OPTIMAL else None
        return StageOutcome(
            status, value, bound, iterations=iterations, solver_time_sec=solver_time
        )

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        self.model.Add(objective <= upper_bound)

    def _value_of(self, expr: Expr) -> float:
        return float(expr.solution_value())

    def _model_size(self) -> tuple[int | None, int | None]:
        return self.model.NumVariables(), self.model.NumConstraints()
