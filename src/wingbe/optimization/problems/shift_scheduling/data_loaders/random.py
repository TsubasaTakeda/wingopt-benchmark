"""シフト計画問題の乱数ローダー。全てのハード制約を満たす基準のシフト表を先に作り、必要人数を決める。

基準のシフト表(確定済みのシフト s^0 にも使う)は、日ごとにメンバーを乱数の順に見て、出勤不可・
連勤上限・NG ペア・禁止する並び・勤務日数の上限に触れない限り出勤させる。必要人数は、基準の出勤者数
の tightness 倍(切り捨て)。tightness = 1 なら基準と同じ人数が要る(最もきつい)。どの制約を
有効にしても基準の表が実行可能解になる。データは全て整数。関連:dtos.py、spec.py。
"""

from __future__ import annotations

import itertools
import math
import random

from pydantic import BaseModel, ConfigDict, Field, model_validator

from wingbe.optimization.common.data_loader_base import DataLoaderBase
from wingbe.optimization.problems.shift_scheduling.dtos import (
    AVOID,
    OK,
    REST,
    UNAVAILABLE,
    ShiftInput,
)


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    num_members: int = Field(ge=2)
    num_days: int = Field(ge=2)
    num_roles: int = Field(default=2, ge=1)
    # 休みを除くシフト種別の数(早番・遅番など。番号が大きいほど遅い時間帯)
    num_shift_types: int = Field(default=2, ge=1)
    # 必要人数 ÷ 基準のシフト表の出勤者数(1 に近いほどきつい)
    tightness: float = Field(default=0.9, gt=0, le=1)
    # 希望が△・×になる割合
    avoid_rate: float = Field(default=0.15, ge=0, le=1)
    unavailable_rate: float = Field(default=0.1, ge=0, le=1)
    # メンバーの組のうち NG ペア・推奨ペアにする割合(制約密度)
    forbidden_pair_rate: float = Field(default=0.05, ge=0, le=1)
    preferred_pair_rate: float = Field(default=0.05, ge=0, le=1)
    # 連勤上限 M と最低休日数 L(L を省くと日数の 1/4)
    max_consecutive_work: int = Field(default=5, ge=1)
    min_rest_days: int | None = Field(default=None, ge=0)
    # パート(勤務日数の上限が日数の半分)の割合
    part_time_rate: float = Field(default=0.3, ge=0, le=1)
    # 確定済みのシフトに固定するマスの割合
    locked_rate: float = Field(default=0.1, ge=0, le=1)

    @model_validator(mode="after")
    def _fits(self) -> RandomParams:
        if self.num_members < self.num_roles:
            raise ValueError("メンバーの数は役職の数以上にする")
        if self.min_rest_days is not None and self.min_rest_days > self.num_days:
            raise ValueError("最低休日数は日数以下にする")
        return self


class RandomLoader(DataLoaderBase[RandomParams, ShiftInput]):
    params_model = RandomParams

    def _load(self, params: RandomParams, seed: int) -> ShiftInput:
        rng = random.Random(seed)
        n, days, shifts = params.num_members, params.num_days, params.num_shift_types + 1
        rest_days = params.min_rest_days if params.min_rest_days is not None else days // 4
        roles = [i % params.num_roles for i in range(n)]
        rng.shuffle(roles)
        # 役職 0 をリーダーとし、時給を高くする
        wages = [rng.randint(14, 20) if r == 0 else rng.randint(10, 15) for r in roles]
        preferences = [[_preference(rng, params) for _ in range(days)] for _ in range(n)]
        pairs = list(itertools.combinations(range(n), 2))
        rng.shuffle(pairs)
        num_forbidden = round(params.forbidden_pair_rate * len(pairs))
        num_preferred = round(params.preferred_pair_rate * len(pairs))
        forbidden = sorted(pairs[:num_forbidden])
        preferred = sorted(pairs[num_forbidden : num_forbidden + num_preferred])
        # 遅い時間帯のシフトの翌日に、それより早いシフトをしない(勤務間インターバル)
        transitions = [(s, t) for s in range(1, shifts) for t in range(1, s)]
        caps = [
            min(days - rest_days, days // 2 if rng.random() < params.part_time_rate else days)
            for _ in range(n)
        ]
        baseline = _baseline(rng, params, preferences, forbidden, transitions, caps)
        staff = [
            [sum(baseline[i][d] > REST for i in range(n) if roles[i] == r) for d in range(days)]
            for r in range(params.num_roles)
        ]
        totals = [sum(s > REST for s in row) for row in baseline]
        locked = [
            (i, d) for i in range(n) for d in range(days) if rng.random() < params.locked_rate
        ]
        return ShiftInput(
            role_of_member=roles,
            wages=wages,
            preferences=preferences,
            shift_hours=[0] + [rng.randint(6, 9) for _ in range(shifts - 1)],
            requirements=[[math.floor(params.tightness * c) for c in row] for row in staff],
            forbidden_pairs=forbidden,
            preferred_pairs=preferred,
            max_consecutive_work=params.max_consecutive_work,
            min_rest_days=rest_days,
            forbidden_transitions=transitions,
            min_work_days=[t // 2 for t in totals],
            max_work_days=caps,
            baseline=baseline,
            locked_cells=locked,
            fairness_shifts=[shifts - 1],
        )


def _preference(rng: random.Random, params: RandomParams) -> int:
    u = rng.random()
    if u < params.unavailable_rate:
        return UNAVAILABLE
    return AVOID if u < params.unavailable_rate + params.avoid_rate else OK


def _baseline(
    rng: random.Random,
    params: RandomParams,
    preferences: list[list[int]],
    forbidden: list[tuple[int, int]],
    transitions: list[tuple[int, int]],
    caps: list[int],
) -> list[list[int]]:
    """全てのハード制約を満たすシフト表。勤務日数が上限に向けて均等に増えるよう、残りの日数で割った確率で出勤させる。"""
    n, days, shifts = params.num_members, params.num_days, params.num_shift_types + 1
    partners = {i: set() for i in range(n)}
    for i, j in forbidden:
        partners[i].add(j)
        partners[j].add(i)
    banned = set(transitions)
    table = [[REST] * days for _ in range(n)]
    streak, total = [0] * n, [0] * n
    for d in range(days):
        working: set[int] = set()
        for i in rng.sample(range(n), n):
            prev = table[i][d - 1] if d > 0 else REST
            choices = [s for s in range(1, shifts) if (prev, s) not in banned]
            can_work = (
                preferences[i][d] != UNAVAILABLE
                and streak[i] < params.max_consecutive_work
                and total[i] < caps[i]
                and not partners[i] & working
                and choices
            )
            if can_work and rng.random() < (caps[i] - total[i]) / (days - d):
                table[i][d] = rng.choice(choices)
                working.add(i)
                streak[i] += 1
                total[i] += 1
            else:
                streak[i] = 0
    return table
