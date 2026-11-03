"""RCPSP の乱数ローダー。PSPLIB(Kolisch ら 1995)の作り方に倣う。

- 先行関係:作業 j の前の作業を、少し前の作業から 0〜max_predecessors 個選ぶ
  (番号の順が先行関係の順)。
- 使用量:作業ごとに、各資源を確率 resource_factor で 1〜max_demand だけ使う。
- 容量:資源の強さ RS(strength)で、R_k = K_min + RS (K_max − K_min)。
  K_min は作業 1 つの最大の使用量、K_max は先行関係だけで最も早く始めた予定での使用量の山。
  RS が小さいほど資源が足りず難しい。
- 時刻の上限 H:番号の順に、資源の空いている最も早い時刻へ置いていった予定
  (直列の予定の作り方)の終了。
関連:dtos.py、spec.py。
"""

from __future__ import annotations

import random

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.rcpsp.dtos import RcpspInput

# 前の作業を選ぶ範囲(作業 j の前の作業は j − WINDOW〜j − 1 から選ぶ)
WINDOW = 10


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_tasks: int = Field(ge=1)
    num_resources: int = Field(default=4, ge=1)
    max_duration: int = Field(default=10, ge=1)
    max_demand: int = Field(default=10, ge=1)
    # 作業が各資源を使う確率
    resource_factor: float = Field(default=0.5, gt=0, le=1)
    # 資源の強さ RS(0〜1)
    strength: float = Field(default=0.3, ge=0, le=1)
    max_predecessors: int = Field(default=3, ge=0)


class RandomLoader(DataLoaderBase[RandomParams, RcpspInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> RcpspInput:
        rng = random.Random(seed)
        n, r = params.num_tasks, params.num_resources
        durations = [rng.randint(1, params.max_duration) for _ in range(n)]
        demands = [
            [rng.randint(1, params.max_demand) if rng.random() < params.resource_factor else 0
             for _ in range(r)]
            for _ in range(n)
        ]  # fmt: skip
        successors: list[list[int]] = [[] for _ in range(n)]
        for j in range(1, n):
            window = list(range(max(0, j - WINDOW), j))
            count = rng.randint(0, min(params.max_predecessors, len(window)))
            for i in sorted(rng.sample(window, count)):
                successors[i].append(j)
        capacities = _capacities(durations, demands, successors, params.strength)
        horizon = serial_schedule_makespan(durations, demands, capacities, successors)
        return RcpspInput(
            durations=durations,
            demands=demands,
            capacities=capacities,
            successors=successors,
            horizon=horizon,
        )


def _capacities(
    durations: list[int], demands: list[list[int]], successors: list[list[int]], strength: float
) -> list[int]:
    """資源の強さ RS からの容量 R_k = K_min + RS (K_max − K_min)。"""
    earliest = [0] * len(durations)
    for i, row in enumerate(successors):
        for j in row:
            earliest[j] = max(earliest[j], earliest[i] + durations[i])
    end = max(e + p for e, p in zip(earliest, durations, strict=True))
    capacities: list[int] = []
    for k in range(len(demands[0])):
        k_min = max(row[k] for row in demands)
        usage = [0] * end
        for j, start in enumerate(earliest):
            for t in range(start, start + durations[j]):
                usage[t] += demands[j][k]
        capacities.append(max(1, k_min + round(strength * (max(usage) - k_min))))
    return capacities


def serial_schedule_makespan(
    durations: list[int],
    demands: list[list[int]],
    capacities: list[int],
    successors: list[list[int]],
) -> int:
    """番号の順に、先行関係と資源を守る最も早い時刻へ置いた予定の終了。

    必ず実行できる予定なので、その makespan を時刻の上限 H に使う。
    """
    n = len(durations)
    ready = [0] * n
    usage: list[list[int]] = [[0] * len(capacities)]
    end = 0
    for j in range(n):
        t = ready[j]
        while True:
            need = t + durations[j]
            while len(usage) < need:
                usage.append([0] * len(capacities))
            if all(
                usage[tau][k] + demands[j][k] <= capacities[k]
                for tau in range(t, need)
                for k in range(len(capacities))
            ):
                break
            t += 1
        for tau in range(t, t + durations[j]):
            for k, d in enumerate(demands[j]):
                usage[tau][k] += d
        end = max(end, t + durations[j])
        for s in successors[j]:
            ready[s] = max(ready[s], t + durations[j])
    return end
