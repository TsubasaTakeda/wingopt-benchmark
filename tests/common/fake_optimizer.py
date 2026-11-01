"""基底クラスのテスト用の偽のモデラー。ソルバーを使わず、台本どおりの結果と経過時間を返す。

目的項は数値そのもの(式 = 数)とし、時計は台本の時間だけ進める。関連:test_optimizer_base.py。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import partial

from pydantic import BaseModel

from wingbe.optimization.common.config import ModelerName, OptimizationConfig
from wingbe.optimization.common.optimizer_base import (
    Expr,
    OptimizerBase,
    StagedOptimizerBase,
    StageOutcome,
)


class FakeInput(BaseModel):
    terms: dict[str, float]


class FakeOutput(BaseModel):
    stage: int


@dataclass
class Step:
    """1 レベル分の台本。"""

    outcome: StageOutcome
    duration: float = 1.0


@dataclass
class FakeClock:
    now: float = 0.0

    def __call__(self) -> float:
        return self.now


@dataclass
class Record:
    """偽のモデラーが受け取ったもの。"""

    timelimits: list[float] = field(default_factory=list)
    fixes: list[tuple[float, float]] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    stages: int = 0


class FakeStaged(StagedOptimizerBase[FakeInput, FakeOutput]):
    modeler = ModelerName.FAKE

    def __init__(
        self, data: FakeInput, config: OptimizationConfig, steps: list[Step], build_time: float = 0
    ) -> None:
        super().__init__(data, config)
        self.steps = list(steps)
        self.build_time = build_time
        self.fake_clock = FakeClock()
        self.clock = self.fake_clock
        self.record = Record()

    def _create_model(self) -> None:
        self.fake_clock.now += self.build_time

    def _add_variables(self) -> None:
        pass

    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        return {name: partial(self.record.constraints.append, name) for name in "ab"}

    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        return {name: partial(float, value) for name, value in self.data.terms.items()}

    def _solve_objective(self, objective: Expr, timelimit: float) -> StageOutcome:
        step = self.steps.pop(0)
        self.record.timelimits.append(timelimit)
        self.fake_clock.now += min(step.duration, timelimit)
        self.record.stages += 1
        return step.outcome

    def _evaluate(self, expr: Expr) -> float:
        return float(expr)

    def _extract(self) -> FakeOutput:
        return FakeOutput(stage=self.record.stages)

    def _fix_objective(self, objective: Expr, upper_bound: float) -> None:
        self.record.fixes.append((float(objective), upper_bound))


class FakeSingle(OptimizerBase[FakeInput, FakeOutput]):
    """辞書式目的に対応しないモデラー(1 レベルだけ解く)。"""

    modeler = ModelerName.FAKE

    def _create_model(self) -> None:
        pass

    def _add_variables(self) -> None:
        pass

    def _constraints(self) -> Mapping[str, Callable[[], None]]:
        return {}

    def _objective_terms(self) -> Mapping[str, Callable[[], Expr]]:
        return {name: partial(float, value) for name, value in self.data.terms.items()}

    def _solve_objective(self, objective: Expr, timelimit: float) -> StageOutcome:
        raise AssertionError("呼ばれないはず")

    def _evaluate(self, expr: Expr) -> float:
        return float(expr)

    def _extract(self) -> FakeOutput:
        return FakeOutput(stage=0)
