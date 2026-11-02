"""求解の記録:状態 OptimizationStatus、探索の 1 行 LogRow、1 レベル分の StageLog、全体の SolveLog。

SolveLog は JSON で保存する(to_json / from_json)。Excel などへの出力は reporting 側で行う。
関連:optimizer_base.py(作る側)、benchmark/worker.py(保存する側)。
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.config import ObjectiveLevel


class OptimizationStatus(StrEnum):
    OPTIMAL = "optimal"
    # 最適だが、ソルバー自身が丸め誤差程度の違反を申告した(wingopt。違反の量は reason)
    OPTIMAL_INEXACT = "optimal_inexact"
    FEASIBLE = "feasible"
    INFEASIBLE = "infeasible"
    UNBOUNDED = "unbounded"
    # 時間内に解が見つからなかった(打ち切ったレベルも含む)
    NOT_FOUND = "not_found"
    # どの状態にも当てはまらない、または失敗した(理由を reason に書く)
    ERROR = "error"
    # ソルバーが入っていない(その方式を飛ばして他は続ける)
    UNAVAILABLE = "unavailable"
    # ソルバーがこの種類のモデルを扱えない(例:LP 専用のソルバーに整数変数)。結果の 1 つとして残す
    UNSUPPORTED = "unsupported"

    @property
    def is_optimal(self) -> bool:
        """最適(丸め誤差程度の違反を申告した OPTIMAL_INEXACT も含む)。"""
        return self in (OptimizationStatus.OPTIMAL, OptimizationStatus.OPTIMAL_INEXACT)

    @property
    def has_solution(self) -> bool:
        return self.is_optimal or self == OptimizationStatus.FEASIBLE


class LogRow(BaseModel):
    """探索の途中の 1 点。値・限界はそのレベルの目的(重み付き和)。取れない値は None。"""

    model_config = ConfigDict(frozen=True)

    time_sec: float
    objective: float | None
    bound: float | None
    node: int | None = None
    iteration: int | None = None
    source: Literal["callback", "log_file"]


class StageLog(BaseModel):
    """辞書式目的の 1 レベル(priority は 0 が最優先)の結果。"""

    priority: int
    objective: ObjectiveLevel
    status: OptimizationStatus
    value: float | None = None
    bound: float | None = None
    build_time_sec: float = 0.0
    solve_time_sec: float = 0.0
    timelimit_sec: float = 0.0
    # 単体法・内点法の反復回数の合計(取れなければ None)
    iterations: int | None = None
    # ソルバー自身が報告した求解の時間。solve_time_sec(壁時計)はモデルの受け渡しも含む
    solver_time_sec: float | None = None
    # ソルバーが状態に添えた説明(例:OPTIMAL_INEXACT の違反の量)
    reason: str | None = None
    # 分枝限定法で調べたノードの数(MIP だけ。取れなければ None)
    nodes: int | None = None
    # 時間を使い切って解かなかったレベル
    skipped: bool = False
    rows: list[LogRow] = Field(default_factory=list)

    @property
    def gap(self) -> float | None:
        """|value − bound| / max(1, |value|)。"""
        if self.value is None or self.bound is None:
            return None
        return abs(self.value - self.bound) / max(1.0, abs(self.value))


class SolveLog(BaseModel):
    """1 回の求解の記録。objective_terms はソルバーが返した解で評価した各目的項の値。"""

    status: OptimizationStatus
    reason: str | None = None
    stages: list[StageLog] = Field(default_factory=list)
    build_time_sec: float = 0.0
    solve_time_sec: float = 0.0
    objective_terms: dict[str, float] = Field(default_factory=dict)
    num_vars: int | None = None
    num_constraints: int | None = None

    def to_json(self) -> str:
        return self.model_dump_json(indent=2)

    @classmethod
    def from_json(cls, text: str) -> SolveLog:
        return cls.model_validate_json(text)

    @classmethod
    def failed(cls, status: OptimizationStatus, reason: str) -> SolveLog:
        """構築前に失敗したとき(ソルバーが無い・例外)の記録。"""
        return cls(status=status, reason=reason)


def combine_status(stages: list[StageLog]) -> OptimizationStatus:
    """各レベルの状態から全体の状態を決める。

    全レベルが OPTIMAL なら OPTIMAL、OPTIMAL_INEXACT が混ざれば OPTIMAL_INEXACT。
    先頭のレベルで解が無ければその状態。途中のレベルで止まっても、
    それまでの解は実行可能なので FEASIBLE(ERROR は ERROR のまま)。
    """
    if not stages:
        return OptimizationStatus.ERROR
    if any(s.status == OptimizationStatus.ERROR for s in stages):
        return OptimizationStatus.ERROR
    if not stages[0].status.has_solution:
        return stages[0].status
    if all(s.status == OptimizationStatus.OPTIMAL for s in stages):
        return OptimizationStatus.OPTIMAL
    if all(s.status.is_optimal for s in stages):
        return OptimizationStatus.OPTIMAL_INEXACT
    return OptimizationStatus.FEASIBLE
