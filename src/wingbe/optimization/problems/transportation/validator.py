"""輸送問題の検証。制約(供給量・需要量・輸送量が非負)を確かめ、目的項(輸送費)を出力から求め直す。

輸送量は連続値なので、比べるときは FEAS_TOL × max(1, |右辺|) の誤差を許す。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6


def _tol(rhs: float) -> float:
    return FEAS_TOL * max(1.0, abs(rhs))


class TransportationValidator(ValidatorBase[TransportationInput, TransportationOutput]):
    # ===== 制約 =====

    def _check_supply_constraint(
        self, data: TransportationInput, output: TransportationOutput
    ) -> list[str]:
        """工場から出す量の合計は、その工場の供給量以下。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        return [
            f"工場 {i} から {output.shipped_from(i):.6g} を出した(供給量 {s:.6g})"
            for i, s in enumerate(data.supplies)
            if output.shipped_from(i) > s + _tol(s)
        ]

    def _check_demand_constraint(
        self, data: TransportationInput, output: TransportationOutput
    ) -> list[str]:
        """店に届く量の合計は、その店の需要量以上。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        return [
            f"店 {j} に {output.shipped_to(j):.6g} が届いた(需要量 {d:.6g})"
            for j, d in enumerate(data.demands)
            if output.shipped_to(j) < d - _tol(d)
        ]

    # ===== 目的項 =====

    def _compute_transport_cost_objective(
        self, data: TransportationInput, output: TransportationOutput
    ) -> float:
        """輸送費の合計 Σ c_ij x_ij。"""
        return sum(
            c * x
            for cost_row, ship_row in zip(data.costs, output.shipments, strict=True)
            for c, x in zip(cost_row, ship_row, strict=True)
        )


def _shape_problems(data: TransportationInput, output: TransportationOutput) -> list[str]:
    """出力の形が入力と合わない・負の輸送量がある、の説明(どの制約でも先に確かめる)。"""
    if len(output.shipments) != data.num_sources or any(
        len(row) != data.num_sinks for row in output.shipments
    ):
        return ["出力の形が (工場の数, 店の数) と違う"]
    return [
        f"工場 {i} → 店 {j} の輸送量 {x:.6g} が負"
        for i, row in enumerate(output.shipments)
        for j, x in enumerate(row)
        if x < -FEAS_TOL
    ]
