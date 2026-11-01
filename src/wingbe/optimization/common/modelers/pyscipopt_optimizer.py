"""PySCIPOpt(SCIP)のモデラー基底 PyscipoptOptimizer。辞書式目的は目的値を制約で固定しながら解く。

探索の途中経過はイベントハンドラ(新しい最良解・ノードの処理)で、値か限界が変わったときだけ
LogRow にする。solver_params は SCIP のパラメータ名(例 "limits/gap")で setParam に渡す。
関連:optimizer_base.py。
"""

from __future__ import annotations

from typing import Any

import pyscipopt
from pyscipopt import SCIP_EVENTTYPE, Eventhdlr

from wingbe.optimization.common.config import ModelerName
from wingbe.optimization.common.optimizer_base import Expr, StagedOptimizerBase, StageOutcome
from wingbe.optimization.common.solve_log import LogRow, OptimizationStatus

# SCIP が「無限大」として返す値
_INFINITY = 1e19
_EVENTS = SCIP_EVENTTYPE.BESTSOLFOUND | SCIP_EVENTTYPE.NODESOLVED
_STATUS = {
    "optimal": OptimizationStatus.OPTIMAL,
    "infeasible": OptimizationStatus.INFEASIBLE,
    "unbounded": OptimizationStatus.UNBOUNDED,
    "inforunbd": OptimizationStatus.INFEASIBLE,
}


def _finite(value: float) -> float | None:
    return None if abs(value) >= _INFINITY else float(value)


class _Recorder(Eventhdlr):
    """値か限界が変わったときに LogRow を残すイベントハンドラ。"""

    def __init__(self) -> None:
        super().__init__()
        self.rows: list[LogRow] = []
        self._last: tuple[float | None, float | None] = (None, None)

    def eventinit(self) -> None:
        self.model.catchEvent(_EVENTS, self)

    def eventexit(self) -> None:
        self.model.dropEvent(_EVENTS, self)

    def eventexec(self, event: object) -> None:
        m = self.model
        point = (_finite(m.getPrimalbound()), _finite(m.getDualbound()))
        if point == self._last:
            return
        self._last = point
        self.rows.append(
            LogRow(
                time_sec=m.getSolvingTime(),
                objective=point[0],
                bound=point[1],
                node=m.getNNodes(),
                iteration=m.getNLPIterations(),
                source="callback",
            )
        )


class PyscipoptOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.PYSCIPOPT

    def _create_model(self) -> None:
        self.model = pyscipopt.Model()
        self.model.hideOutput()
        if self.config.log_path is not None:
            self.model.setLogfile(self.config.log_path)
        self.recorder = _Recorder()
        self.model.includeEventhdlr(self.recorder, "wingbe_recorder", "LogRow を残す")
        self.model.setParam("randomization/randomseedshift", self.config.seed)
        for name, value in self.config.solver_params.items():
            self.model.setParam(name, value)

    def _solve_objective(self, objective: Expr, timelimit: float) -> StageOutcome:
        self.model.freeTransform()
        self.model.setObjective(objective, "minimize")
        self.model.setParam("limits/time", timelimit)
        self.recorder.rows = []
        self.model.optimize()
        rows = self.recorder.rows
        status = _STATUS.get(self.model.getStatus())
        if status is None:
            # 時間切れなど:解があれば FEASIBLE、無ければ NOT_FOUND
            has = self.model.getNSols() > 0
            status = OptimizationStatus.FEASIBLE if has else OptimizationStatus.NOT_FOUND
        if not status.has_solution:
            return StageOutcome(status, rows=rows)
        return StageOutcome(
            status, self._evaluate(objective), _finite(self.model.getDualbound()), rows
        )

    def _fix_objective(self, objective: Expr, upper_bound: float) -> None:
        self.model.freeTransform()
        self.model.addCons(objective <= upper_bound, name="fix_objective")

    def _evaluate(self, expr: Expr) -> float:
        return float(self.model.getVal(expr))

    def _size(self) -> tuple[int | None, int | None]:
        return (
            len(self.model.getVars(transformed=False)),
            len(self.model.getConss(transformed=False)),
        )
