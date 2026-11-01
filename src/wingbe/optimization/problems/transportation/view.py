"""輸送問題の見せ方。指標(輸送費・使った経路の数・供給の使用率)と、工場ごとに輸送量を積み上げた区間。

関連:common/output_view_base.py、dashboard/(ガントチャート)。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.transportation.dtos import (
    TransportationInput,
    TransportationOutput,
)

# これより小さい輸送量は「運んでいない」とみなす
_ZERO = 1e-9


class TransportationView(OutputViewBase[TransportationInput, TransportationOutput]):
    def size(self, data: TransportationInput) -> dict[str, int]:
        return {
            "num_sources": data.num_sources,
            "num_sinks": data.num_sinks,
            "num_routes": data.num_sources * data.num_sinks,
        }

    def metrics(self, data: TransportationInput, output: TransportationOutput) -> dict[str, float]:
        cost = sum(
            c * x
            for cost_row, ship_row in zip(data.costs, output.shipments, strict=True)
            for c, x in zip(cost_row, ship_row, strict=True)
        )
        used = sum(1 for row in output.shipments for x in row if x > _ZERO)
        shipped = sum(sum(row) for row in output.shipments)
        return {
            "transport_cost": cost,
            "used_routes": float(used),
            "supply_utilization": shipped / sum(data.supplies),
        }

    def segments(self, data: TransportationInput, output: TransportationOutput) -> list[Segment]:
        """工場を行、店への輸送量を棒にする(横軸は輸送量)。"""
        segments: list[Segment] = []
        for i, row in enumerate(output.shipments):
            start = 0.0
            for j, x in enumerate(row):
                if x > _ZERO:
                    segments.append(
                        Segment(lane=f"工場 {i}", start=start, end=start + x, label=f"店 {j}")
                    )
                    start += x
        return segments
