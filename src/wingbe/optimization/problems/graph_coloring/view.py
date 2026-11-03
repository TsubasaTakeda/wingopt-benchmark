"""グラフ彩色問題の見せ方。指標(色の数・実際に使った色の数・両端が同じ色の辺の数)と、色ごとの頂点。
関連:common/output_view_base.py。
"""

from __future__ import annotations

from wingbe.optimization.common.output_view_base import OutputViewBase, Segment
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput, ColoringOutput


class ColoringView(OutputViewBase[ColoringInput, ColoringOutput]):
    def size(self, data: ColoringInput) -> dict[str, int]:
        return {"num_vertices": data.num_vertices, "num_edges": len(data.edges)}

    def metrics(self, data: ColoringInput, output: ColoringOutput) -> dict[str, float]:
        colors = output.color_of_vertex
        conflicts = sum(1 for u, v in data.edges if colors[u] == colors[v])
        return {
            "num_colors": float(output.num_colors),
            "num_used_colors": float(len(set(colors) - {-1})),
            "num_conflicts": float(conflicts),
        }

    def segments(self, data: ColoringInput, output: ColoringOutput) -> list[Segment]:
        """色を行、その色の頂点を幅 1 の棒にする(横軸は色の中での順番)。"""
        segments: list[Segment] = []
        count: dict[int, int] = {}
        for v, c in enumerate(output.color_of_vertex):
            if c < 0:
                continue
            k = count.get(c, 0)
            count[c] = k + 1
            segments.append(Segment(lane=f"色 {c}", start=k, end=k + 1, label=f"{v}"))
        return segments
