"""生産計画の在庫型の定式化(PySCIPOpt)。変数と制約は inventory_pulp.py と同じ。

数式は docs/problems/production_planning.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import Variable, quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.production_planning.dtos import (
    ProductionInput,
    ProductionOutput,
)

Index = tuple[int, int]


class InventoryPyscipopt(PyscipoptOptimizer[ProductionInput, ProductionOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 製品の添字 p = 0..num_products-1、期間の添字 t = 0..num_periods-1
        self.products = range(d.num_products)
        self.periods = range(d.num_periods)
        cells = [(p, t) for p in self.products for t in self.periods]
        # x[p, t] >= 0:製品 p を期間 t に作る量(連続)
        self.x: dict[Index, Variable] = {(p, t): m.addVar(f"x_{p}_{t}", lb=0) for p, t in cells}
        # s[p, t] >= 0:製品 p の期間 t の期末在庫(連続)
        self.s: dict[Index, Variable] = {(p, t): m.addVar(f"s_{p}_{t}", lb=0) for p, t in cells}
        # u[p, t] >= 0:製品 p の期間 t の欠品量(連続)
        self.u: dict[Index, Variable] = {(p, t): m.addVar(f"u_{p}_{t}", lb=0) for p, t in cells}

    # ===== 制約 =====

    def _add_balance_constraint(self) -> None:
        """在庫の釣り合い:s[p,t−1] + x[p,t] + u[p,t] − s[p,t] = d[p,t](s[p,−1] = 0)。"""
        for p in self.products:
            for t in self.periods:
                before = self.s[p, t - 1] if t > 0 else 0
                flow = before + self.x[p, t] + self.u[p, t] - self.s[p, t]
                self.model.addCons(flow == self.data.demands[p][t], name=f"balance_{p}_{t}")

    def _add_capacity_constraint(self) -> None:
        """資源の容量:Σ_p a[r,p] x[p,t] <= C[r,t]。"""
        for r, row in enumerate(self.data.usage):
            for t in self.periods:
                used = quicksum(a * self.x[p, t] for p, a in enumerate(row) if a)
                self.model.addCons(used <= self.data.capacities[r][t], name=f"capacity_{r}_{t}")

    # ===== 目的項 =====

    def _add_production_cost_objective(self) -> Expr:
        """生産費 Σ_pt c_p x[p,t]。"""
        costs = self.data.production_costs
        return quicksum(costs[p] * x for (p, _), x in self.x.items())

    def _add_holding_cost_objective(self) -> Expr:
        """在庫費 Σ_pt h_p s[p,t]。"""
        costs = self.data.holding_costs
        return quicksum(costs[p] * s for (p, _), s in self.s.items())

    def _add_shortage_cost_objective(self) -> Expr:
        """欠品費 Σ_pt b_p u[p,t]。"""
        costs = self.data.shortage_costs
        return quicksum(costs[p] * u for (p, _), u in self.u.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> ProductionOutput:
        def table(v: dict[Index, Variable]) -> list[list[float]]:
            return [[self.model.getVal(v[p, t]) for t in self.periods] for p in self.products]

        return ProductionOutput(
            production=table(self.x), inventory=table(self.s), shortage=table(self.u)
        )
