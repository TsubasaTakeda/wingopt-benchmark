"""配合問題の見せ方。指標(費用・使った原料の数)と、配合の割合を積み上げた 1 本の棒。

関連:common/output_view_base.py、dashboard/(ガントチャート)。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.blending.dtos import BlendingInput, BlendingOutput

# これより小さい割合は「使っていない」とみなす
_ZERO = 1e-9


class BlendingView(OutputViewBase[BlendingInput, BlendingOutput]):
    def size(self, data: BlendingInput) -> dict[str, int]:
        nonzeros = sum(1 for row in data.contents for a in row if a)
        return {
            "num_ingredients": data.num_ingredients,
            "num_nutrients": data.num_nutrients,
            "nonzeros": nonzeros,
        }

    def metrics(self, data: BlendingInput, output: BlendingOutput) -> dict[str, float]:
        return {
            "ingredient_cost": sum(c * x for c, x in zip(data.costs, output.shares, strict=True)),
            "used_ingredients": float(sum(1 for x in output.shares if x > _ZERO)),
        }

    def segments(self, data: BlendingInput, output: BlendingOutput) -> list[Segment]:
        """使った原料を、割合の大きい順に 1 本の棒(横軸は割合)に積み上げる。"""
        used = sorted(((x, i) for i, x in enumerate(output.shares) if x > _ZERO), reverse=True)
        segments, start = [], 0.0
        for x, i in used:
            segments.append(Segment(lane="配合", start=start, end=start + x, label=f"原料 {i}"))
            start += x
        return segments
