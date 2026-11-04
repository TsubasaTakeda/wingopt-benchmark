"""シフト計画問題の日ごとの割当型の定式化(PySCIPOpt)。変数と制約は daily_assignment_pulp.py と同じ。

数式は docs/problems/shift_scheduling.md の「定式化」。関連:modelers/pyscipopt_optimizer.py。
"""

from __future__ import annotations

from pyscipopt import Variable, quicksum

from wingbe.optimization.common.modelers.pyscipopt_optimizer import PyscipoptOptimizer
from wingbe.optimization.common.optimizer_base import Expr
from wingbe.optimization.problems.shift_scheduling.dtos import (
    AVOID,
    REST,
    UNAVAILABLE,
    ShiftInput,
    ShiftOutput,
)


class DailyAssignmentPyscipopt(PyscipoptOptimizer[ShiftInput, ShiftOutput]):
    # ===== 変数 =====

    def _add_variables(self) -> None:
        d = self.data
        # メンバーの添字 i、日の添字 d、シフト種別の添字 s(0 は休み)、休み以外のシフト種別
        self.members = range(d.num_members)
        self.days = range(d.num_days)
        self.shifts = range(d.num_shifts)
        self.working = range(REST + 1, d.num_shifts)
        # x[i, d, s] ∈ {0, 1}:メンバー i が日 d にシフト種別 s をするなら 1
        self.x: dict[tuple[int, int, int], Variable] = {
            (i, t, s): self.model.addVar(f"x_{i}_{t}_{s}", vtype="B")
            for i in self.members
            for t in self.days
            for s in self.shifts
        }
        # work[i, d] = Σ_{s≠0} x[i,d,s]:メンバー i が日 d に出勤するなら 1(式)
        self.work = {
            (i, t): quicksum(self.x[i, t, s] for s in self.working)
            for i in self.members
            for t in self.days
        }
        # 目的項の補助変数(使うときだけ作る):(w^max, w^min) の組と、o[r, d]
        self.workload_range: tuple[Variable, Variable] | None = None
        self.shift_type_range: tuple[Variable, Variable] | None = None
        self.overstaffing: dict[tuple[int, int], Variable] | None = None

    def _add_model_structure(self) -> None:
        """どのメンバーも、どの日も、シフト種別(休みを含む)のちょうど 1 つ:Σ_s x[i,d,s] = 1。"""
        for i in self.members:
            for t in self.days:
                one = quicksum(self.x[i, t, s] for s in self.shifts) == 1
                self.model.addCons(one, name=f"one_assignment_{i}_{t}")

    # ===== 制約 =====

    def _add_coverage_constraint(self) -> None:
        """役職 r の日 d の出勤者数は必要人数以上:Σ_{i:role(i)=r} work[i,d] >= req(r,d)。"""
        for r, row in enumerate(self.data.requirements):
            members = self.data.members_of_role(r)
            for t, need in enumerate(row):
                staff = quicksum(self.work[i, t] for i in members)
                self.model.addCons(staff >= need, name=f"coverage_{r}_{t}")

    def _add_unavailable_constraint(self) -> None:
        """希望が×の日は出勤させない:work[i,d] = 0。"""
        for i, row in enumerate(self.data.preferences):
            for t, a in enumerate(row):
                if a == UNAVAILABLE:
                    self.model.addCons(self.work[i, t] == 0, name=f"unavailable_{i}_{t}")

    def _add_forbidden_pair_constraint(self) -> None:
        """NG ペアは同じ日に出勤させない:work[i,d] + work[i',d] <= 1。"""
        for k, (i, j) in enumerate(self.data.forbidden_pairs):
            for t in self.days:
                self.model.addCons(
                    self.work[i, t] + self.work[j, t] <= 1, name=f"forbidden_pair_{k}_{t}"
                )

    def _add_max_consecutive_work_constraint(self) -> None:
        """連続勤務日数は M 以下:Σ_{d'=d}^{d+M} work[i,d'] <= M。"""
        m = self.data.max_consecutive_work
        for i in self.members:
            for w in self.data.windows():
                worked = quicksum(self.work[i, t] for t in w)
                self.model.addCons(worked <= m, name=f"max_consecutive_work_{i}_{w.start}")

    def _add_min_rest_days_constraint(self) -> None:
        """休日数は L 以上:Σ_d work[i,d] <= |D| − L。"""
        limit = self.data.num_days - self.data.min_rest_days
        for i in self.members:
            self.model.addCons(self._work_days(i) <= limit, name=f"min_rest_days_{i}")

    def _add_rest_interval_constraint(self) -> None:
        """禁止する並びをしない:x[i,d,s] + x[i,d+1,s'] <= 1。"""
        for i in self.members:
            for t in self.days[:-1]:
                for k, (s, u) in enumerate(self.data.forbidden_transitions):
                    pair = self.x[i, t, s] + self.x[i, t + 1, u] <= 1
                    self.model.addCons(pair, name=f"rest_interval_{i}_{t}_{k}")

    def _add_monthly_work_range_constraint(self) -> None:
        """勤務日数は W^min_i 以上・W^max_i 以下:W^min_i <= Σ_d work[i,d] <= W^max_i。"""
        for i in self.members:
            days = self._work_days(i)
            self.model.addCons(days >= self.data.min_work_days[i], name=f"min_work_days_{i}")
            self.model.addCons(days <= self.data.max_work_days[i], name=f"max_work_days_{i}")

    def _add_locked_assignment_constraint(self) -> None:
        """固定するマスは確定済みのシフトのまま:x[i,d,s^0(i,d)] = 1。"""
        for i, t in self.data.locked_cells:
            s = self.data.baseline[i][t]
            self.model.addCons(self.x[i, t, s] == 1, name=f"locked_assignment_{i}_{t}")

    # ===== 目的項 =====

    def _add_labor_cost_objective(self) -> Expr:
        """人件費 Σ_{i,d,s} wage(i) dur(s) x[i,d,s]。"""
        wage, hours = self.data.wages, self.data.shift_hours
        return quicksum(wage[i] * hours[s] * x for (i, _, s), x in self.x.items())

    def _add_preference_violation_objective(self) -> Expr:
        """△の日に出勤させた回数 Σ_{a(i,d)=△} work[i,d]。"""
        prefs = self.data.preferences
        return quicksum(w for (i, t), w in self.work.items() if prefs[i][t] == AVOID)

    def _add_fairness_workload_objective(self) -> Expr:
        """勤務日数の最大と最小の差 w^max − w^min(w^max >= Σ_d work[i,d] >= w^min)。"""
        self.workload_range = self._range_of([self._work_days(i) for i in self.members], "workload")
        upper, lower = self.workload_range
        return upper - lower

    def _add_fairness_shift_type_objective(self) -> Expr:
        """対象のシフト種別の回数の最大と最小の差(w^max >= Σ_{d,s∈対象} x[i,d,s] >= w^min)。"""
        targets = self.data.fairness_shifts
        counts = [
            quicksum(self.x[i, t, s] for t in self.days for s in targets) for i in self.members
        ]
        self.shift_type_range = self._range_of(counts, "shift_type")
        upper, lower = self.shift_type_range
        return upper - lower

    def _add_pattern_penalty_objective(self) -> Expr:
        """単発勤務 ℓ と単発休み h の回数 Σ_{i,d} (ℓ[i,d] + h[i,d])(初日・最終日を除く)。"""
        terms = []
        for i in self.members:
            for t in self.days[1:-1]:
                before, today, after = self.work[i, t - 1], self.work[i, t], self.work[i, t + 1]
                # ℓ[i, d] ∈ {0, 1}:日 d だけ出勤(前後が休み)なら 1
                single = self.model.addVar(f"single_work_{i}_{t}", vtype="B")
                self.model.addCons(single >= today - before - after, name=f"single_work_lb_{i}_{t}")
                self.model.addCons(single <= today, name=f"single_work_today_{i}_{t}")
                self.model.addCons(single <= 1 - before, name=f"single_work_before_{i}_{t}")
                self.model.addCons(single <= 1 - after, name=f"single_work_after_{i}_{t}")
                # h[i, d] ∈ {0, 1}:日 d だけ休み(前後が出勤)なら 1
                rest = self.model.addVar(f"single_rest_{i}_{t}", vtype="B")
                self.model.addCons(
                    rest >= before + after - today - 1, name=f"single_rest_lb_{i}_{t}"
                )
                self.model.addCons(rest <= 1 - today, name=f"single_rest_today_{i}_{t}")
                self.model.addCons(rest <= before, name=f"single_rest_before_{i}_{t}")
                self.model.addCons(rest <= after, name=f"single_rest_after_{i}_{t}")
                terms += [single, rest]
        return quicksum(terms)

    def _add_preferred_pair_objective(self) -> Expr:
        """推奨ペアの片方だけが出勤した日の数 Σ g[k,d](g = |work[i,d] − work[i',d]|)。"""
        terms = []
        for k, (i, j) in enumerate(self.data.preferred_pairs):
            for t in self.days:
                a, b = self.work[i, t], self.work[j, t]
                # g[k, d] ∈ {0, 1}:推奨ペア k の片方だけが日 d に出勤するなら 1
                g = self.model.addVar(f"apart_{k}_{t}", vtype="B")
                self.model.addCons(g >= a - b, name=f"apart_ab_{k}_{t}")
                self.model.addCons(g >= b - a, name=f"apart_ba_{k}_{t}")
                self.model.addCons(g <= a + b, name=f"apart_none_{k}_{t}")
                self.model.addCons(g <= 2 - a - b, name=f"apart_both_{k}_{t}")
                terms.append(g)
        return quicksum(terms)

    def _add_overstaffing_penalty_objective(self) -> Expr:
        """過剰人員の合計 Σ_{r,d} o[r,d](o[r,d] >= Σ_{role(i)=r} work[i,d] − req(r,d))。"""
        self.overstaffing = {}
        for r, row in enumerate(self.data.requirements):
            members = self.data.members_of_role(r)
            for t, need in enumerate(row):
                # o[r, d] ∈ {0, …, 役職 r の人数}:役職 r の日 d の過剰人員(整数)
                o = self.model.addVar(f"over_{r}_{t}", vtype="I", lb=0, ub=len(members))
                staff = quicksum(self.work[i, t] for i in members)
                self.model.addCons(o >= staff - need, name=f"overstaffing_{r}_{t}")
                self.overstaffing[r, t] = o
        return quicksum(self.overstaffing.values())

    def _add_schedule_deviation_objective(self) -> Expr:
        """固定しないマスで確定済みのシフトと違う割当の数 Σ (1 − x[i,d,s^0(i,d)])。"""
        locked, base = set(self.data.locked_cells), self.data.baseline
        return quicksum(
            1 - self.x[i, t, base[i][t]]
            for i in self.members
            for t in self.days
            if (i, t) not in locked
        )

    def _work_days(self, i: int) -> Expr:
        """メンバー i の勤務日数 Σ_d work[i,d]。"""
        return quicksum(self.work[i, t] for t in self.days)

    def _range_of(self, counts: list[Expr], name: str) -> tuple[Variable, Variable]:
        """回数の最大・最小を挟む補助変数 (w^max, w^min):w^max >= counts[i] >= w^min。"""
        n = self.data.num_days
        # w^max, w^min ∈ {0, …, |D|}:回数の最大以上・最小以下(整数)
        upper = self.model.addVar(f"{name}_max", vtype="I", lb=0, ub=n)
        lower = self.model.addVar(f"{name}_min", vtype="I", lb=0, ub=n)
        for i, count in enumerate(counts):
            self.model.addCons(upper >= count, name=f"{name}_max_{i}")
            self.model.addCons(lower <= count, name=f"{name}_min_{i}")
        return upper, lower

    # ===== 解の取り出し =====

    def _extract_output(self) -> ShiftOutput:
        def value(v: Variable) -> int:
            return round(self.model.getVal(v))

        def shift_of(i: int, t: int) -> int:
            return next((s for s in self.shifts if value(self.x[i, t, s]) == 1), -1)

        def pair(vs: tuple[Variable, Variable] | None) -> tuple[int, int] | None:
            return None if vs is None else (value(vs[0]), value(vs[1]))

        over = self.overstaffing
        return ShiftOutput(
            shift_of=[[shift_of(i, t) for t in self.days] for i in self.members],
            workload_range=pair(self.workload_range),
            shift_type_range=pair(self.shift_type_range),
            overstaffing=None
            if over is None
            else [[value(over[r, t]) for t in self.days] for r in range(self.data.num_roles)],
        )
