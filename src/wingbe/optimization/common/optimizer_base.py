"""求解の手順の基底 OptimizerBase(1 レベル)と、辞書式目的をレベルごとに解く StagedOptimizerBase。

定式化(problems/*/formulations)は変数・制約・目的項・解の取り出しを、モデラーの基底(modelers/)は
モデルの作成・最小化・式の値を実装する。構築と求解の時間は分けて記録し、時間制限は求解だけに掛ける。
メソッドの名前の決まりは CLAUDE.md の「定式化の書き方」。
関連:config.py、solve_log.py、modelers/*.py。
"""

from __future__ import annotations

import re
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

# 制約と目的項は、この名前のメソッドとして定義する(名前の一覧はメソッド名から求める)
_CONSTRAINT_METHOD = re.compile(r"^_add_(\w+?)_constraint$")
_OBJECTIVE_METHOD = re.compile(r"^_add_(\w+?)_objective$")


class UnsupportedModelError(Exception):
    """ソルバーがこの種類のモデルを扱えない(例:LP 専用のソルバーに整数変数)。

    状態 UNSUPPORTED になる。
    """


@dataclass
class StageOutcome:
    """モデラーの基底が返す、1 レベルを最小化した結果。分からない値は None。"""

    status: OptimizationStatus
    value: float | None = None
    bound: float | None = None
    rows: list[LogRow] = field(default_factory=list)
    # 単体法・内点法の反復回数の合計(LP の比較に使う)
    iterations: int | None = None
    # ソルバー自身が報告した求解の時間(モデルの受け渡し・外部プロセスの起動を含まない)
    solver_time_sec: float | None = None
    # ソルバーが状態に添えた説明(例:OPTIMAL_INEXACT の違反の量)
    reason: str | None = None
    # 分枝限定法で調べたノードの数(MIP だけ。取れなければ None)
    nodes: int | None = None


