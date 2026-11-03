"""多次元ナップサック問題の見せ方。指標(価値の合計・選んだ数・最も混んだ資源の使用率)と、資源ごとに
選んだ品物の使用量を積み上げた区間。関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.multi_knapsack.dtos import KnapsackInput, KnapsackOutput


class KnapsackView(OutputViewBase[KnapsackInput, KnapsackOutput]):
    def size(self, data: KnapsackInput) -> dict[str, int]:
        return {"num_items": data.num_items, "num_resources": data.num_resources}

    def metrics(self, data: KnapsackInput, output: KnapsackOutput) -> dict[str, float]:
        usage = [output.used(data, k) / b if b else 0.0 for k, b in enumerate(data.capacities)]
        return {
            "total_value": sum(v for v, c in zip(data.values, output.chosen, strict=True) if c),
            "num_chosen": float(sum(output.chosen)),
            "max_utilization": max(usage),
        }

    def segments(self, data: KnapsackInput, output: KnapsackOutput) -> list[Segment]:
        """資源を行、選んだ品物の使用量を棒にする(横軸は使用量)。"""
        segments: list[Segment] = []
        for k, row in enumerate(data.weights):
            start = 0.0
            for j, w in enumerate(row):
                if output.chosen[j]:
                    lane = f"資源 {k}(容量 {data.capacities[k]:g})"
                    segments.append(Segment(lane=lane, start=start, end=start + w, label=f"{j}"))
                    start += w
        return segments
