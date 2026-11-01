"""箱詰め問題の検証。制約(全品物を 1 つの箱へ・容量)と目的項(箱の数・最大の積載量)を出力から求める。

関連:dtos.py、common/validator_base.py。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput

Data = BinPackingInput
Out = BinPackingOutput


class BinPackingValidator(ValidatorBase[Data, Out]):
    def _checkers(self) -> Mapping[str, Callable[[Data, Out], list[str]]]:
        return {"item_is_assigned": item_is_assigned, "capacity": capacity}

    def _terms(self) -> Mapping[str, Callable[[Data, Out], float]]:
        return {"num_bins": num_bins, "max_load": max_load}


def item_is_assigned(data: Data, output: Out) -> list[str]:
    if len(output.bin_of_item) != data.num_items:
        return [f"出力の品物の数 {len(output.bin_of_item)} が入力 {data.num_items} と違う"]
    return [
        f"品物 {i} の箱 {b} が範囲外(0〜{data.max_bins - 1})"
        for i, b in enumerate(output.bin_of_item)
        if not 0 <= b < data.max_bins
    ]


def capacity(data: Data, output: Out) -> list[str]:
    return [
        f"箱 {b} の積載量 {load} が容量 {data.capacity} を超える"
        for b, load in sorted(output.loads(data).items())
        if load > data.capacity
    ]


def num_bins(data: Data, output: Out) -> float:
    return float(len(output.loads(data)))


def max_load(data: Data, output: Out) -> float:
    return float(max(output.loads(data).values(), default=0))
