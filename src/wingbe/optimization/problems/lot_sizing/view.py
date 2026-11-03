"""ロットサイジングの見せ方。指標(総費用・段取りの回数・容量の平均の使用率)と、製品ごとに段取りした
期間を並べた区間(横軸は期間)。関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.lot_sizing.dtos import LotSizingInput, LotSizingOutput


class LotSizingView(OutputViewBase[LotSizingInput, LotSizingOutput]):
    def size(self, data: LotSizingInput) -> dict[str, int]:
        return {"num_products": data.num_products, "num_periods": data.num_periods}

    def metrics(self, data: LotSizingInput, output: LotSizingOutput) -> dict[str, float]:
        setups = [(p, t) for p, row in enumerate(output.setups) for t, f in enumerate(row) if f]
        setup = sum(data.setup_costs[p] for p, _ in setups)
        holding = sum(data.holding_costs[p] * sum(row) for p, row in enumerate(output.inventory))
        used = sum(map(sum, output.production)) + sum(data.setup_times[p] for p, _ in setups)
        return {
            "total_cost": setup + holding,
            "num_setups": float(len(setups)),
            "capacity_utilization": used / sum(data.capacities),
        }

    def segments(self, data: LotSizingInput, output: LotSizingOutput) -> list[Segment]:
        """製品を行、段取りした期間を幅 1 の棒にする(横軸は期間。ラベルは生産量)。"""
        return [
            Segment(
                lane=f"製品 {p}",
                start=t,
                end=t + 1,
                label=f"{output.production[p][t]:g}",
            )
            for p, row in enumerate(output.setups)
            for t, flag in enumerate(row)
            if flag
        ]
