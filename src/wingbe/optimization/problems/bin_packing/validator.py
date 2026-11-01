"""箱詰め問題の検証。制約(全品物を 1 つの箱へ・容量)を確かめ、目的項(箱の数・最大の積載量)を
出力から求め直す。名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。
関連:dtos.py、common/validator_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class BinPackingValidator(ValidatorBase[BinPackingInput, BinPackingOutput]):
    # ===== 制約 =====

    def _check_item_is_assigned_constraint(
        self, data: BinPackingInput, output: BinPackingOutput
    ) -> list[str]:
        """どの品物も、範囲内の箱にちょうど 1 つ入っている。"""
        if len(output.bin_of_item) != data.num_items:
            return [f"出力の品物の数 {len(output.bin_of_item)} が入力 {data.num_items} と違う"]
        return [
            f"品物 {i} の箱 {b} が範囲外(0〜{data.max_bins - 1})"
            for i, b in enumerate(output.bin_of_item)
            if not 0 <= b < data.max_bins
        ]

    def _check_capacity_constraint(
        self, data: BinPackingInput, output: BinPackingOutput
    ) -> list[str]:
        """どの箱も、積載量が容量以下。"""
        return [
            f"箱 {b} の積載量 {load} が容量 {data.capacity} を超える"
            for b, load in sorted(output.loads(data).items())
            if load > data.capacity
        ]

    # ===== 目的項 =====

    def _compute_num_bins_objective(self, data: BinPackingInput, output: BinPackingOutput) -> float:
        """使った箱の数。"""
        return float(len(output.loads(data)))

    def _compute_max_load_objective(self, data: BinPackingInput, output: BinPackingOutput) -> float:
        """最も重い箱の積載量。"""
        return float(max(output.loads(data).values(), default=0))
