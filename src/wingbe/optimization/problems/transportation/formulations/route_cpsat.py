"""輸送問題の経路型の定式化(CP-SAT)。変数と制約は route_pulp.py と同じだが、輸送量は整数変数。

CP-SAT は連続変数を扱えない。データが整数の輸送問題は完全単模で、LP の最適解も整数になるため、
整数変数で解いても同じ最適値になる。数式は docs/problems/transportation.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer, integer_data
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)


class RouteCpsat(CpsatOptimizer[TransportationInput, TransportationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 工場の添字 i = 0..num_sources-1、店の添字 j = 0..num_sinks-1
        self.sources = range(d.num_sources)
        self.sinks = range(d.num_sinks)
        # 整数にしたデータ(供給量 s_i・需要量 d_j・輸送費 c_ij)
        self.supplies = [integer_data(s, "供給量") for s in d.supplies]
        self.demands = [integer_data(v, "需要量") for v in d.demands]
        self.costs = [[integer_data(c, "輸送費") for c in row] for row in d.costs]
        # x[i, j] ∈ {0, 1, …, min(s_i, d_j)}:工場 i から店 j への輸送量(整数)
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (i, j): self.model.new_int_var(0, min(self.supplies[i], self.demands[j]), f"x_{i}_{j}")
            for i in self.sources
            for j in self.sinks
        }

    # ===== 制約 =====

    def _add_supply_constraint(self) -> None:
        """工場から出す量の合計は供給量以下:Σ_j x[i,j] <= s_i。"""
        for i in self.sources:
            self.model.add(sum(self.x[i, j] for j in self.sinks) <= self.supplies[i])

    def _add_demand_constraint(self) -> None:
        """店に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.sinks:
            self.model.add(sum(self.x[i, j] for i in self.sources) >= self.demands[j])

    # ===== 目的項 =====

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        return sum(self.costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> TransportationOutput:
        value = self.solver.value
        return TransportationOutput(
            shipments=[[float(value(self.x[i, j])) for j in self.sinks] for i in self.sources]
        )
