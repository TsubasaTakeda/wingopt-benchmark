"""生産計画の見せ方。指標(費用の内訳・欠品の割合)と、製品ごとに期間を並べた生産の区間。

関連:common/output_view_base.py、dashboard/(ガントチャート)。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.production_planning.dtos import (
    ProductionInput,
    ProductionOutput,
)

# これより少ない生産量は「作っていない」とみなす(需要に対する割合)
_ZERO = 1e-6


class ProductionView(OutputViewBase[ProductionInput, ProductionOutput]):
    def size(self, data: ProductionInput) -> dict[str, int]:
        return {
            "num_products": data.num_products,
            "num_periods": data.num_periods,
            "num_resources": data.num_resources,
        }

    def metrics(self, data: ProductionInput, output: ProductionOutput) -> dict[str, float]:
        total_demand = sum(sum(row) for row in data.demands)
        total_shortage = sum(sum(row) for row in output.shortage)
        return {
            "shortage_rate": total_shortage / total_demand if total_demand else 0.0,
            "mean_inventory": sum(sum(row) for row in output.inventory)
            / (data.num_products * data.num_periods),
        }

    def segments(self, data: ProductionInput, output: ProductionOutput) -> list[Segment]:
        """製品を行、作った期間を棒にする(横軸は期間。棒の名前は需要に対する生産の割合)。"""
        segments: list[Segment] = []
        for p, row in enumerate(output.production):
            for t, x in enumerate(row):
                demand = data.demands[p][t]
                if x > _ZERO * max(1.0, demand):
                    ratio = x / demand if demand else 0.0
                    segments.append(
                        Segment(lane=f"製品 {p}", start=t, end=t + 1, label=f"{ratio:.1f}")
                    )
        return segments
