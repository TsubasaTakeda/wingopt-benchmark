"""シフト計画問題の検証。ハード制約の候補を確かめ、目的項を出力から求め直す。

公平性・過剰人員の目的項は出力の補助変数の値を読み、validate がその値で実際の値を挟むか確かめる
(暫定解で補助変数が緩くても目的値の食い違いにしない。CLAUDE.md の makespan と同じ扱い)。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from collections.abc import Mapping

from wingbe.optimization.common.validator_base import ValidationResult, ValidatorBase, Violation
from wingbe.optimization.problems.shift_scheduling.dtos import (
    AVOID,
    REST,
    UNAVAILABLE,
    ShiftInput,
    ShiftOutput,
)

Data = ShiftInput
Out = ShiftOutput


class ShiftValidator(ValidatorBase[Data, Out]):
    def validate(
        self,
        data: Data,
        output: Out,
        constraints: tuple[str, ...],
        reported: Mapping[str, float],
    ) -> ValidationResult:
        """制約と目的項の確かめに、補助変数の値が実際の値を挟むかの確かめを足す。"""
        result = super().validate(data, output, constraints, reported)
        result.violations += [
            Violation(constraint=name, message=message)
            for name, message in _auxiliary_problems(data, output, reported)
        ]
        return result

    # ===== 制約 =====

    def _check_coverage_constraint(self, data: Data, output: Out) -> list[str]:
        """どの役職・日も、出勤者数は必要人数以上(割当の形と範囲もここで確かめる)。"""
        shape = _shape_problems(data, output)
        if shape:
            return shape
        return [
            f"役職 {r} の日 {d} の出勤者数 {output.staff(data, r, d)} が必要人数 {need} より少ない"
            for r, row in enumerate(data.requirements)
            for d, need in enumerate(row)
            if output.staff(data, r, d) < need
        ]

    def _check_unavailable_constraint(self, data: Data, output: Out) -> list[str]:
        """希望が×の日は出勤させない。"""
        return [
            f"メンバー {i} が希望×の日 {d} に出勤している"
            for i, row in enumerate(data.preferences)
            for d, a in enumerate(row)
            if a == UNAVAILABLE and output.works(i, d)
        ]

    def _check_forbidden_pair_constraint(self, data: Data, output: Out) -> list[str]:
        """NG ペアは同じ日に出勤させない。"""
        return [
            f"NG ペア ({i}, {j}) が日 {d} に揃って出勤している"
            for i, j in data.forbidden_pairs
            for d in range(data.num_days)
            if output.works(i, d) and output.works(j, d)
        ]

    def _check_max_consecutive_work_constraint(self, data: Data, output: Out) -> list[str]:
        """連続勤務日数は上限 M 以下(M+1 日の窓のどれかで全て出勤なら違反)。"""
        return [
            f"メンバー {i} が日 {w.start}〜{w.stop - 1} に連勤(上限 {data.max_consecutive_work})"
            for i in range(data.num_members)
            for w in data.windows()
            if all(output.works(i, d) for d in w)
        ]

    def _check_min_rest_days_constraint(self, data: Data, output: Out) -> list[str]:
        """どのメンバーも、休日数は最低休日数 L 以上。"""
        return [
            f"メンバー {i} の休日数 {rest} が最低休日数 {data.min_rest_days} より少ない"
            for i in range(data.num_members)
            if (rest := data.num_days - output.work_days(i)) < data.min_rest_days
        ]

    def _check_rest_interval_constraint(self, data: Data, output: Out) -> list[str]:
        """禁止する並び(日 d に s、日 d+1 に s')をしない。"""
        banned = set(data.forbidden_transitions)
        return [
            f"メンバー {i} が日 {d} にシフト {row[d]}、翌日にシフト {row[d + 1]} をしている"
            for i, row in enumerate(output.shift_of)
            for d in range(data.num_days - 1)
            if (row[d], row[d + 1]) in banned
        ]

    def _check_monthly_work_range_constraint(self, data: Data, output: Out) -> list[str]:
        """どのメンバーも、勤務日数は下限 W^min_i 以上・上限 W^max_i 以下。"""
        return [
            f"メンバー {i} の勤務日数 {output.work_days(i)} が {lo}〜{hi} の外"
            for i, (lo, hi) in enumerate(zip(data.min_work_days, data.max_work_days, strict=True))
            if not lo <= output.work_days(i) <= hi
        ]

    def _check_locked_assignment_constraint(self, data: Data, output: Out) -> list[str]:
        """固定するマスは、確定済みのシフトのまま。"""
        return [
            f"メンバー {i} の日 {d} が確定済み {data.baseline[i][d]} でなく {output.shift_of[i][d]}"
            for i, d in data.locked_cells
            if output.shift_of[i][d] != data.baseline[i][d]
        ]

    # ===== 目的項 =====

    def _compute_labor_cost_objective(self, data: Data, output: Out) -> float:
        """人件費 Σ_{i,d} wage(i) dur(s(i,d))。"""
        return float(
            sum(
                data.wages[i] * data.shift_hours[s]
                for i, row in enumerate(output.shift_of)
                for s in row
                if 0 <= s < data.num_shifts
            )
        )

    def _compute_preference_violation_objective(self, data: Data, output: Out) -> float:
        """希望が△の日に出勤させた回数。"""
        return float(
            sum(
                a == AVOID and output.works(i, d)
                for i, row in enumerate(data.preferences)
                for d, a in enumerate(row)
            )
        )

    def _compute_fairness_workload_objective(self, data: Data, output: Out) -> float:
        """勤務日数の最大と最小の差 w^max − w^min(出力の補助変数の値。挟むかは validate が見る)。"""
        counts = [output.work_days(i) for i in range(data.num_members)]
        upper, lower = output.workload_range or (max(counts), min(counts))
        return float(upper - lower)

    def _compute_fairness_shift_type_objective(self, data: Data, output: Out) -> float:
        """対象のシフト種別の回数の最大と最小の差(出力の補助変数の値)。"""
        counts = [output.shift_count(data, i) for i in range(data.num_members)]
        upper, lower = output.shift_type_range or (max(counts), min(counts))
        return float(upper - lower)

    def _compute_pattern_penalty_objective(self, data: Data, output: Out) -> float:
        """単発勤務(前後が休み)と単発休み(前後が出勤)の回数(初日と最終日は数えない)。"""
        return float(
            sum(
                output.works(i, d - 1) == output.works(i, d + 1) != output.works(i, d)
                for i in range(data.num_members)
                for d in range(1, data.num_days - 1)
            )
        )

    def _compute_preferred_pair_objective(self, data: Data, output: Out) -> float:
        """推奨ペアのどちらか一方だけが出勤した日の数。"""
        return float(
            sum(
                output.works(i, d) != output.works(j, d)
                for i, j in data.preferred_pairs
                for d in range(data.num_days)
            )
        )

    def _compute_overstaffing_penalty_objective(self, data: Data, output: Out) -> float:
        """必要人数を超えた人数の合計 Σ_{r,d} o_rd(出力の補助変数の値)。"""
        if output.overstaffing is not None:
            return float(sum(map(sum, output.overstaffing)))
        return float(sum(map(sum, _excess(data, output))))

    def _compute_schedule_deviation_objective(self, data: Data, output: Out) -> float:
        """固定しないマスのうち、確定済みのシフトと違う割当の数。"""
        locked = set(data.locked_cells)
        return float(
            sum(
                output.shift_of[i][d] != data.baseline[i][d]
                for i in range(data.num_members)
                for d in range(data.num_days)
                if (i, d) not in locked
            )
        )


def _shape_problems(data: Data, output: Out) -> list[str]:
    table = output.shift_of
    if len(table) != data.num_members or any(len(row) != data.num_days for row in table):
        return ["shift_of の形が (メンバーの数, 日数) と違う"]
    return [
        f"メンバー {i} の日 {d} のシフト種別 {s} が範囲外(割り当てていない)"
        for i, row in enumerate(table)
        for d, s in enumerate(row)
        if not REST <= s < data.num_shifts
    ]


def _excess(data: Data, output: Out) -> list[list[int]]:
    """役職 r・日 d の、必要人数を超えた人数 max(0, 出勤者数 − req(r,d))。"""
    return [
        [max(0, output.staff(data, r, d) - need) for d, need in enumerate(row)]
        for r, row in enumerate(data.requirements)
    ]


def _auxiliary_problems(
    data: Data, output: Out, reported: Mapping[str, float]
) -> list[tuple[str, str]]:
    """使った目的項の補助変数が実際の値を挟むか(w^max >= 最大・w^min <= 最小・o_rd >= 超過)。"""
    problems: list[tuple[str, str]] = []
    ranges = [
        ("fairness_workload", output.workload_range, output.work_days),
        ("fairness_shift_type", output.shift_type_range, lambda i: output.shift_count(data, i)),
    ]
    for name, bounds, count in ranges:
        if name not in reported or bounds is None:
            continue
        counts = [count(i) for i in range(data.num_members)]
        if bounds[0] < max(counts) or bounds[1] > min(counts):
            problems.append(
                (
                    name,
                    f"補助変数 {bounds} が実際の最大 {max(counts)}・最小 {min(counts)} を挟まない",
                )
            )
    if "overstaffing_penalty" in reported and output.overstaffing is not None:
        problems += [
            ("overstaffing_penalty", f"役職 {r} の日 {d} の補助変数 {o} が超過 {e} より小さい")
            for r, (row, excess) in enumerate(
                zip(output.overstaffing, _excess(data, output), strict=True)
            )
            for d, (o, e) in enumerate(zip(row, excess, strict=True))
            if o < e
        ]
    return problems
