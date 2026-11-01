"""箱詰め問題の見せ方。指標(箱の数・最大の積載量・充填率)と、箱ごとに品物を積み上げた区間。

関連:common/output_view_base.py、dashboard/(ガントチャート)。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.bin_packing.dtos import BinPackingInput, BinPackingOutput


class BinPackingView(OutputViewBase[BinPackingInput, BinPackingOutput]):
    def size(self, data: BinPackingInput) -> dict[str, int]:
        return {"num_items": data.num_items, "max_bins": data.max_bins}

    def metrics(self, data: BinPackingInput, output: BinPackingOutput) -> dict[str, float]:
        loads = output.loads(data)
        used = len(loads)
        return {
            "num_bins": float(used),
            "max_load": float(max(loads.values(), default=0)),
            "fill_rate": sum(loads.values()) / (used * data.capacity) if used else 0.0,
        }

    def segments(self, data: BinPackingInput, output: BinPackingOutput) -> list[Segment]:
        """箱を行、品物を棒にする(横軸は積載量)。"""
        tops: dict[int, int] = {}
        segments: list[Segment] = []
        for item, b in enumerate(output.bin_of_item):
            if b < 0:
                continue
            start = tops.get(b, 0)
            tops[b] = start + data.sizes[item]
            segments.append(Segment(lane=f"箱 {b}", start=start, end=tops[b], label=f"品物 {item}"))
        return segments
