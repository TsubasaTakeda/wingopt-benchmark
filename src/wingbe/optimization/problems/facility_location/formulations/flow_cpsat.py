"""施設配置問題の流量型の定式化(CP-SAT)。変数と制約は flow_pulp.py と同じだが、輸送量は整数変数。

CP-SAT は連続変数を扱えない。データは整数なので、輸送量を整数に限った問題として解く(最適値が
連続の場合と同じとは限らないが、需要量が整数なら通常は一致する)。数式は
docs/problems/facility_location.md の「定式化」。関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer, integer_data
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)


class FlowCpsat(CpsatOptimizer[FacilityLocationInput, FacilityLocationOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 施設の添字 i = 0..num_facilities-1、顧客の添字 j = 0..num_customers-1
        self.facilities = range(d.num_facilities)
        self.customers = range(d.num_customers)
        # 整数にしたデータ(開設費 f_i・容量 u_i・需要量 d_j・輸送費 c_ij)
        self.fixed_costs = [integer_data(f, "開設費") for f in d.fixed_costs]
        self.capacities = [integer_data(u, "容量") for u in d.capacities]
        self.demands = [integer_data(v, "需要量") for v in d.demands]
        self.costs = [[integer_data(c, "輸送費") for c in row] for row in d.costs]
        # y[i] ∈ {0, 1}:施設 i を開くなら 1
        self.y: list[cp_model.IntVar] = [m.new_bool_var(f"y_{i}") for i in self.facilities]
        # x[i, j] ∈ {0, …, min(u_i, d_j)}:施設 i から顧客 j への輸送量(整数)
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (i, j): m.new_int_var(0, self._limit(i, j), f"x_{i}_{j}")
            for i in self.facilities
            for j in self.customers
        }

    def _limit(self, i: int, j: int) -> int:
        """施設 i から顧客 j へ運べる量の上限 min(u_i, d_j)。"""
        return min(self.capacities[i], self.demands[j])

    # ===== 制約 =====

    def _add_demand_constraint(self) -> None:
        """顧客に届く量の合計は需要量以上:Σ_i x[i,j] >= d_j。"""
        for j in self.customers:
            self.model.add(sum(self.x[i, j] for i in self.facilities) >= self.demands[j])

    def _add_capacity_constraint(self) -> None:
        """開いた施設だけが、容量まで出せる:Σ_j x[i,j] <= u_i y[i]。"""
        for i in self.facilities:
            shipped = sum(self.x[i, j] for j in self.customers)
            self.model.add(shipped <= self.capacities[i] * self.y[i])

    def _add_strong_linking_constraint(self) -> None:
        """経路ごとの結び付け:x[i,j] <= min(u_i, d_j) y[i](LP 緩和を強める、省いても解は同じ)。"""
        for (i, j), x in self.x.items():
            self.model.add(x <= self._limit(i, j) * self.y[i])

    # ===== 目的項 =====

    def _add_fixed_cost_objective(self) -> Expr:
        """開設費の合計 Σ_i f_i y[i]。"""
        return sum(f * y for f, y in zip(self.fixed_costs, self.y, strict=True))

    def _add_transport_cost_objective(self) -> Expr:
        """輸送費の合計 Σ_ij c_ij x[i,j]。"""
        return sum(self.costs[i][j] * x for (i, j), x in self.x.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> FacilityLocationOutput:
        value = self.solver.value
        return FacilityLocationOutput(
            open_facilities=[bool(self.solver.boolean_value(y)) for y in self.y],
            shipments=[
                [float(value(self.x[i, j])) for j in self.customers] for i in self.facilities
            ],
        )