class OptimizerBase[In: BaseModel, Out: BaseModel](ABC):
    """1 レベルの目的を解く手順(Template Method)。辞書式目的は StagedOptimizerBase を使う。

    モデルを作る順序(build_model):
      1. _create_model()             モデラーの基底:空のモデルを作る
      2. _add_variables()            定式化:変数を追加する
      3. _add_model_structure()      定式化:変数の意味を保つための、常に入れる制約(任意)
      4. add_constraints()           config.constraints に挙げた _add_<名前>_constraint だけを呼ぶ
      5. add_objectives()            config.objective で使う _add_<名前>_objective だけを呼ぶ
    """

    modeler: ClassVar[ModelerName]

    def __init__(self, data: In, config: OptimizationConfig) -> None:
        # 問題の入力(problems/*/dtos.py の Input)
        self.data = data
        # 1 回の求解の設定(使う制約・目的・時間制限など)
        self.config = config
        # 時間の計り方(テストで差し替える)
        self.clock: Callable[[], float] = time.perf_counter

    # 使えるスレッド数の上限(None なら上限なし)。指定できない値はエラーにする
    max_threads: ClassVar[int | None] = None

    @classmethod
    def is_available(cls) -> bool:
        """ソルバーが入っているか(入っていなければ UNAVAILABLE として飛ばす)。"""
        return True

    @classmethod
    def check_config(cls, config: OptimizationConfig) -> None:
        """このモデラー・ソルバーで指定できない設定なら ValueError を送出する。

        実験の YAML を読むとき(実行前)と、解く直前の両方で呼ぶ。黙って無視される設定を作らないため。
        """
        if cls.max_threads is not None and config.threads > cls.max_threads:
            raise ValueError(
                f"{cls.modeler} は threads を {cls.max_threads} までしか指定できません"
                f"(指定:{config.threads})"
            )
        cls._check_solver_params(config)

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        """solver_params の名前と値を確かめる。モデラーの基底が上書きする(既定は受け付けない)。"""
        if config.solver_params:
            raise ValueError(f"{cls.modeler} は solver_params を受け付けません")

    @classmethod
    def constraint_names(cls) -> set[str]:
        """定義されている制約の名前(_add_<名前>_constraint の <名前>)。"""
        return _method_names(cls, _CONSTRAINT_METHOD)

    @classmethod
    def objective_names(cls) -> set[str]:
        """定義されている目的項の名前(_add_<名前>_objective の <名前>)。"""
        return _method_names(cls, _OBJECTIVE_METHOD)

    # ===== 定式化が実装する =====

    @abstractmethod
    def _add_variables(self) -> None:
        """変数を追加する。各変数の意味・添字の範囲・型をコメントに書くこと。"""

    def _add_model_structure(self) -> None:
        """変数の意味を保つための、常に入れる制約(例:y[b] は箱 b を使うときだけ 1)。既定は無し。"""
        return None

    @abstractmethod
    def _extract_output(self) -> Out:
        """直前に解いた解から出力を作る。"""

    # 制約は `def _add_<名前>_constraint(self) -> None`、目的項は
    # `def _add_<名前>_objective(self) -> Expr`(最小化する式を返す)として定義する。

    # ===== モデラーの基底が実装する =====

    @abstractmethod
    def _create_model(self) -> None:
        """空のモデルを作る。"""

    @abstractmethod
    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        """objective を最小化する。"""

    @abstractmethod
    def _value_of(self, expr: Expr) -> float:
        """直前に解いた解での式の値。"""

    def _model_size(self) -> tuple[int | None, int | None]:
        """(変数の数, 制約の数)。取れなければ None。"""
        return None, None

    def _weighted_sum(self, terms: Mapping[str, Expr], weights: ObjectiveLevel) -> Expr:
        """Σ 重み × 目的項。遅いモデラーだけ上書きする。"""
        total: Expr = None
        for name, weight in weights.items():
            part = weight * terms[name]
            total = part if total is None else total + part
        return total

    # ===== モデルを作る =====

    def build_model(self) -> dict[str, Expr]:
        """モデルを作り、目的項名 → 式 を返す(順序はクラスの説明)。"""
        self._create_model()
        self._add_variables()
        self._add_model_structure()
        self.add_constraints()
        return self.add_objectives()

    def add_constraints(self) -> None:
        """config.constraints に挙げた制約だけを、_add_<名前>_constraint で追加する。"""
        _check_known("制約", self.config.constraints, self.constraint_names())
        for name in self.config.constraints:
            getattr(self, f"_add_{name}_constraint")()

    def add_objectives(self) -> dict[str, Expr]:
        """config.objective で使う目的項だけを、_add_<名前>_objective で作る。"""
        names = sorted(self.config.term_names())
        _check_known("目的項", names, self.objective_names())
        return {name: getattr(self, f"_add_{name}_objective")() for name in names}

    # ===== 解く =====

    def solve(self) -> tuple[Out | None, SolveLog]:
        if len(self.config.objective) > 1:
            return None, SolveLog.failed(
                OptimizationStatus.ERROR,
                f"{type(self).__name__} は辞書式目的に対応していません(StagedOptimizerBase を使う)",
            )
        start = self.clock()
        terms = self.build_model()
        build_time = self.clock() - start
        level = self.config.objective[0]
        stage = self._solve_level(0, level, self._weighted_sum(terms, level), self.config.timelimit)
        stage.build_time_sec = build_time
        has = stage.status.has_solution
        output, values = self._read_solution(terms, 0) if has else (None, {})
        return output, self._make_log([stage], values)

    def _solve_level(
        self, priority: int, level: ObjectiveLevel, objective: Expr, timelimit: float
    ) -> StageLog:
        """1 レベルを最小化し、かかった時間とともに記録する。"""
        start = self.clock()
        outcome = self._minimize(objective, timelimit)
        return StageLog(
            priority=priority,
            objective=level,
            status=outcome.status,
            value=outcome.value,
            bound=outcome.bound,
            iterations=outcome.iterations,
            solver_time_sec=outcome.solver_time_sec,
            reason=outcome.reason,
            nodes=outcome.nodes,
            solve_time_sec=self.clock() - start,
            timelimit_sec=timelimit,
            rows=outcome.rows,
        )

    def _read_solution(
        self, terms: Mapping[str, Expr], priority: int
    ) -> tuple[Out, dict[str, float]]:
        """出力と、ソルバーの解で求めた目的項の値。

        値は 0〜priority のレベルの目的項だけ(まだ最小化していない項は、補助変数が緩くて実際の値と
        ずれることがあるため)。
        """
        names = {name for level in self.config.objective[: priority + 1] for name in level}
        values = {name: self._value_of(terms[name]) for name in sorted(names)}
        return self._extract_output(), values

    def _make_log(self, stages: list[StageLog], terms: dict[str, float]) -> SolveLog:
        num_vars, num_constraints = self._model_size()
        return SolveLog(
            status=combine_status(stages),
            reason="; ".join(s.reason for s in stages if s.reason) or None,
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
    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        """objective <= upper_bound を制約として足す(上のレベルの目的値の固定)。"""

    def _prepare_next_level(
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
        terms = self.build_model()
        build_time = self.clock() - start
        stages: list[StageLog] = []
        # 固定したレベル:(重み, 目的値の上限)
        fixed: list[tuple[ObjectiveLevel, float]] = []
        output: Out | None = None
        values: dict[str, float] = {}
        remaining = self.config.timelimit
        for priority, level in enumerate(levels):
            limit = self.config.timelimit if per_priority else remaining
            if limit <= 0:
                stages += self._skipped_levels(priority)
                break
            if priority > 0:
                start = self.clock()
                terms = self._prepare_next_level(terms, fixed)
                build_time = self.clock() - start
            objective = self._weighted_sum(terms, level)
            stage = self._solve_level(priority, level, objective, limit)
            stage.build_time_sec = build_time
            stages.append(stage)
            remaining -= stage.solve_time_sec
            if not stage.status.has_solution or stage.value is None:
                stages += self._skipped_levels(priority + 1)
                break
            output, values = self._read_solution(terms, priority)
            if priority + 1 < len(levels):
                upper = self._upper_bound(stage.value)
                self._add_objective_upper_bound(objective, upper)
                fixed.append((level, upper))
        return output, self._make_log(stages, values)

    def _upper_bound(self, best: float) -> float:
        """上のレベルの目的値の固定に使う上限 best + max(abs_tol, rel_tol·|best|)。"""
        return best + max(self.config.abs_tol, self.config.rel_tol * abs(best))

    def _skipped_levels(self, first: int) -> list[StageLog]:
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


def _method_names(cls: type, pattern: re.Pattern[str]) -> set[str]:
    return {m.group(1) for name in dir(cls) if (m := pattern.match(name))}


def _check_known(what: str, names: Any, known: set[str]) -> None:
    unknown = sorted(set(names) - known)
    if unknown:
        raise ValueError(f"未知の{what}: {unknown}(定義済み: {sorted(known)})")
