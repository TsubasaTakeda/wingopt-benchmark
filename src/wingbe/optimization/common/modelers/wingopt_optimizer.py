"""wingopt のモデラー基底 WingoptOptimizer。wingopt.lp / mip / cp / ls を NativeBackend で解く。

Model.build() の後は変更できないため、辞書式目的はレベルごとにモデルを作り直し、固定した目的を
制約として足す(_prepare_next_level)。
探索の途中経過は Log の events(incumbent・bound_update)から作る。
work(LP の反復回数・CP の伝播の手間・局所探索の反復回数)は iteration に、MIP・CP の探索の
ノード数(nodes)は node に入れる。扱えない変数・制約(LP に整数変数、MIP に大域制約、CP・局所
探索に連続変数)は UnsupportedError を UNSUPPORTED として残す。
関連:optimizer_base.py、docs/design.md 3.5。
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

from wingopt import Config, ConfigError, Model, NativeBackend, UnsupportedError

from wingbe.optimization.common.config import ModelerName, ObjectiveLevel, OptimizationConfig
from wingbe.optimization.common.optimizer_base import (
    Expr,
    StagedOptimizerBase,
    StageOutcome,
    UnsupportedModelError,
)
from wingbe.optimization.common.solve_log import LogRow, OptimizationStatus

_STATUS = {
    "optimal": OptimizationStatus.OPTIMAL,
    # 最適だが丸め誤差程度の違反あり(解と目的値は返る。違反の量は reason)
    "optimal_inexact": OptimizationStatus.OPTIMAL_INEXACT,
    "feasible": OptimizationStatus.FEASIBLE,
    "infeasible": OptimizationStatus.INFEASIBLE,
    "unbounded": OptimizationStatus.UNBOUNDED,
    # このベンチの問題は有界なので、実行不能として扱う
    "infeasible_or_unbounded": OptimizationStatus.INFEASIBLE,
    "not_found": OptimizationStatus.NOT_FOUND,
    "error": OptimizationStatus.ERROR,
}
_OBJECTIVE = "objective"
_FIXED_GROUP = "fixed_objective"


class WingoptOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.WINGOPT
    # wingopt のエンジンは単一スレッド
    max_threads = 1

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        """solver_params はエンジンのパラメータの登録簿(例 lp.algorithm)で確かめる。"""
        try:
            NativeBackend(config.solver.value).validate(Config(params=config.solver_params))
        except ConfigError as error:
            raise ValueError(f"solver_params が不正: {error}") from error

    @classmethod
    def is_available(cls) -> bool:
        return importlib.util.find_spec("wingopt") is not None

    def _create_model(self) -> None:
        # wingopt のモデル。定式化はここに変数(add_vars)と制約(add_constraint)を足す
        self.model = Model()
        # 直前に解いた解の値(変数 ID の順)。式の値はこれで求める
        self.values: list[float] = []

    def _prepare_next_level(
        self, terms: dict[str, Expr], fixed: list[tuple[ObjectiveLevel, float]]
    ) -> dict[str, Expr]:
        """モデルを作り直し、それまでに固定したレベルを制約として足す。"""
        terms = self.build_model()
        for level, upper in fixed:
            self.model.add_constraint(self._weighted_sum(terms, level) <= upper, group=_FIXED_GROUP)
        return terms

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        self.model.add_term(_OBJECTIVE, objective)
        self.model.add_level({_OBJECTIVE: 1.0})
        self.model.set_sense("minimize")
        # 組み立てたモデル(IR)。build の後はモデルを変更できない
        self.ir = self.model.build()
        config = Config(
            threads=1,
            time_limit=timelimit,
            seed=self.config.seed,
            params=self.config.solver_params,
        )
        try:
            raw = NativeBackend(self.config.solver.value).solve(self.ir, config)
        except UnsupportedError as error:
            # 例:wingopt.lp に整数変数、wingopt.mip に all_different、wingopt.cp に連続変数
            raise UnsupportedModelError(f"{self.config.solver}: {error}") from error
        self._append_log(raw)
        rows = [_row(event) for event in raw.get("events", []) if event["kind"].get("levels")]
        status = _STATUS[raw["status"]]
        solution = raw.get("solution")
        # work は LP の反復回数(単体法のピボット・内点法の反復)、CP の伝播の手間、局所探索の反復回数
        iterations = raw.get("work")
        solver_time = raw["run_info"]["solve_secs"]
        reason = raw.get("reason")
        # 探索のノード数(wingopt.mip の分枝限定法・wingopt.cp の探索)
        nodes = raw.get("nodes")
        if not status.has_solution or solution is None:
            return StageOutcome(
                status,
                rows=rows,
                iterations=iterations,
                solver_time_sec=solver_time,
                reason=reason,
                nodes=nodes,
            )
        self.values = list(solution["values"])
        level = (raw.get("levels") or [{}])[0]
        value, bound = level.get("value"), level.get("bound")
        return StageOutcome(
            status, value, bound, rows, iterations, solver_time, reason=reason, nodes=nodes
        )

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        # 作り直したモデルに _prepare_next_level で足す(このモデルは build 済みで変更できない)
        pass

    def _value_of(self, expr: Expr) -> float:
        return float(expr.core.evaluate(self.values)[0])

    def evaluate_array(self, expr: Expr) -> list[float]:
        """配列の式の値(行優先に並べた列)。定式化が解を取り出すのに使う。"""
        values: list[float] = expr.core.evaluate(self.values)
        return values

    def _model_size(self) -> tuple[int | None, int | None]:
        return self.ir.num_vars, self.ir.num_constraints

    def _append_log(self, raw: dict[str, Any]) -> None:
        if self.config.log_path is not None:
            summary = {k: v for k, v in raw.items() if k != "solution"}
            for event in summary.get("events", []):
                event["kind"].pop("solution", None)
            with Path(self.config.log_path).open("a", encoding="utf-8") as f:
                f.write(json.dumps(summary, ensure_ascii=False) + "\n")


def _row(event: dict[str, Any]) -> LogRow:
    level = event["kind"]["levels"][0]
    return LogRow(
        time_sec=event["elapsed_secs"],
        objective=level.get("value"),
        bound=level.get("bound"),
        iteration=event["work"],
        # 探索のノード数(wingopt.mip・wingopt.cp のみ。LP・局所探索のイベントには無い)
        node=event.get("nodes"),
        source="callback",
    )
