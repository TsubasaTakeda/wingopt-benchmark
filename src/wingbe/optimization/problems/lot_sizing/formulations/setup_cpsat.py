"""ロットサイジングの段取り型の定式化(CP-SAT)。変数と制約は setup_pulp.py と同じだが、生産量と在庫は
整数変数。

CP-SAT は連続変数を扱えない。データは整数で、段取りを決めたあとの問題は容量が整数の流れの
問題なので、生産量と在庫を整数に限っても最適値は連続の場合と同じ。
数式は docs/problems/lot_sizing.md の「定式化」。
関連:modelers/cpsat_optimizer.py。
"""

from __future__ import annotations

from ortools.sat.python import cp_model

from wingbe.optimization.common.modelers.cpsat_optimizer import CpsatOptimizer, integer_data
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput, LotSizingOutput


class SetupCpsat(CpsatOptimizer[LotSizingInput, LotSizingOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d, m = self.data, self.model
        # 製品の添字 p = 0..num_products-1、期間の添字 t = 0..num_periods-1
        self.products = range(d.num_products)
        self.periods = range(d.num_periods)
        keys = [(p, t) for p in self.products for t in self.periods]
        # 整数にしたデータ(需要量 d_pt・段取りの費用 s_p・時間 st_p・在庫の費用 h_p・容量 C_t)
        self.demands = [[integer_data(v, "需要量") for v in row] for row in d.demands]
        self.setup_costs = [integer_data(v, "段取りの費用") for v in d.setup_costs]
        self.setup_times = [integer_data(v, "段取りの時間") for v in d.setup_times]
        self.holding_costs = [integer_data(v, "在庫の費用") for v in d.holding_costs]
        self.capacities = [integer_data(v, "容量") for v in d.capacities]
        # x[p, t] ∈ {0, …, C_t}:製品 p を期間 t に作る量(整数)
        self.x: dict[tuple[int, int], cp_model.IntVar] = {
            (p, t): m.new_int_var(0, self.capacities[t], f"x_{p}_{t}") for p, t in keys
        }
        # I[p, t] ∈ {0, …, Σ_{τ>t} d_pτ}:製品 p の期間 t の期末在庫(整数。残りの需要まで)
        self.inv: dict[tuple[int, int], cp_model.IntVar] = {
            (p, t): m.new_int_var(0, sum(self.demands[p][t + 1 :]), f"I_{p}_{t}") for p, t in keys
        }
        # y[p, t] ∈ {0, 1}:製品 p を期間 t に段取りするなら 1
        self.y: dict[tuple[int, int], cp_model.IntVar] = {
            (p, t): m.new_bool_var(f"y_{p}_{t}") for p, t in keys
        }

    def _setup_limit(self, p: int, t: int) -> int:
        """段取りしたときに作れる量の上限 M_pt = min(C_t − st_p, Σ_{τ>=t} d_pτ)(強い M)。"""
        remaining = sum(self.demands[p][t:])
        return max(0, min(self.capacities[t] - self.setup_times[p], remaining))

    # ===== 制約 =====

    def _add_balance_constraint(self) -> None:
        """在庫の釣り合い:I[p,t−1] + x[p,t] − I[p,t] = d_pt(I[p,−1] = 0)。"""
        for p in self.products:
            for t in self.periods:
                before = self.inv[p, t - 1] if t > 0 else 0
                self.model.add(before + self.x[p, t] - self.inv[p, t] == self.demands[p][t])

    def _add_capacity_constraint(self) -> None:
        """期間ごとの容量:Σ_p (x[p,t] + st_p y[p,t]) <= C_t。"""
        for t in self.periods:
            used = sum(self.x[p, t] + self.setup_times[p] * self.y[p, t] for p in self.products)
            self.model.add(used <= self.capacities[t])

    def _add_setup_constraint(self) -> None:
        """段取りした期間だけ作れる(強い M。M_pt は残りの需要まで):x[p,t] <= M_pt y[p,t]。"""
        for (p, t), x in self.x.items():
            self.model.add(x <= self._setup_limit(p, t) * self.y[p, t])

    def _add_setup_big_m_constraint(self) -> None:
        """段取りした期間だけ作れる(弱い大きな M):x[p,t] <= C_t y[p,t]。"""
        for (p, t), x in self.x.items():
            self.model.add(x <= self.capacities[t] * self.y[p, t])

    # ===== 目的項 =====

    def _add_setup_cost_objective(self) -> Expr:
        """段取りの費用の合計 Σ_pt s_p y[p,t]。"""
        return sum(self.setup_costs[p] * y for (p, _), y in self.y.items())

    def _add_holding_cost_objective(self) -> Expr:
        """在庫の費用の合計 Σ_pt h_p I[p,t]。"""
        return sum(self.holding_costs[p] * i for (p, _), i in self.inv.items())

    # ===== 解の取り出し =====

    def _extract_output(self) -> LotSizingOutput:
        value = self.solver.value

        def table(var: dict[tuple[int, int], cp_model.IntVar]) -> list[list[float]]:
            return [[float(value(var[p, t])) for t in self.periods] for p in self.products]

        return LotSizingOutput(
            production=table(self.x),
            inventory=table(self.inv),
            setups=[[v > 0.5 for v in row] for row in table(self.y)],
        )
