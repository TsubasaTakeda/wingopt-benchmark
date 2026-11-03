"""多次元ナップサック問題の検証。制約(資源の容量)を確かめ、目的項(選んだ品物の価値)を出力から
求め直す。データは整数だが、FEAS_TOL × max(1, |右辺|) の誤差を許す。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6

Data = KnapsackInput
Out = KnapsackOutput


class KnapsackValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_capacity_constraint(self, data: Data, output: Out) -> list[str]:
        """資源ごとに、選んだ品物の使用量の合計は容量以下。"""
        if len(output.chosen) != data.num_items:
            return ["chosen の長さが品物の数と違う"]
        return [
            f"資源 {k} の使用量 {output.used(data, k):.6g} が容量 {b:.6g} を超える"
            for k, b in enumerate(data.capacities)
            if output.used(data, k) > b + FEAS_TOL * max(1.0, abs(b))
        ]

    # ===== 目的項 =====

    def _compute_total_value_objective(self, data: Data, output: Out) -> float:
        """選んだ品物の価値の合計 Σ_j v_j x_j(最大化したいので、目的では負の重みで使う)。"""
        return sum(v for v, c in zip(data.values, output.chosen, strict=True) if c)
