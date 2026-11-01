"""施設配置問題の見せ方。指標(総費用・開いた施設の数・容量の使用率)と、施設ごとに輸送量を積み上げた区間。

関連:common/output_view_base.py、dashboard/(ガントチャート)。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.facility_location.dtos import (
    FacilityLocationInput,
    FacilityLocationOutput,
)

# これより小さい輸送量は「運んでいない」とみなす
_ZERO = 1e-9


class FacilityLocationView(OutputViewBase[FacilityLocationInput, FacilityLocationOutput]):
    def size(self, data: FacilityLocationInput) -> dict[str, int]:
        return {"num_facilities": data.num_facilities, "num_customers": data.num_customers}

    def metrics(
        self, data: FacilityLocationInput, output: FacilityLocationOutput
    ) -> dict[str, float]:
        fixed = sum(
            f for f, opened in zip(data.fixed_costs, output.open_facilities, strict=True) if opened
        )
        transport = sum(
            c * x
            for cost_row, ship_row in zip(data.costs, output.shipments, strict=True)
            for c, x in zip(cost_row, ship_row, strict=True)
        )
        opened = [i for i, flag in enumerate(output.open_facilities) if flag]
        open_capacity = sum(data.capacities[i] for i in opened)
        shipped = sum(output.shipped_from(i) for i in opened)
        return {
            "total_cost": fixed + transport,
            "open_facilities": float(len(opened)),
            "capacity_utilization": shipped / open_capacity if open_capacity else 0.0,
        }

    def segments(
        self, data: FacilityLocationInput, output: FacilityLocationOutput
    ) -> list[Segment]:
        """開いた施設を行、顧客への輸送量を棒にする(横軸は輸送量)。"""
        segments: list[Segment] = []
        for i, row in enumerate(output.shipments):
            if not output.open_facilities[i]:
                continue
            start = 0.0
            for j, x in enumerate(row):
                if x > _ZERO:
                    segments.append(
                        Segment(lane=f"施設 {i}", start=start, end=start + x, label=f"顧客 {j}")
                    )
                    start += x
        return segments
