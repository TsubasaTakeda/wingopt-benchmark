"""グラフ彩色問題の入力 ColoringInput と出力 ColoringOutput。

頂点 v に色 0〜max_colors−1 のどれかを塗り、辺 (u, v) の両端は違う色にする。使う色の数を最小にする。
出力は頂点ごとの色と、色の数(どの頂点の色もこれ未満)。関連:validator.py、formulations/。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class ColoringInput(BaseModel):
    num_vertices: int = Field(ge=1)
    # edges[e] = (u, v):頂点 u と v を結ぶ辺(u < v。重複なし)
    edges: list[tuple[int, int]]
    # 使ってよい色の数(定式化の色の添字の範囲)。貪欲法で塗れた色の数を使う
    max_colors: int = Field(ge=1)

    @model_validator(mode="after")
    def _edges_in_range(self) -> ColoringInput:
        if any(not 0 <= u < v < self.num_vertices for u, v in self.edges):
            raise ValueError("辺は 0 <= u < v < num_vertices にする")
        if len(set(self.edges)) != len(self.edges):
            raise ValueError("辺が重複している")
        return self


class ColoringOutput(BaseModel):
    # color_of_vertex[v]:頂点 v の色(塗っていなければ -1)
    color_of_vertex: list[int]
    # 使う色の数(どの頂点の色も 0〜num_colors−1)
    num_colors: int
