"""生産計画の検証。制約(在庫の釣り合い・資源の容量・量が非負)を確かめ、目的項(生産費・在庫費・
欠品費)を出力から求め直す。連続値なので FEAS_TOL × max(1, |右辺|) の誤差を許す。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.production_planning.dtos import (
    ProductionInput,
    ProductionOutput,
)

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6

Data = ProductionInput
Out = ProductionOutput


def _tol(rhs: float) -> float:
    return FEAS_TOL * max(1.0, abs(rhs))


class ProductionValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_balance_constraint(self, data: Data, output: Out) -> list[str]:
        """前期の在庫 + 生産 + 欠品 − 今期の在庫 = 需要(期間 0 の前の在庫は 0)。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        messages = []
        for p in range(data.num_products):
            for t in range(data.num_periods):
                before = output.inventory[p][t - 1] if t > 0 else 0.0
                supplied = (
                    before + output.production[p][t] + output.shortage[p][t]
                    - output.inventory[p][t]
                )  # fmt: skip
                demand = data.demands[p][t]
                if abs(supplied - demand) > _tol(demand):
                    messages.append(f"製品 {p} の期間 {t}:供給 {supplied:.6g} ≠ 需要 {demand:.6g}")
        return messages

    def _check_capacity_constraint(self, data: Data, output: Out) -> list[str]:
        """資源ごと・期間ごとの使用量は容量以下。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        messages = []
        for r, row in enumerate(data.usage):
            for t in range(data.num_periods):
                used = sum(a * output.production[p][t] for p, a in enumerate(row))
                cap = data.capacities[r][t]
                if used > cap + _tol(cap):
                    messages.append(
                        f"資源 {r} の期間 {t}:使用量 {used:.6g} が容量 {cap:.6g} を超える"
                    )
        return messages

    # ===== 目的項 =====

    def _compute_production_cost_objective(self, data: Data, output: Out) -> float:
        """生産費の合計 Σ_pt c_p x[p,t]。"""
        return sum(
            c * sum(row) for c, row in zip(data.production_costs, output.production, strict=True)
        )

    def _compute_holding_cost_objective(self, data: Data, output: Out) -> float:
        """在庫費の合計 Σ_pt h_p s[p,t]。"""
        return sum(
            h * sum(row) for h, row in zip(data.holding_costs, output.inventory, strict=True)
        )

    def _compute_shortage_cost_objective(self, data: Data, output: Out) -> float:
        """欠品費の合計 Σ_pt b_p u[p,t]。"""
        return sum(
            b * sum(row) for b, row in zip(data.shortage_costs, output.shortage, strict=True)
        )


def _shape_problems(data: Data, output: Out) -> list[str]:
    """出力の形が入力と合わない・負の量がある、の説明(どの制約でも先に確かめる)。"""
    shape = (data.num_products, data.num_periods)
    for name in ("production", "inventory", "shortage"):
        table = getattr(output, name)
        if len(table) != shape[0] or any(len(row) != shape[1] for row in table):
            return [f"{name} の形が (製品の数, 期間の数) と違う"]
    return [
        f"{name}[{p}][{t}] = {v:.6g} が負"
        for name in ("production", "inventory", "shortage")
        for p, row in enumerate(getattr(output, name))
        for t, v in enumerate(row)
        if v < -FEAS_TOL * max(1.0, abs(data.demands[p][t]))
    ]
