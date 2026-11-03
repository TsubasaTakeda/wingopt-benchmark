"""ロットサイジングの検証。制約(在庫の釣り合い・容量・段取り)を確かめ、目的項(段取りの費用・在庫の
費用)を出力から求め直す。量は連続値なので FEAS_TOL × max(1, |右辺|) の誤差を許す。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from collections.abc import Callable

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput, LotSizingOutput

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6

Data = LotSizingInput
Out = LotSizingOutput


def _tol(rhs: float) -> float:
    return FEAS_TOL * max(1.0, abs(rhs))


class LotSizingValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_balance_constraint(self, data: Data, output: Out) -> list[str]:
        """在庫の釣り合い:前の期末在庫 + 生産量 − 期末在庫 = 需要量(欠品は許さない)。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        messages = []
        for p in range(data.num_products):
            for t in range(data.num_periods):
                before = output.inventory[p][t - 1] if t > 0 else 0.0
                flow = before + output.production[p][t] - output.inventory[p][t]
                d = data.demands[p][t]
                if abs(flow - d) > _tol(d):
                    messages.append(f"製品 {p} の期間 {t} の釣り合い {flow:.6g} ≠ 需要量 {d:.6g}")
        return messages

    def _check_capacity_constraint(self, data: Data, output: Out) -> list[str]:
        """期間ごとに、生産量と段取りの時間の合計は容量以下。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        messages = []
        for t, c in enumerate(data.capacities):
            used = sum(
                output.production[p][t] + (data.setup_times[p] if output.setups[p][t] else 0.0)
                for p in range(data.num_products)
            )
            if used > c + _tol(c):
                messages.append(f"期間 {t} に {used:.6g} を使った(容量 {c:.6g})")
        return messages

    def _check_setup_constraint(self, data: Data, output: Out) -> list[str]:
        """段取りした期間だけ、上限 M_pt まで作れる:x[p,t] <= M_pt y[p,t]。"""
        return _setup_problems(data, output, data.setup_limit)

    def _check_setup_big_m_constraint(self, data: Data, output: Out) -> list[str]:
        """段取りした期間だけ、容量 C_t まで作れる:x[p,t] <= C_t y[p,t]。"""
        return _setup_problems(data, output, lambda p, t: data.capacities[t])

    # ===== 目的項 =====

    def _compute_setup_cost_objective(self, data: Data, output: Out) -> float:
        """段取りの費用の合計 Σ_pt s_p y[p,t]。"""
        return sum(
            data.setup_costs[p] for p, row in enumerate(output.setups) for flag in row if flag
        )

    def _compute_holding_cost_objective(self, data: Data, output: Out) -> float:
        """在庫の費用の合計 Σ_pt h_p I[p,t]。"""
        return sum(data.holding_costs[p] * sum(row) for p, row in enumerate(output.inventory))


def _setup_problems(data: Data, output: Out, limit_of: Callable[[int, int], float]) -> list[str]:
    """段取りの制約の違反(limit_of(p, t) が段取りしたときの上限)。"""
    problems = _shape_problems(data, output)
    if problems:
        return problems
    messages = []
    for p in range(data.num_products):
        for t in range(data.num_periods):
            limit = limit_of(p, t) if output.setups[p][t] else 0.0
            if output.production[p][t] > limit + _tol(limit):
                made = output.production[p][t]
                messages.append(
                    f"製品 {p} の期間 {t} の生産量 {made:.6g} が上限 {limit:.6g} を超える"
                )
    return messages


def _shape_problems(data: Data, output: Out) -> list[str]:
    """出力の形が (製品の数, 期間の数) と違う・負の量がある、の説明(どの制約でも先に確かめる)。"""
    shape = (data.num_products, data.num_periods)
    for name in ("production", "inventory", "setups"):
        table = getattr(output, name)
        if len(table) != shape[0] or any(len(row) != shape[1] for row in table):
            return [f"{name} の形が (製品の数, 期間の数) と違う"]
    return [
        f"製品 {p} の期間 {t} の {label} {v:.6g} が負"
        for label, table in (("生産量", output.production), ("在庫", output.inventory))
        for p, row in enumerate(table)
        for t, v in enumerate(row)
        if v < -FEAS_TOL
    ]
