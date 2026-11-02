"""PySCIPOpt(SCIP)のモデラー基底 PyscipoptOptimizer。辞書式目的は目的値を制約で固定しながら解く。

探索の途中経過はイベントハンドラ(新しい最良解・ノードの処理)で、値か限界が変わったときだけ
LogRow にする。solver_params は SCIP のパラメータ名(例 "limits/gap")で setParam に渡す。
関連:optimizer_base.py。
"""

from __future__ import annotations

import time
from typing import Any

import pyscipopt
from pyscipopt import SCIP_EVENTTYPE, Eventhdlr

from wingbe.optimization.common.config import ModelerName, OptimizationConfig
from wingbe.optimization.common.optimizer_base import Expr, StagedOptimizerBase, StageOutcome
from wingbe.optimization.common.solve_log import LogRow, OptimizationStatus

# SCIP が「無限大」として返す値
_INFINITY = 1e19
_EVENTS = SCIP_EVENTTYPE.BESTSOLFOUND | SCIP_EVENTTYPE.NODESOLVED
# 実験の設定(run:)で決めるパラメータ。solver_params では指定させない(二重の指定を防ぐ)
_RESERVED = {"limits/time", "randomization/randomseedshift"}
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
    # 通常の SCIP は 1 スレッドで解く(並列版 FiberSCIP は対象外)
    max_threads = 1

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        """solver_params は SCIP のパラメータ名と、その型に合う値だけ受け付ける。"""
        probe = pyscipopt.Model()
        probe.hideOutput()
        for name, value in config.solver_params.items():
            if name in _RESERVED:
                raise ValueError(f"solver_params の {name} は run: の設定で指定してください")
            try:
                probe.setParam(name, value)
            except KeyError as error:
                raise ValueError(
                    f"solver_params の {name} は SCIP のパラメータではありません"
                ) from error
            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"solver_params の {name} の値 {value!r} が不正: {error}"
                ) from error

    def _create_model(self) -> None:
        # SCIP のモデル。定式化はここに変数(addVar)と制約(addCons)を足す
        self.model = pyscipopt.Model()
        self.model.hideOutput()
        if self.config.log_path is not None:
            self.model.setLogfile(self.config.log_path)
        # 探索の途中経過(LogRow)を残すイベントハンドラ
        self.recorder = _Recorder()
        self.model.includeEventhdlr(self.recorder, "wingbe_recorder", "LogRow を残す")
        self.model.setParam("randomization/randomseedshift", self.config.seed)
        for name, value in self.config.solver_params.items():
            self.model.setParam(name, value)

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        self.model.freeTransform()
        self.model.setObjective(objective, "minimize")
        self.model.setParam("limits/time", timelimit)
        self.recorder.rows = []
        # ソルバーの時間は optimize() だけを壁時計で計る。Windows 版の SCIP の時計(getSolvingTime)は
        # 秒単位でしか進まず、1 秒未満の求解が 0 秒になるため使わない
        start = time.perf_counter()
        self.model.optimize()
        solver_time = time.perf_counter() - start
        rows = self.recorder.rows
        status = _STATUS.get(self.model.getStatus())
        if status is None:
            # 時間切れなど:解があれば FEASIBLE、無ければ NOT_FOUND
            has = self.model.getNSols() > 0
            status = OptimizationStatus.FEASIBLE if has else OptimizationStatus.NOT_FOUND
        iterations = self.model.getNLPIterations()
        # 分枝限定法のノード数(LP でも根の 1 個を数える)
        nodes = self.model.getNNodes()
        if not status.has_solution:
            return StageOutcome(
                status, rows=rows, iterations=iterations, solver_time_sec=solver_time, nodes=nodes
            )
        bound = _finite(self.model.getDualbound())
        value = self._value_of(objective)
        return StageOutcome(status, value, bound, rows, iterations, solver_time, nodes=nodes)

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        self.model.freeTransform()
        self.model.addCons(objective <= upper_bound, name="fix_objective")

    def _value_of(self, expr: Expr) -> float:
        return float(self.model.getVal(expr))

    def _model_size(self) -> tuple[int | None, int | None]:
        return (
            len(self.model.getVars(transformed=False)),
            len(self.model.getConss(transformed=False)),
        )
