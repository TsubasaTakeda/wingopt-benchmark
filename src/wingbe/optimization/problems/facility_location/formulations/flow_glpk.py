"""施設配置問題の流量型の定式化(GLPK)。変数と制約は flow_pulp.py と同じ。

GLPK にはモデラーが無いため、linear_builder.py の LinearModel に書く。数式は
docs/problems/facility_location.md の「定式化」。関連:modelers/glpk_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.glpk_optimizer import GlpkOptimizer
from wingbe.optimization.common.modelers.linear_builder import LinExpr, lin_sum
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)


class FlowGlpk(GlpkOptimizer[FacilityLocationInput, FacilityLocationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 施設の添字 i = 0..num_facilities-1、顧客の添字 j = 0..num_customers-1
        self.facilities = range(d.num_facilities)
        self.customers = range(d.num_customers)
        # y[i] ∈ {0, 1}:施設 i を開くなら 1
        self.y: list[LinExpr] = [m.add_binary(f"y_{i}") for i in self.facilities]
        # x[i, j] ∈ [0, min(u_i, d_j)]:施設 i から顧客 j への輸送量(連続)
        self.x: dict[tuple[int, int], LinExpr] = {
            (i, j): m.add_var(f"x_{i}_{j}", 0.0, d.route_limit(i, j))
            for i in self.facilities
            for j in self.customers
        }

    # ===== 制約 =====

    def _add_demand_constraint(self) -> None:
        """顧客に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.customers:
            received = lin_sum(self.x[i, j] for i in self.facilities)
            self.model.add_constraint(received >= self.data.demands[j], f"demand_{j}")

    def _add_capacity_constraint(self) -> None:
        """開いた施設だけが、容量まで出せる:Σ_j x[i,j] <= u_i y[i]。"""
        for i in self.facilities:
            shipped = lin_sum(self.x[i, j] for j in self.customers)
            capacity = self.data.capacities[i] * self.y[i]
            self.model.add_constraint(shipped <= capacity, f"capacity_{i}")

    def _add_strong_linking_constraint(self) -> None:
        """経路ごとの結び付け:x[i,j] <= min(u_i, d_j) y[i](LP 緩和を強める、省いても解は同じ)。"""
        for (i, j), x in self.x.items():
            limit = self.data.route_limit(i, j) * self.y[i]
            self.model.add_constraint(x <= limit, f"link_{i}_{j}")

    # ===== 目的項 =====

    def _add_fixed_cost_objective(self) -> Expr:
        """開設費の合計 Σ_i f_i y[i]。"""
        return lin_sum(f * y for f, y in zip(self.data.fixed_costs, self.y, strict=True))

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        costs = self.data.costs
        return lin_sum(costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> FacilityLocationOutput:
        values = self.values
        return FacilityLocationOutput(
            open_facilities=[y.value(values) > 0.5 for y in self.y],
            shipments=[
                [self.x[i, j].value(values) for j in self.customers] for i in self.facilities
            ],
        )
