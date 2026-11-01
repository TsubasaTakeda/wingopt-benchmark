"""基底クラスのテスト用の偽のモデラー。ソルバーを使わず、台本どおりの結果と経過時間を返す。

目的項は数値そのもの(式 = 数)とし、時計は台本の時間だけ進める。関連:test_optimizer_base.py。
"""

from __future__ import annotations

from dataclasses import dataclass, field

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
        # 台本(レベルごとの結果と経過時間)
        self.steps = list(steps)
        # モデルを作るのにかかる時間(偽の時計を進める)
        self.build_time = build_time
        self.fake_clock = FakeClock()
        self.clock = self.fake_clock
        # 基底クラスから受け取ったもの
        self.record = Record()

    def _create_model(self) -> None:
        self.fake_clock.now += self.build_time

    def _add_variables(self) -> None:
        pass

    def _add_a_constraint(self) -> None:
        self.record.constraints.append("a")

    def _add_b_constraint(self) -> None:
        self.record.constraints.append("b")

    def _add_cost_objective(self) -> Expr:
        return self.data.terms["cost"]

    def _add_delay_objective(self) -> Expr:
        return self.data.terms["delay"]

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        step = self.steps.pop(0)
        self.record.timelimits.append(timelimit)
        self.fake_clock.now += min(step.duration, timelimit)
        self.record.stages += 1
        return step.outcome

    def _value_of(self, expr: Expr) -> float:
        return float(expr)

    def _extract_output(self) -> FakeOutput:
        return FakeOutput(stage=self.record.stages)

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        self.record.fixes.append((float(objective), upper_bound))


class FakeSingle(OptimizerBase[FakeInput, FakeOutput]):
    """辞書式目的に対応しないモデラー(1 レベルだけ解く)。"""

    modeler = ModelerName.FAKE

    def _create_model(self) -> None:
        pass

    def _add_variables(self) -> None:
        pass

    def _add_cost_objective(self) -> Expr:
        return self.data.terms["cost"]

    def _add_delay_objective(self) -> Expr:
        return self.data.terms["delay"]

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        raise AssertionError("呼ばれないはず")

    def _value_of(self, expr: Expr) -> float:
        return float(expr)

    def _extract_output(self) -> FakeOutput:
        return FakeOutput(stage=0)
