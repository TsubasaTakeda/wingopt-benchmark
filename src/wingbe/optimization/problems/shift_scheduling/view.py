"""シフト計画問題の見せ方。指標(人件費・△の日の出勤・勤務日数の差・過剰人員)と、メンバーごとのシフト表。
関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.shift_scheduling.dtos import AVOID, REST, ShiftInput, ShiftOutput


class ShiftView(OutputViewBase[ShiftInput, ShiftOutput]):
    def size(self, data: ShiftInput) -> dict[str, int]:
        return {
            "num_members": data.num_members,
            "num_days": data.num_days,
            "num_shift_types": data.num_shifts - 1,
        }

    def metrics(self, data: ShiftInput, output: ShiftOutput) -> dict[str, float]:
        days = [output.work_days(i) for i in range(data.num_members)]
        excess = sum(
            max(0, output.staff(data, r, d) - need)
            for r, row in enumerate(data.requirements)
            for d, need in enumerate(row)
        )
        return {
            "labor_cost": float(
                sum(
                    data.wages[i] * data.shift_hours[s]
                    for i, row in enumerate(output.shift_of)
                    for s in row
                    if 0 <= s < data.num_shifts
                )
            ),
            "avoid_days_worked": float(
                sum(
                    a == AVOID and output.works(i, d)
                    for i, row in enumerate(data.preferences)
                    for d, a in enumerate(row)
                )
            ),
            "workload_spread": float(max(days) - min(days)),
            "overstaffing": float(excess),
        }

    def segments(self, data: ShiftInput, output: ShiftOutput) -> list[Segment]:
        """メンバーを行、出勤した日を幅 1 の棒にする(横軸は日。色はシフト種別)。"""
        return [
            Segment(
                lane=f"メンバー {i}(役職 {data.role_of_member[i]})",
                start=d,
                end=d + 1,
                label=f"{s}",
                group=f"シフト {s}",
            )
            for i, row in enumerate(output.shift_of)
            for d, s in enumerate(row)
            if s > REST
        ]
