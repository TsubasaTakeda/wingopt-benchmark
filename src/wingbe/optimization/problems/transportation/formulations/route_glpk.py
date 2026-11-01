"""輸送問題の経路型の定式化(GLPK)。変数と制約は route_pulp.py と同じ。

GLPK にはモデラーが無いため、linear_builder.py の LinearModel に書く。数式は
docs/problems/transportation.md の「定式化」。関連:modelers/glpk_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.glpk_optimizer import GlpkOptimizer
from wingbe.optimization.common.modelers.linear_builder import LinExpr, lin_sum
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)


class RouteGlpk(GlpkOptimizer[TransportationInput, TransportationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # 工場の添字 i = 0..num_sources-1、店の添字 j = 0..num_sinks-1
        self.sources = range(d.num_sources)
        self.sinks = range(d.num_sinks)
        # x[i, j] >= 0:工場 i から店 j への輸送量(連続)
        self.x: dict[tuple[int, int], LinExpr] = {
            (i, j): self.model.add_var(f"x_{i}_{j}") for i in self.sources for j in self.sinks
        }

    # ===== 制約 =====

    def _add_supply_constraint(self) -> None:
        """工場から出す量の合計は供給量以下:Σ_j x[i,j] <= s_i。"""
        for i in self.sources:
            shipped = lin_sum(self.x[i, j] for j in self.sinks)
            self.model.add_constraint(shipped <= self.data.supplies[i], f"supply_{i}")

    def _add_demand_constraint(self) -> None:
        """店に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.sinks:
            received = lin_sum(self.x[i, j] for i in self.sources)
            self.model.add_constraint(received >= self.data.demands[j], f"demand_{j}")

    # ===== 目的項 =====

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return lin_sum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> TransportationOutput:
        return TransportationOutput(
            shipments=[[self.x[i, j].value(self.values) for j in self.sinks] for i in self.sources]
        )
