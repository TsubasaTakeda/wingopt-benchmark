"""PuLP(CBC)のモデラー基底 PulpOptimizer。辞書式目的は目的値を制約で固定しながら解く。

PuLP 4 は CBC を同梱しないため、extras の pulp[cbc](cbcbox)を COIN_CMD で使う。探索の途中経過は
CBC のログを解析して LogRow にする。solver_params は COIN_CMD の引数にそのまま渡す。
関連:optimizer_base.py、log_parsers/cbc.py。
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

import pulp

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.log_parsers.cbc import parse_cbc_log
from wingbe.optimization.common.optimizer_base import Expr, StagedOptimizerBase, StageOutcome
from wingbe.optimization.common.solve_log import OptimizationStatus

_STATUS = {
    pulp.LpSolveStatus.Optimal: OptimizationStatus.OPTIMAL,
    pulp.LpSolveStatus.Infeasible: OptimizationStatus.INFEASIBLE,
    pulp.LpSolveStatus.Unbounded: OptimizationStatus.UNBOUNDED,
    pulp.LpSolveStatus.NumericalError: OptimizationStatus.ERROR,
}
# 値と限界がこの相対差以内なら、ギャップは閉じている(最適)
_CLOSED_RTOL = 1e-9


def _closed(value: float, bound: float | None) -> bool:
    return bound is not None and abs(value - bound) <= _CLOSED_RTOL * max(1.0, abs(value))


class PulpOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.PULP

    @classmethod
    def is_available(cls) -> bool:
        return bool(pulp.COIN_CMD(msg=False).available())

    def _create_model(self) -> None:
        self.prob = pulp.LpProblem("model", pulp.LpMinimize)
        self._num_fixed = 0

    def _solve_objective(self, objective: Expr, timelimit: float) -> StageOutcome:
        self.prob.setObjective(objective)
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "cbc.log"
            solver = pulp.COIN_CMD(
                msg=False,
                timeLimit=timelimit,
                threads=self.config.threads,
                randomSeed=self.config.seed,
                logPath=str(log_file),
                **self.config.solver_params,
            )
            stats = self.prob.solve(solver)
            text = log_file.read_text(encoding="utf-8", errors="replace")
        self._append_log(text)
        status = _STATUS.get(stats.status)
        if status is None:
            # 時間切れなど:解があれば FEASIBLE、無ければ NOT_FOUND
            has = stats.has_solution
            status = OptimizationStatus.FEASIBLE if has else OptimizationStatus.NOT_FOUND
        if not status.has_solution:
            return StageOutcome(status, rows=parse_cbc_log(text))
        value = self._evaluate(objective)
        bound = value if status == OptimizationStatus.OPTIMAL else stats.best_bound
        # CBC はギャップの許容で止まると GapLimit を返す。値と限界が一致していれば最適と証明済み
        if stats.status == pulp.LpSolveStatus.GapLimit and _closed(value, bound):
            status = OptimizationStatus.OPTIMAL
        return StageOutcome(status, value, bound, parse_cbc_log(text))

    def _fix_objective(self, objective: Expr, upper_bound: float) -> None:
        self._num_fixed += 1
        self.prob += (objective <= upper_bound, f"fix_objective_{self._num_fixed}")

    def _evaluate(self, expr: Expr) -> float:
        value = pulp.value(expr)
        return 0.0 if value is None else float(value)

    def _size(self) -> tuple[int | None, int | None]:
        return self.prob.numVariables(), self.prob.numConstraints()

    def _append_log(self, text: str) -> None:
        if self.config.log_path is not None:
            with Path(self.config.log_path).open("a", encoding="utf-8") as f:
                f.write(text)
