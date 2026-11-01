"""輸送問題の経路型の定式化(PuLP)。工場 i → 店 j の輸送量を連続変数 x[i,j] で表す LP。

数式は docs/problems/transportation.md の「定式化」。関連:modelers/pulp_optimizer.py、
同じ定式化の他のモデラー版(route_pyscipopt.py・route_wingopt.py)。
"""

from __future__ import annotations

import pulp

from wingbe.optimization.common.modelers.pulp_optimizer import PulpOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)


class RoutePulp(PulpOptimizer[TransportationInput, TransportationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 工場の添字 i = 0..num_sources-1、店の添字 j = 0..num_sinks-1
        self.sources = range(d.num_sources)
        self.sinks = range(d.num_sinks)
        # x[i, j] >= 0:工場 i から店 j への輸送量(連続)
        self.x: dict[tuple[int, int], pulp.LpVariable] = {
            (i, j): self.prob.add_variable(f"x_{i}_{j}", lowBound=0)
            for i in self.sources
            for j in self.sinks
        }

    # ===== 制約 =====

    def _add_supply_constraint(self) -> None:
        """工場から出す量の合計は供給量以下:Σ_j x[i,j] <= s_i。"""
        for i in self.sources:
            shipped = pulp.lpSum(self.x[i, j] for j in self.sinks)
            self.prob += (shipped <= self.data.supplies[i], f"supply_{i}")

    def _add_demand_constraint(self) -> None:
        """店に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.sinks:
            received = pulp.lpSum(self.x[i, j] for i in self.sources)
            self.prob += (received >= self.data.demands[j], f"demand_{j}")

    # ===== 目的項 =====

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return pulp.lpSum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> TransportationOutput:
        return TransportationOutput(
            shipments=[[self.x[i, j].value() or 0.0 for j in self.sinks] for i in self.sources]
        )
