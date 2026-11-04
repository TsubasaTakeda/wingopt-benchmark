"""シフト計画問題の日ごとの割当型の定式化(wingopt)。変数と制約は daily_assignment_pulp.py と同じ。

x は形 (メンバー, 日, シフト種別) の配列で持ち、work[i,d] は x[i, d, 1:] の和(スカラーの式)。制約は
制約グループ名を候補の名前にして足す。線形制約と整数・0-1 変数だけなので wingopt.mip・wingopt.cp・
wingopt.ls のどれでも解ける(wingopt.lp は UNSUPPORTED)。数式は docs/problems/shift_scheduling.md の
「定式化」。関連:modelers/wingopt_optimizer.py。
"""

from __future__ import annotations

from collections.abc import Iterable

import wingopt

from wingbe.optimization.common.modelers.wingopt_optimizer import WingoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.shift_scheduling.dtos import (
    AVOID,
    REST,
    UNAVAILABLE,
    ShiftInput,
    ShiftOutput,
)


class DailyAssignmentWingopt(WingoptOptimizer[ShiftInput, ShiftOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # メンバーの添字 i、日の添字 d、シフト種別の添字 s(0 は休み)、休み以外のシフト種別
        self.members = range(d.num_members)
        self.days = range(d.num_days)
        self.shifts = range(d.num_shifts)
        self.working = range(REST + 1, d.num_shifts)
        # x[i, d, s] ∈ {0, 1}:メンバー i が日 d にシフト種別 s をするなら 1(形 (人, 日, シフト))
        self.x = self.model.add_vars(
            "x", (d.num_members, d.num_days, d.num_shifts), kind="binary", ub=1
        )
        # work[i, d] = Σ_{s≠0} x[i,d,s]:メンバー i が日 d に出勤するなら 1(スカラーの式)
        self.work = {
            (i, t): self.x[i, t, REST + 1 :].sum() for i in self.members for t in self.days
        }
        # 目的項の補助変数(使うときだけ作る):(w^max, w^min) の組と、o[r, d]
        self.workload_range: tuple[Expr, Expr] | None = None
        self.shift_type_range: tuple[Expr, Expr] | None = None
        self.overstaffing: dict[tuple[int, int], Expr] | None = None

    def _add_model_structure(self) -> None:
        """どのメンバーも、どの日も、シフト種別(休みを含む)のちょうど 1 つ:Σ_s x[i,d,s] = 1。"""
        for i in self.members:
            for t in self.days:
                self.model.add_constraint(self.x[i, t, :].sum() == 1, group="one_assignment")

    # ===== 制約 =====

    def _add_coverage_constraint(self) -> None:
        """役職 r の日 d の出勤者数は必要人数以上:Σ_{i:role(i)=r} work[i,d] >= req(r,d)。"""
        for r, row in enumerate(self.data.requirements):
            members = self.data.members_of_role(r)
            for t, need in enumerate(row):
                staff = _total(self.work[i, t] for i in members)
                self.model.add_constraint(staff >= need, group="coverage")

    def _add_unavailable_constraint(self) -> None:
        """希望が×の日は出勤させない:work[i,d] = 0。"""
        for i, row in enumerate(self.data.preferences):
            for t, a in enumerate(row):
                if a == UNAVAILABLE:
                    self.model.add_constraint(self.work[i, t] == 0, group="unavailable")

    def _add_forbidden_pair_constraint(self) -> None:
        """NG ペアは同じ日に出勤させない:work[i,d] + work[i',d] <= 1。"""
        for i, j in self.data.forbidden_pairs:
            for t in self.days:
                both = self.work[i, t] + self.work[j, t] <= 1
                self.model.add_constraint(both, group="forbidden_pair")

    def _add_max_consecutive_work_constraint(self) -> None:
        """連続勤務日数は M 以下:Σ_{d'=d}^{d+M} work[i,d'] <= M。"""
        m = self.data.max_consecutive_work
        for i in self.members:
            for w in self.data.windows():
                worked = self.x[i, w.start : w.stop, REST + 1 :].sum()
                self.model.add_constraint(worked <= m, group="max_consecutive_work")

    def _add_min_rest_days_constraint(self) -> None:
        """休日数は L 以上:Σ_d work[i,d] <= |D| − L。"""
        limit = self.data.num_days - self.data.min_rest_days
        for i in self.members:
            self.model.add_constraint(self._work_days(i) <= limit, group="min_rest_days")

    def _add_rest_interval_constraint(self) -> None:
        """禁止する並びをしない:x[i,d,s] + x[i,d+1,s'] <= 1。"""
        for i in self.members:
            for t in self.days[:-1]:
                for s, u in self.data.forbidden_transitions:
                    pair = self.x[i, t, s] + self.x[i, t + 1, u] <= 1
                    self.model.add_constraint(pair, group="rest_interval")

    def _add_monthly_work_range_constraint(self) -> None:
        """勤務日数は W^min_i 以上・W^max_i 以下:W^min_i <= Σ_d work[i,d] <= W^max_i。"""
        d = self.data
        for i in self.members:
            days = self._work_days(i).between(d.min_work_days[i], d.max_work_days[i])
            self.model.add_constraint(days, group="monthly_work_range")

    def _add_locked_assignment_constraint(self) -> None:
        """固定するマスは確定済みのシフトのまま:x[i,d,s^0(i,d)] = 1。"""
        for i, t in self.data.locked_cells:
            s = self.data.baseline[i][t]
            self.model.add_constraint(self.x[i, t, s] == 1, group="locked_assignment")

    # ===== 目的項 =====

    def _add_labor_cost_objective(self) -> Expr:
        """人件費 Σ_{i,d,s} wage(i) dur(s) x[i,d,s](メンバーごとの、要素ごとの積の総和)。"""
        d = self.data
        return _total(
            (self.x[i, :, :] * ([[d.wages[i] * h for h in d.shift_hours]] * d.num_days)).sum()
            for i in self.members
        )

    def _add_preference_violation_objective(self) -> Expr:
        """△の日に出勤させた回数 Σ_{a(i,d)=△} work[i,d]。"""
        prefs = self.data.preferences
        return _total(w for (i, t), w in self.work.items() if prefs[i][t] == AVOID)

    def _add_fairness_workload_objective(self) -> Expr:
        """勤務日数の最大と最小の差 w^max − w^min(w^max >= Σ_d work[i,d] >= w^min)。"""
        self.workload_range = self._range_of([self._work_days(i) for i in self.members], "workload")
        upper, lower = self.workload_range
        return upper - lower

    def _add_fairness_shift_type_objective(self) -> Expr:
        """対象のシフト種別の回数の最大と最小の差(w^max >= Σ_{d,s∈対象} x[i,d,s] >= w^min)。"""
        targets = self.data.fairness_shifts
        counts = [_total(self.x[i, t, s] for t in self.days for s in targets) for i in self.members]
        self.shift_type_range = self._range_of(counts, "shift_type")
        upper, lower = self.shift_type_range
        return upper - lower

    def _add_pattern_penalty_objective(self) -> Expr:
        """単発勤務 ℓ と単発休み h の回数 Σ_{i,d} (ℓ[i,d] + h[i,d])(初日・最終日を除く)。"""
        n, inner = self.data.num_members, max(0, self.data.num_days - 2)
        # ℓ[i, d−1] ∈ {0, 1}:日 d だけ出勤(前後が休み)なら 1(形 (メンバー, 日数 − 2))
        single = self.model.add_vars("single_work", (n, max(1, inner)), kind="binary", ub=1)
        # h[i, d−1] ∈ {0, 1}:日 d だけ休み(前後が出勤)なら 1(形 (メンバー, 日数 − 2))
        rest = self.model.add_vars("single_rest", (n, max(1, inner)), kind="binary", ub=1)
        group, terms = "pattern_penalty", []
        for i in self.members:
            for t in self.days[1:-1]:
                before, today, after = self.work[i, t - 1], self.work[i, t], self.work[i, t + 1]
                ell, h = single[i, t - 1], rest[i, t - 1]
                self.model.add_constraint(ell >= today - before - after, group=group)
                self.model.add_constraint(ell <= today, group=group)
                self.model.add_constraint(ell <= 1 - before, group=group)
                self.model.add_constraint(ell <= 1 - after, group=group)
                self.model.add_constraint(h >= before + after - today - 1, group=group)
                self.model.add_constraint(h <= 1 - today, group=group)
                self.model.add_constraint(h <= before, group=group)
                self.model.add_constraint(h <= after, group=group)
                terms += [ell, h]
        return _total(terms)

    def _add_preferred_pair_objective(self) -> Expr:
        """推奨ペアの片方だけが出勤した日の数 Σ g[k,d](g = |work[i,d] − work[i',d]|)。"""
        pairs = self.data.preferred_pairs
        # g[k, d] ∈ {0, 1}:推奨ペア k の片方だけが日 d に出勤するなら 1(形 (ペアの数, 日数))
        apart = self.model.add_vars(
            "apart", (max(1, len(pairs)), self.data.num_days), kind="binary", ub=1
        )
        group, terms = "preferred_pair", []
        for k, (i, j) in enumerate(pairs):
            for t in self.days:
                a, b, g = self.work[i, t], self.work[j, t], apart[k, t]
                self.model.add_constraint(g >= a - b, group=group)
                self.model.add_constraint(g >= b - a, group=group)
                self.model.add_constraint(g <= a + b, group=group)
                self.model.add_constraint(g <= 2 - a - b, group=group)
                terms.append(g)
        return _total(terms)

    def _add_overstaffing_penalty_objective(self) -> Expr:
        """過剰人員の合計 Σ_{r,d} o[r,d](o[r,d] >= Σ_{role(i)=r} work[i,d] − req(r,d))。"""
        self.overstaffing = {}
        for r, row in enumerate(self.data.requirements):
            members = self.data.members_of_role(r)
            for t, need in enumerate(row):
                # o[r, d] ∈ {0, …, 役職 r の人数}:役職 r の日 d の過剰人員(整数)
                o = self.model.add_var(f"over[{r},{t}]", kind="integer", lb=0, ub=len(members))
                staff = _total(self.work[i, t] for i in members)
                self.model.add_constraint(o >= staff - need, group="overstaffing_penalty")
                self.overstaffing[r, t] = o
        return _total(self.overstaffing.values())

    def _add_schedule_deviation_objective(self) -> Expr:
        """固定しないマスで確定済みのシフトと違う割当の数 Σ (1 − x[i,d,s^0(i,d)])。"""
        locked, base = set(self.data.locked_cells), self.data.baseline
        return _total(
            1 - self.x[i, t, base[i][t]]
            for i in self.members
            for t in self.days
            if (i, t) not in locked
        )

    def _work_days(self, i: int) -> Expr:
        """メンバー i の勤務日数 Σ_d work[i,d]。"""
        return self.x[i, :, REST + 1 :].sum()

    def _range_of(self, counts: list[Expr], name: str) -> tuple[Expr, Expr]:
        """回数の最大・最小を挟む補助変数 (w^max, w^min):w^max >= counts[i] >= w^min。"""
        n = self.data.num_days
        # w^max, w^min ∈ {0, …, |D|}:回数の最大以上・最小以下(整数)
        upper = self.model.add_var(f"{name}_max", kind="integer", lb=0, ub=n)
        lower = self.model.add_var(f"{name}_min", kind="integer", lb=0, ub=n)
        for count in counts:
            self.model.add_constraint(upper >= count, group=f"{name}_range")
            self.model.add_constraint(lower <= count, group=f"{name}_range")
        return upper, lower

    # ===== 解の取り出し =====

    def _extract_output(self) -> ShiftOutput:
        # x の値は行優先:x[i, d, s] は (i * 日数 + d) * シフト種別の数 + s 番目
        x, nd, ns = self.evaluate_array(self.x), self.data.num_days, self.data.num_shifts

        def value(e: Expr) -> int:
            return round(self._value_of(e))

        def shift_of(i: int, t: int) -> int:
            return next((s for s in self.shifts if x[(i * nd + t) * ns + s] > 0.5), -1)

        def pair(es: tuple[Expr, Expr] | None) -> tuple[int, int] | None:
            return None if es is None else (value(es[0]), value(es[1]))

        over = self.overstaffing
        return ShiftOutput(
            shift_of=[[shift_of(i, t) for t in self.days] for i in self.members],
            workload_range=pair(self.workload_range),
            shift_type_range=pair(self.shift_type_range),
            overstaffing=None
            if over is None
            else [[value(over[r, t]) for t in self.days] for r in range(self.data.num_roles)],
        )


def _total(items: Iterable[Expr]) -> Expr:
    """スカラーの式の和(空なら定数 0)。"""
    return sum(items, start=wingopt.Expr.constant(0.0))
