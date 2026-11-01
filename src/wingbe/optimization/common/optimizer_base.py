"""求解の手順の基底 OptimizerBase(1 レベル)と、辞書式目的をレベルごとに解く StagedOptimizerBase。

定式化(problems/*/formulations)は変数・制約・目的項・解の取り出しを、モデラーの基底(modelers/)は
モデルの作成・求解・式の評価を実装する。構築と求解の時間は分けて記録し、時間制限は求解だけに掛ける。
関連:config.py、solve_log.py、modelers/*.py。
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, ClassVar

from pydantic import BaseModel

from wingbe.optimization.common.config import (
    ModelerName,
    ObjectiveLevel,
    OptimizationConfig,
    TimelimitScope,
)
from wingbe.optimization.common.solve_log import (
    LogRow,
    OptimizationStatus,
    SolveLog,
    StageLog,
    combine_status,
)

# モデラー固有の式(PuLP の LpAffineExpression など)。モデラーごとに型が違うため Any で受ける
Expr = Any


@dataclass
class StageOutcome:
    """モデラーの基底が返す、1 レベルを解いた結果。"""

    status: OptimizationStatus
    value: float | None = None
    bound: float | None = None
    rows: list[LogRow] = field(default_factory=list)


class OptimizerBase[In: BaseModel, Out: BaseModel](ABC):
    """1 レベルの目的を解く手順(Template Method)。辞書式目的は StagedOptimizerBase を使う。"""

    modeler: ClassVar[ModelerName]

    def __init__(self, data: In, config: OptimizationConfig) -> None:
        self.data = data
        self.config = config
        # 時間の計り方(テストで差し替える)
        self.clock: Callable[[], float] = time.perf_counter

    @classmethod
    def is_available(cls) -> bool:
        """ソルバーが入っているか(入っていなければ UNAVAILABLE として飛ばす)。"""
        return True

    # ===== 定式化が実装する =====

    @abstractmethod
    def _add_variables(self) -> None: ...

    @abstractmethod
    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        """制約名 → その制約を追加する関数。config.constraints に挙がったものだけを呼ぶ。"""

    @abstractmethod
    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        """目的項名 → その式を作る関数。"""

    @abstractmethod
    def _extract(self) -> Out:
        """直前に解いた解から出力を作る。"""

    # ===== モデラーの基底が実装する =====

    @abstractmethod
    def _create_model(self) -> None: ...

    @abstractmethod
    def _solve_objective(self, objective: Expr, timelimit: float) -> StageOutcome:
        """objective を最小化する。"""

    @abstractmethod
    def _evaluate(self, expr: Expr) -> float:
        """直前に解いた解で式の値を求める。"""

    def _size(self) -> tuple[int | None, int | None]:
        """(変数の数, 制約の数)。取れなければ None。"""
        return None, None

    def _weighted_sum(self, terms: Mapping[str, Expr], weights: ObjectiveLevel) -> Expr:
        """Σ w·t。遅いモデラーだけ上書きする。"""
        total: Expr = None
        for name, weight in weights.items():
            part = weight * terms[name]
            total = part if total is None else total + part
        return total

    # ===== 手順 =====

    def solve(self) -> tuple[Out | None, SolveLog]:
        if len(self.config.objective) > 1:
            return None, SolveLog.failed(
                OptimizationStatus.ERROR,
                f"{type(self).__name__} は辞書式目的に対応していません(StagedOptimizerBase を使う)",
            )
        start = self.clock()
        terms = self._build()
        build_time = self.clock() - start
        level = self.config.objective[0]
        stage = self._run_stage(0, level, self._weighted_sum(terms, level), self.config.timelimit)
        stage.build_time_sec = build_time
        output, values = self._collect(terms, 0) if stage.status.has_solution else (None, {})
        return output, self._log([stage], values)

    def _build(self) -> dict[str, Expr]:
        """モデルを作り、有効な制約と、使う目的項を追加する。"""
        self._create_model()
        self._add_variables()
        builders = self._constraints()
        unknown = sorted(set(self.config.constraints) - set(builders))
        if unknown:
            raise ValueError(f"未知の制約: {unknown}(定義済み: {sorted(builders)})")
        for name in self.config.constraints:
            builders[name]()
        makers = self._objective_terms()
        unknown = sorted(self.config.term_names() - set(makers))
        if unknown:
            raise ValueError(f"未知の目的項: {unknown}(定義済み: {sorted(makers)})")
        return {name: makers[name]() for name in sorted(self.config.term_names())}

    def _run_stage(
        self, priority: int, level: ObjectiveLevel, objective: Expr, timelimit: float
    ) -> StageLog:
        start = self.clock()
        outcome = self._solve_objective(objective, timelimit)
        return StageLog(
            priority=priority,
            objective=level,
            status=outcome.status,
            value=outcome.value,
            bound=outcome.bound,
            solve_time_sec=self.clock() - start,
            timelimit_sec=timelimit,
            rows=outcome.rows,
        )

    def _collect(self, terms: Mapping[str, Expr], priority: int) -> tuple[Out, dict[str, float]]:
        """出力と、ソルバーの解で評価した目的項の値。

        値は 0〜priority のレベルの目的項だけ(まだ最小化していない項は、補助変数が緩くて実際の値と
        ずれることがあるため)。
        """
        names = {name for level in self.config.objective[: priority + 1] for name in level}
        values = {name: self._evaluate(terms[name]) for name in sorted(names)}
        return self._extract(), values

    def _log(self, stages: list[StageLog], terms: dict[str, float]) -> SolveLog:
        num_vars, num_constraints = self._size()
        return SolveLog(
            status=combine_status(stages),
            stages=stages,
            build_time_sec=sum(s.build_time_sec for s in stages),
            solve_time_sec=sum(s.solve_time_sec for s in stages),
            objective_terms=terms,
            num_vars=num_vars,
            num_constraints=num_constraints,
        )


class StagedOptimizerBase[In: BaseModel, Out: BaseModel](OptimizerBase[In, Out]):
    """辞書式目的を、上のレベルの目的値を制約で固定しながら 1 レベルずつ解く。"""

    @abstractmethod
    def _fix_objective(self, objective: Expr, upper_bound: float) -> None:
        """objective <= upper_bound を制約として足す。"""

    def _begin_stage(
        self, terms: dict[str, Expr], fixed: list[tuple[ObjectiveLevel, float]]
    ) -> dict[str, Expr]:
        """2 レベル目以降を解く前に呼ぶ。モデルを作り直すモデラー(wingopt)だけが上書きする。

        fixed はそれまでに固定した (レベルの重み, 上限) の列。既定はそのまま続ける。
        """
        return terms

    def solve(self) -> tuple[Out | None, SolveLog]:
        levels = self.config.objective
        per_priority = self.config.timelimit_scope == TimelimitScope.PER_PRIORITY
        start = self.clock()
        terms = self._build()
        build_time = self.clock() - start
        stages: list[StageLog] = []
        fixed: list[tuple[ObjectiveLevel, float]] = []
        output: Out | None = None
        values: dict[str, float] = {}
        remaining = self.config.timelimit
        for priority, level in enumerate(levels):
            limit = self.config.timelimit if per_priority else remaining
            if limit <= 0:
                stages += self._skipped_stages(priority)
                break
            if priority > 0:
                start = self.clock()
                terms = self._begin_stage(terms, fixed)
                build_time = self.clock() - start
            objective = self._weighted_sum(terms, level)
            stage = self._run_stage(priority, level, objective, limit)
            stage.build_time_sec = build_time
            stages.append(stage)
            remaining -= stage.solve_time_sec
            if not stage.status.has_solution or stage.value is None:
                stages += self._skipped_stages(priority + 1)
                break
            output, values = self._collect(terms, priority)
            if priority + 1 < len(levels):
                upper = self._upper_bound(stage.value)
                self._fix_objective(objective, upper)
                fixed.append((level, upper))
        return output, self._log(stages, values)

    def _upper_bound(self, best: float) -> float:
        return best + max(self.config.abs_tol, self.config.rel_tol * abs(best))

    def _skipped_stages(self, first: int) -> list[StageLog]:
        """first 以降の、解かなかったレベル(NOT_FOUND)。"""
        return [
            StageLog(
                priority=k,
                objective=self.config.objective[k],
                status=OptimizationStatus.NOT_FOUND,
                skipped=True,
            )
            for k in range(first, len(self.config.objective))
        ]
