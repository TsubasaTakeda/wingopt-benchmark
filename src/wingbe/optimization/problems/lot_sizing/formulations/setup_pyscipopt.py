"""ロットサイジングの段取り型の定式化(PySCIPOpt)。変数と制約は setup_pulp.py と同じ。

数式は docs/problems/lot_sizing.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import Variable, quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput, LotSizingOutput


class SetupPyscipopt(PyscipoptOptimizer[LotSizingInput, LotSizingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, add = self.data, self.model.addVar
        # 製品の添字 p = 0..num_products-1、期間の添字 t = 0..num_periods-1
        self.products = range(d.num_products)
        self.periods = range(d.num_periods)
        keys = [(p, t) for p in self.products for t in self.periods]
        # x[p, t] ∈ [0, C_t]:製品 p を期間 t に作る量(連続)
        self.x: dict[tuple[int, int], Variable] = {
            (p, t): add(f"x_{p}_{t}", lb=0, ub=d.capacities[t]) for p, t in keys
        }
        # I[p, t] ∈ [0, Σ_{τ>t} d_pτ]:製品 p の期間 t の期末在庫(連続。残りの需要より多くは持たない)
        self.inv: dict[tuple[int, int], Variable] = {
            (p, t): add(f"I_{p}_{t}", lb=0, ub=d.remaining_demand(p, t + 1)) for p, t in keys
        }
        # y[p, t] ∈ {0, 1}:製品 p を期間 t に段取りするなら 1
        self.y: dict[tuple[int, int], Variable] = {
            (p, t): add(f"y_{p}_{t}", vtype="B") for p, t in keys
        }

    # ===== 制約 =====

    def _add_balance_constraint(self) -> None:
        """在庫の釣り合い:I[p,t−1] + x[p,t] − I[p,t] = d_pt(I[p,−1] = 0)。"""
        for p in self.products:
            for t in self.periods:
                before = self.inv[p, t - 1] if t > 0 else 0
                flow = before + self.x[p, t] - self.inv[p, t]
                self.model.addCons(flow == self.data.demands[p][t], name=f"balance_{p}_{t}")

    def _add_capacity_constraint(self) -> None:
        """期間ごとの容量:Σ_p (x[p,t] + st_p y[p,t]) <= C_t。"""
        st = self.data.setup_times
        for t in self.periods:
            used = quicksum(self.x[p, t] + st[p] * self.y[p, t] for p in self.products)
            self.model.addCons(used <= self.data.capacities[t], name=f"capacity_{t}")

    def _add_setup_constraint(self) -> None:
        """段取りした期間だけ作れる(強い M。M_pt は残りの需要まで):x[p,t] <= M_pt y[p,t]。"""
        for (p, t), x in self.x.items():
            limit = self.data.setup_limit(p, t) * self.y[p, t]
            self.model.addCons(x <= limit, name=f"setup_{p}_{t}")

    def _add_setup_big_m_constraint(self) -> None:
        """段取りした期間だけ作れる(弱い大きな M):x[p,t] <= C_t y[p,t]。"""
        for (p, t), x in self.x.items():
            limit = self.data.capacities[t] * self.y[p, t]
            self.model.addCons(x <= limit, name=f"setup_big_m_{p}_{t}")

    # ===== 目的項 =====

    def _add_setup_cost_objective(self) -> Expr:
        """段取りの費用の合計 Σ_pt s_p y[p,t]。"""
        return quicksum(self.data.setup_costs[p] * y for (p, _), y in self.y.items())

    def _add_holding_cost_objective(self) -> Expr:
        """在庫の費用の合計 Σ_pt h_p I[p,t]。"""
        return quicksum(self.data.holding_costs[p] * i for (p, _), i in self.inv.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> LotSizingOutput:
        def table(var: dict[tuple[int, int], Variable]) -> list[list[float]]:
            return [[self.model.getVal(var[p, t]) for t in self.periods] for p in self.products]

        return LotSizingOutput(
            production=table(self.x),
            inventory=table(self.inv),
            setups=[[v > 0.5 for v in row] for row in table(self.y)],
        )
