"""施設配置問題の検証。制約(需要・容量・強い結び付け)を確かめ、目的項(開設費・輸送費)を出力から
求め直す。輸送量は連続値なので FEAS_TOL × max(1, |右辺|) の誤差を許す。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6

Data = FacilityLocationInput
Out = FacilityLocationOutput


def _tol(rhs: float) -> float:
    return FEAS_TOL * max(1.0, abs(rhs))


class FacilityLocationValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_demand_constraint(self, data: Data, output: Out) -> list[str]:
        """顧客に届く量の合計は需要量以上。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        return [
            f"顧客 {j} に {output.shipped_to(j):.6g} が届いた(需要量 {d:.6g})"
            for j, d in enumerate(data.demands)
            if output.shipped_to(j) < d - _tol(d)
        ]

    def _check_capacity_constraint(self, data: Data, output: Out) -> list[str]:
        """開いた施設から出す量は容量以下、閉じた施設からは出さない。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        messages = []
        for i, u in enumerate(data.capacities):
            limit = u if output.open_facilities[i] else 0.0
            if output.shipped_from(i) > limit + _tol(u):
                state = "開いた" if output.open_facilities[i] else "閉じた"
                messages.append(f"{state}施設 {i} から {output.shipped_from(i):.6g} を出した")
        return messages

    def _check_strong_linking_constraint(self, data: Data, output: Out) -> list[str]:
        """経路ごとの輸送量は min(容量, 需要量)以下、閉じた施設からは 0。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        return [
            f"施設 {i} → 顧客 {j} の輸送量 {x:.6g} が上限を超える"
            for i, row in enumerate(output.shipments)
            for j, x in enumerate(row)
            if x
            > (data.route_limit(i, j) if output.open_facilities[i] else 0.0)
            + _tol(data.route_limit(i, j))
        ]

    # ===== 目的項 =====

    def _compute_fixed_cost_objective(self, data: Data, output: Out) -> float:
        """開いた施設の開設費の合計 Σ_i f_i y_i。"""
        return sum(
            f for f, opened in zip(data.fixed_costs, output.open_facilities, strict=True) if opened
        )

    def _compute_transport_cost_objective(self, data: Data, output: Out) -> float:
        """輸送費の合計 Σ c_ij x_ij。"""
        return sum(
            c * x
            for cost_row, ship_row in zip(data.costs, output.shipments, strict=True)
            for c, x in zip(cost_row, ship_row, strict=True)
        )


def _shape_problems(data: Data, output: Out) -> list[str]:
    """出力の形が入力と合わない・負の輸送量がある、の説明(どの制約でも先に確かめる)。"""
    if len(output.open_facilities) != data.num_facilities:
        return ["open_facilities の長さが施設の数と違う"]
    if len(output.shipments) != data.num_facilities or any(
        len(row) != data.num_customers for row in output.shipments
    ):
        return ["出力の形が (施設の数, 顧客の数) と違う"]
    return [
        f"施設 {i} → 顧客 {j} の輸送量 {x:.6g} が負"
        for i, row in enumerate(output.shipments)
        for j, x in enumerate(row)
        if x < -FEAS_TOL
    ]
