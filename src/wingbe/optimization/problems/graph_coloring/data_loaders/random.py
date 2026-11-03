"""グラフ彩色問題の乱数ローダー。
Erdős–Rényi のグラフ G(n, p)(頂点の組ごとに確率 density で辺を張る)。

使ってよい色の数 max_colors は、次数の大きい順に貪欲に塗ったときの色の数(必ず塗れる上限)。
DIMACS の乱数グラフ(DSJC など)と同じ作り方。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.graph_coloring.dtos import ColoringInput


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_vertices: int = Field(ge=2)
    # 頂点の組ごとに辺を張る確率
    density: float = Field(default=0.3, gt=0, le=1)


class RandomLoader(DataLoaderBase[RandomParams, ColoringInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> ColoringInput:
        rng = random.Random(seed)
        n = params.num_vertices
        edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < params.density]
        return ColoringInput(num_vertices=n, edges=edges, max_colors=greedy_colors(n, edges))


def greedy_colors(n: int, edges: list[tuple[int, int]]) -> int:
    """次数の大きい順に、隣と違う最小の色を塗ったときの色の数。"""
    neighbors: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    color: dict[int, int] = {}
    for v in sorted(range(n), key=lambda v: -len(neighbors[v])):
        used = {color[u] for u in neighbors[v] if u in color}
        color[v] = next(c for c in range(n) if c not in used)
    return max(color.values()) + 1
