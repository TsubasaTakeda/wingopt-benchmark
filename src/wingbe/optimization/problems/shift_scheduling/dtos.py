"""シフト計画問題の入力 ShiftInput と出力 ShiftOutput。

メンバー i を、日 d ごとにシフト種別 s(0 は休み)のちょうど 1 つに割り当てる。データは全て整数
(CP-SAT でも同じ問題を解けるように)。出力は割当と、最大・最小を表す補助変数の値(公平性・
過剰人員。暫定解では実際の値より緩いことがあるので、目的項はこの値を読み、Validator が実際の値を
挟むか確かめる)。関連:validator.py、formulations/、docs/problems/shift_scheduling.md。
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

# 希望 a(i,d) の値:○(出勤可)・△(できれば避けたい)・×(出勤不可)
OK, AVOID, UNAVAILABLE = 0, 1, 2
# 休みのシフト種別 s0
REST = 0


class ShiftInput(BaseModel):
    # role_of_member[i]:メンバー i の役職 role(i) ∈ {0, …, num_roles−1}
    role_of_member: list[int] = Field(min_length=1)
    # wages[i]:メンバー i の時給 wage(i)(整数)
    wages: list[int]
    # preferences[i][d]:メンバー i の日 d の希望 a(i,d)(OK・AVOID・UNAVAILABLE)
    preferences: list[list[int]]
    # shift_hours[s]:シフト種別 s の勤務時間 dur(s)(shift_hours[0] = 0 は休み)
    shift_hours: list[int] = Field(min_length=2)
    # requirements[r][d]:役職 r の日 d の必要人数 req(r,d)
    requirements: list[list[int]]
    # forbidden_pairs[k] = (i, i'):同じ日に出勤させない組(NG ペア。i < i')
    forbidden_pairs: list[tuple[int, int]] = Field(default_factory=list)
    # preferred_pairs[k] = (i, i'):同じ日に出勤させたい組(推奨ペア。i < i')
    preferred_pairs: list[tuple[int, int]] = Field(default_factory=list)
    # 連続勤務日数の上限 M
    max_consecutive_work: int = Field(ge=1)
    # 月内の最低休日数 L
    min_rest_days: int = Field(ge=0)
    # forbidden_transitions[k] = (s, s'):日 d に s、日 d+1 に s' をする並びを禁止(休みは含まない)
    forbidden_transitions: list[tuple[int, int]] = Field(default_factory=list)
    # min_work_days[i]・max_work_days[i]:メンバー i の月間の勤務日数の下限 W^min_i・上限 W^max_i
    min_work_days: list[int]
    max_work_days: list[int]
    # baseline[i][d]:確定済み(リプラン前)のシフト種別 s^0(i,d)
    baseline: list[list[int]]
    # locked_cells[k] = (i, d):確定済みのシフトに固定するマス
    locked_cells: list[tuple[int, int]] = Field(default_factory=list)
    # 公平性(fairness_shift_type)で回数を揃えるシフト種別(例:遅番・夜勤)
    fairness_shifts: list[int] = Field(min_length=1)

    @model_validator(mode="after")
    def _shapes(self) -> ShiftInput:
        n, days, shifts = self.num_members, self.num_days, self.num_shifts
        if len(self.wages) != n or len(self.min_work_days) != n or len(self.max_work_days) != n:
            raise ValueError("wages・min_work_days・max_work_days の長さはメンバーの数にする")
        for name in ("preferences", "baseline"):
            table = getattr(self, name)
            if len(table) != n or any(len(row) != days for row in table):
                raise ValueError(f"{name} の形は (メンバーの数, 日数) にする")
        if any(len(row) != days for row in self.requirements):
            raise ValueError("requirements の形は (役職の数, 日数) にする")
        if any(not 0 <= r < self.num_roles for r in self.role_of_member):
            raise ValueError("role_of_member は 0 <= r < 役職の数 にする")
        if self.shift_hours[REST] != 0:
            raise ValueError("shift_hours[0](休み)は 0 にする")
        for i, j in self.forbidden_pairs + self.preferred_pairs:
            if not 0 <= i < j < n:
                raise ValueError("ペアは 0 <= i < i' < メンバーの数 にする")
        for s, t in self.forbidden_transitions:
            if not (0 < s < shifts and 0 < t < shifts):
                raise ValueError("禁止する並びは休み以外のシフト種別にする")
        if any(not 0 < s < shifts for s in self.fairness_shifts):
            raise ValueError("fairness_shifts は休み以外のシフト種別にする")
        if any(not 0 <= s < shifts for row in self.baseline for s in row):
            raise ValueError("baseline のシフト種別が範囲外")
        if any(not (0 <= i < n and 0 <= d < days) for i, d in self.locked_cells):
            raise ValueError("locked_cells のマスが範囲外")
        return self

    @property
    def num_members(self) -> int:
        return len(self.role_of_member)

    @property
    def num_days(self) -> int:
        return len(self.preferences[0])

    @property
    def num_roles(self) -> int:
        return len(self.requirements)

    @property
    def num_shifts(self) -> int:
        """シフト種別の数(休みを含む)。"""
        return len(self.shift_hours)

    def members_of_role(self, r: int) -> list[int]:
        return [i for i, role in enumerate(self.role_of_member) if role == r]

    def windows(self) -> list[range]:
        """連勤上限の窓 [d, d+M](M+1 日。対象期間に収まるものだけ)。"""
        width = self.max_consecutive_work + 1
        return [range(d, d + width) for d in range(self.num_days - width + 1)]


class ShiftOutput(BaseModel):
    # shift_of[i][d]:メンバー i の日 d のシフト種別(0 は休み。割り当てていなければ -1)
    shift_of: list[list[int]]
    # 補助変数 (w^max, w^min) の値(fairness_workload を使ったときだけ)
    workload_range: tuple[int, int] | None = None
    # 補助変数 (w^max, w^min) の値(fairness_shift_type を使ったときだけ)
    shift_type_range: tuple[int, int] | None = None
    # overstaffing[r][d]:補助変数 o_rd の値(overstaffing_penalty を使ったときだけ)
    overstaffing: list[list[int]] | None = None

    def works(self, i: int, d: int) -> bool:
        """メンバー i が日 d に出勤するか(work_id)。"""
        return self.shift_of[i][d] > REST

    def work_days(self, i: int) -> int:
        """メンバー i の勤務日数 Σ_d work_id。"""
        return sum(s > REST for s in self.shift_of[i])

    def staff(self, data: ShiftInput, r: int, d: int) -> int:
        """役職 r の日 d の出勤者数 Σ_{i:role(i)=r} work_id。"""
        return sum(self.works(i, d) for i in data.members_of_role(r))

    def shift_count(self, data: ShiftInput, i: int) -> int:
        """メンバー i が fairness_shifts のシフトをした回数。"""
        return sum(s in data.fairness_shifts for s in self.shift_of[i])
