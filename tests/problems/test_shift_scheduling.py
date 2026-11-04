"""シフト計画問題のテスト:ローダーと Validator(定式化のテストは tests/test_formulations.py)。"""

from __future__ import annotations

import pytest

from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.problems.shift_scheduling.dtos import (
    AVOID,
    OK,
    UNAVAILABLE,
    ShiftInput,
    ShiftOutput,
)

SPEC = get_problem("shift_scheduling")
ALL_CONSTRAINTS = tuple(sorted(SPEC.validator.constraint_names()))
# メンバー 3 人(役職 0 が 1 人・役職 1 が 2 人)、4 日、シフト種別は休み・早番・遅番
SMALL = ShiftInput(
    role_of_member=[0, 1, 1],
    wages=[20, 10, 12],
    preferences=[[OK, OK, AVOID, OK], [OK, UNAVAILABLE, OK, OK], [OK, OK, OK, AVOID]],
    shift_hours=[0, 8, 6],
    requirements=[[1, 1, 0, 1], [1, 1, 1, 1]],
    forbidden_pairs=[(1, 2)],
    preferred_pairs=[(0, 1)],
    max_consecutive_work=2,
    min_rest_days=1,
    forbidden_transitions=[(2, 1)],
    min_work_days=[1, 1, 1],
    max_work_days=[3, 3, 3],
    baseline=[[1, 1, 0, 1], [1, 0, 1, 0], [0, 2, 0, 2]],
    locked_cells=[(0, 0)],
    fairness_shifts=[2],
)


def test_random_loader_baseline_satisfies_every_constraint() -> None:
    loader = SPEC.loaders["random"]
    params = {"num_members": 12, "num_days": 14, "num_roles": 3, "num_shift_types": 3}
    data = loader.load(params, 4)
    assert data == loader.load(params, 4)
    assert data.forbidden_pairs and data.forbidden_transitions and data.locked_cells
    result = SPEC.validator.validate(
        data, ShiftOutput(shift_of=data.baseline), ALL_CONSTRAINTS, {"labor_cost": 1.0}
    )
    assert result.feasible, result.violations
    with pytest.raises(ValueError, match=r"typo"):
        loader.load({**params, "typo": 1}, 4)


def test_tightness_one_requires_the_baseline_staff() -> None:
    data = SPEC.loaders["random"].load({"num_members": 8, "num_days": 7, "tightness": 1.0}, 1)
    staff = ShiftOutput(shift_of=data.baseline)
    assert all(
        staff.staff(data, r, d) == need
        for r, row in enumerate(data.requirements)
        for d, need in enumerate(row)
    )


def test_validator_reports_each_violation() -> None:
    # 0:3 日連勤・確定済みのマスを変更、1:×の日に出勤・NG ペア、2:遅番の翌日に早番・休みなし
    bad = ShiftOutput(shift_of=[[2, 1, 1, 0], [1, 1, 0, 0], [2, 1, 1, 1]])
    result = SPEC.validator.validate(SMALL, bad, ALL_CONSTRAINTS, {})
    found = {v.constraint for v in result.violations}
    assert found == {
        "coverage",
        "unavailable",
        "forbidden_pair",
        "max_consecutive_work",
        "min_rest_days",
        "rest_interval",
        "monthly_work_range",
        "locked_assignment",
    }


def test_validator_recomputes_objective_terms() -> None:
    output = ShiftOutput(shift_of=SMALL.baseline)
    names = sorted(SPEC.validator.term_names())
    terms = SPEC.validator.validate(SMALL, output, (), dict.fromkeys(names, 0.0)).objective_terms
    assert terms == {
        # 20 × 8 × 3 + 10 × 8 × 2 + 12 × 6 × 2
        "labor_cost": 784.0,
        # メンバー 2 が△の日 3 に出勤
        "preference_violation": 1.0,
        # 勤務日数 3・2・2
        "fairness_workload": 1.0,
        # 遅番の回数 0・0・2
        "fairness_shift_type": 2.0,
        # 0 は日 2 が単発休み、1 は日 1 が単発休み・日 2 が単発勤務、2 は日 1・2 が単発
        "pattern_penalty": 5.0,
        # 推奨ペア (0, 1) は日 1・2・3 が別々
        "preferred_pair": 3.0,
        # 役職 0 の日 2 は 0 人で必要 0、役職 1 の日 0 は 1 人で必要 1 … 超過なし
        "overstaffing_penalty": 0.0,
        "schedule_deviation": 0.0,
    }


def test_auxiliary_values_must_bound_the_actual_values() -> None:
    # 補助変数が緩い(最大 3 以上・最小 1 以下を挟む)のは違反でなく、目的項は補助変数の値を読む
    loose = ShiftOutput(shift_of=SMALL.baseline, workload_range=(4, 1), overstaffing=[[1] * 4] * 2)
    reported = {"fairness_workload": 3.0, "overstaffing_penalty": 8.0}
    result = SPEC.validator.validate(SMALL, loose, (), reported)
    assert result.ok, result
    # 実際の値を挟まない補助変数は違反
    tight = ShiftOutput(shift_of=SMALL.baseline, workload_range=(2, 2))
    result = SPEC.validator.validate(SMALL, tight, (), {"fairness_workload": 0.0})
    assert [v.constraint for v in result.violations] == ["fairness_workload"]
