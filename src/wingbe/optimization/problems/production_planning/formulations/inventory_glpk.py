"""生産計画の在庫型の定式化(GLPK)。変数と制約は inventory_pulp.py と同じ。

GLPK にはモデラーが無いため、linear_builder.py の LinearModel に書く(等式は equal_to)。
数式は docs/problems/production_planning.md の「定式化」。関連:modelers/glpk_optimizer.py。
"""

from __future__ import annotations

from wingbe.optimization.common.modelers.glpk_optimizer import GlpkOptimizer
from wingbe.optimization.common.modelers.linear_builder import LinExpr, lin_sum
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.production_planning.dtos import (
    ProductionInput,
    ProductionOutput,
)

Index = tuple[int, int]


class InventoryGlpk(GlpkOptimizer[ProductionInput, ProductionOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 製品の添字 p = 0..num_products-1、期間の添字 t = 0..num_periods-1
        self.products = range(d.num_products)
        self.periods = range(d.num_periods)
        cells = [(p, t) for p in self.products for t in self.periods]
        # x[p, t] >= 0:製品 p を期間 t に作る量(連続)
        self.x: dict[Index, LinExpr] = {(p, t): m.add_var(f"x_{p}_{t}") for p, t in cells}
        # s[p, t] >= 0:製品 p の期間 t の期末在庫(連続)
        self.s: dict[Index, LinExpr] = {(p, t): m.add_var(f"s_{p}_{t}") for p, t in cells}
        # u[p, t] >= 0:製品 p の期間 t の欠品量(連続)
        self.u: dict[Index, LinExpr] = {(p, t): m.add_var(f"u_{p}_{t}") for p, t in cells}

    # ===== 制約 =====

    def _add_balance_constraint(self) -> None:
        """在庫の釣り合い:s[p,t−1] + x[p,t] + u[p,t] − s[p,t] = d[p,t](s[p,−1] = 0)。"""
        for p in self.products:
            for t in self.periods:
                before = [self.s[p, t - 1]] if t > 0 else []
                flow = lin_sum([*before, self.x[p, t], self.u[p, t], -self.s[p, t]])
                self.model.add_constraint(
                    flow.equal_to(self.data.demands[p][t]), f"balance_{p}_{t}"
                )

    def _add_capacity_constraint(self) -> None:
        """資源の容量:Σ_p a[r,p] x[p,t] <= C[r,t]。"""
        for r, row in enumerate(self.data.usage):
            for t in self.periods:
                used = lin_sum(a * self.x[p, t] for p, a in enumerate(row) if a)
                self.model.add_constraint(used <= self.data.capacities[r][t], f"capacity_{r}_{t}")

    # ===== 目的項 =====

    def _add_production_cost_objective(self) -> Expr:
        """生産費 Σ_pt c_p x[p,t]。"""
        costs = self.data.production_costs
        return lin_sum(costs[p] * x for (p, _), x in self.x.items())

    def _add_holding_cost_objective(self) -> Expr:
        """在庫費 Σ_pt h_p s[p,t]。"""
        costs = self.data.holding_costs
        return lin_sum(costs[p] * s for (p, _), s in self.s.items())

    def _add_shortage_cost_objective(self) -> Expr:
        """欠品費 Σ_pt b_p u[p,t]。"""
        costs = self.data.shortage_costs
        return lin_sum(costs[p] * u for (p, _), u in self.u.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> ProductionOutput:
        def table(v: dict[Index, LinExpr]) -> list[list[float]]:
            return [[v[p, t].value(self.values) for t in self.periods] for p in self.products]

        return ProductionOutput(
            production=table(self.x), inventory=table(self.s), shortage=table(self.u)
        )
