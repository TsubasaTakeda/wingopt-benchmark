"""OR-Tools CP-SAT のモデラー基底 CpsatOptimizer。辞書式目的は目的値を制約で固定しながら解く。

CP-SAT の制約は整数の係数だけなので、目的の重みは整数に限る(固定の上限は切り捨てる)。
探索の途中経過は、解のコールバックと限界のコールバックで LogRow にする。
solver_params は SatParameters の項目名で渡す。関連:optimizer_base.py。
"""

from __future__ import annotations

import math
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ortools.sat import sat_parameters_pb2
from ortools.sat.python import cp_model

from wingbe.optimization.common.config import ModelerName, ObjectiveLevel, OptimizationConfig
from wingbe.optimization.common.optimizer_base import Expr, StagedOptimizerBase, StageOutcome
from wingbe.optimization.common.solve_log import LogRow, OptimizationStatus

# 実験の設定(run:)・ログの設定で決める項目。solver_params では指定させない(二重の指定を防ぐ)
_RESERVED = {
    "max_time_in_seconds",
    "num_workers",
    "num_search_workers",
    "random_seed",
    "log_search_progress",
    "log_to_stdout",
}
_STATUS = {
    cp_model.OPTIMAL: OptimizationStatus.OPTIMAL,
    cp_model.FEASIBLE: OptimizationStatus.FEASIBLE,
    cp_model.INFEASIBLE: OptimizationStatus.INFEASIBLE,
    cp_model.MODEL_INVALID: OptimizationStatus.ERROR,
    cp_model.UNKNOWN: OptimizationStatus.NOT_FOUND,
}


def integer_data(value: float, what: str) -> int:
    """入力の値を整数にする(CP-SAT は整数の係数だけ扱える)。整数でなければ ValueError。"""
    if not float(value).is_integer():
        raise ValueError(f"CP-SAT は整数のデータだけ扱えます({what} = {value})")
    return int(value)


class _Recorder(cp_model.CpSolverSolutionCallback):
    """解が見つかるたびに LogRow を残す。"""

    def __init__(self, rows: list[LogRow]) -> None:
        super().__init__()
        self.rows = rows

    def on_solution_callback(self) -> None:
        self.rows.append(
            LogRow(
                time_sec=self.wall_time,
                objective=self.objective_value,
                bound=self.best_objective_bound,
                node=self.num_branches,
                source="callback",
            )
        )


class CpsatOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.CPSAT

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        """solver_params は SatParameters の項目名と、その型に合う値だけ受け付ける。"""
        probe = sat_parameters_pb2.SatParameters()
        for name, value in config.solver_params.items():
            if name in _RESERVED:
                raise ValueError(f"solver_params の {name} は run: の設定で指定してください")
            try:
                setattr(probe, name, value)
            except AttributeError as error:
                raise ValueError(
                    f"solver_params の {name} は SatParameters の項目ではありません"
                ) from error
            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"solver_params の {name} の値 {value!r} が不正: {error}"
                ) from error

    def _create_model(self) -> None:
        # CP-SAT のモデル。定式化はここに変数(new_*_var)と制約(add)を足す
        self.model = cp_model.CpModel()
        # 解いた後の値は solver.value(式) で読む
        self.solver = cp_model.CpSolver()

    def _weighted_sum(self, terms: Mapping[str, Expr], weights: ObjectiveLevel) -> Expr:
        if any(not float(w).is_integer() for w in weights.values()):
            raise ValueError(f"CP-SAT の目的の重みは整数に限ります: {weights}")
        return sum(int(w) * terms[name] for name, w in weights.items())

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        self.model.minimize(objective)
        params = self.solver.parameters
        params.max_time_in_seconds = timelimit
        params.num_workers = self.config.threads
        params.random_seed = self.config.seed
        for name, value in self.config.solver_params.items():
            setattr(params, name, value)
        rows: list[LogRow] = []
        start = time.perf_counter()

        def on_bound(bound: float) -> None:
            last = rows[-1].objective if rows else None
            rows.append(
                LogRow(
                    time_sec=time.perf_counter() - start,
                    objective=last,
                    bound=bound,
                    source="callback",
                )
            )

        self.solver.best_bound_callback = on_bound
        log_lines: list[str] = []
        params.log_search_progress = self.config.log_path is not None
        params.log_to_stdout = False
        self.solver.log_callback = log_lines.append
        code = self.solver.solve(self.model, _Recorder(rows))
        self._append_log(log_lines)
        status = _STATUS.get(code, OptimizationStatus.ERROR)
        solver_time = self.solver.wall_time
        if not status.has_solution:
            return StageOutcome(status, rows=rows, solver_time_sec=solver_time)
        value, bound = self._value_of(objective), self.solver.best_objective_bound
        return StageOutcome(status, value, bound, rows, solver_time_sec=solver_time)

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        # 目的は整数の重みの和なので整数値になる。上限は切り捨ててよい
        self.model.add(objective <= math.floor(upper_bound))

    def _value_of(self, expr: Expr) -> float:
        return float(self.solver.value(expr))

    def _model_size(self) -> tuple[int | None, int | None]:
        proto = self.model.proto
        return len(proto.variables), len(proto.constraints)

    def _append_log(self, lines: list[str]) -> None:
        if self.config.log_path is not None:
            with Path(self.config.log_path).open("a", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
