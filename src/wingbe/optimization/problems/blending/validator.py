"""配合問題の検証。制約(成分の下限・上限・割合の合計・割合の上限)を確かめ、目的項(原料費)を
出力から求め直す。連続値なので FEAS_TOL × max(1, |右辺|) の誤差を許す。
名前は定式化の _add_<名前>_constraint / _add_<名前>_objective と揃える。関連:dtos.py。
"""

from __future__ import annotations

from wingbe.optimization.common.validator_base import ValidatorBase
from wingbe.optimization.problems.blending.dtos import BlendingInput, BlendingOutput

# 制約の許容誤差(相対)
FEAS_TOL = 1e-6

Data = BlendingInput
Out = BlendingOutput


def _tol(rhs: float) -> float:
    return FEAS_TOL * max(1.0, abs(rhs))


class BlendingValidator(ValidatorBase[Data, Out]):
    # ===== 制約 =====

    def _check_nutrient_min_constraint(self, data: Data, output: Out) -> list[str]:
        """成分ごとの含有量は下限以上。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        return [
            f"成分 {k} の含有量 {output.content(data, k):.6g} が下限 {low:.6g} を下回る"
            for k, low in enumerate(data.lower)
            if output.content(data, k) < low - _tol(low)
        ]

    def _check_nutrient_max_constraint(self, data: Data, output: Out) -> list[str]:
        """成分ごとの含有量は上限以下。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        return [
            f"成分 {k} の含有量 {output.content(data, k):.6g} が上限 {high:.6g} を超える"
            for k, high in enumerate(data.upper)
            if output.content(data, k) > high + _tol(high)
        ]

    def _check_total_constraint(self, data: Data, output: Out) -> list[str]:
        """割合の合計は 1。"""
        problems = _shape_problems(data, output)
        if problems:
            return problems
        total = sum(output.shares)
        return [] if abs(total - 1.0) <= _tol(1.0) else [f"割合の合計 {total:.9g} が 1 でない"]

    # ===== 目的項 =====

    def _compute_ingredient_cost_objective(self, data: Data, output: Out) -> float:
        """原料費 Σ_i c_i x_i。"""
        return sum(c * x for c, x in zip(data.costs, output.shares, strict=True))


def _shape_problems(data: Data, output: Out) -> list[str]:
    """出力の長さが違う・割合が範囲外([0, 上限])、の説明(どの制約でも先に確かめる)。"""
    if len(output.shares) != data.num_ingredients:
        return ["shares の長さが原料の数と違う"]
    return [
        f"原料 {i} の割合 {x:.6g} が範囲 [0, {cap:.6g}] の外"
        for i, (x, cap) in enumerate(zip(output.shares, data.max_shares, strict=True))
        if x < -FEAS_TOL or x > cap + _tol(cap)
    ]
