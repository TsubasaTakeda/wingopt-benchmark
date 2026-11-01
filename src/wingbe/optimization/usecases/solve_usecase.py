"""1 回の求解の手順:入力を作る → 定式化を取り込む → 解く → 検証する → 指標を求める。

失敗は例外にせず SolveLog の状態(ソルバーが無い → UNAVAILABLE、それ以外 → ERROR と理由)で返す。
関連:common/problem_spec.py、benchmark/worker.py(子プロセスから呼ぶ)。
"""

from __future__ import annotations

import traceback
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from wingbe.optimization.common.config import OptimizationConfig
from wingbe.optimization.common.optimizer_base import UnsupportedModelError
from wingbe.optimization.common.problem_spec import get_problem
from wingbe.optimization.common.solve_log import OptimizationStatus, SolveLog
from wingbe.optimization.common.validator_base import ValidationResult


class SolveRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    problem: str
    formulation: str
    loader: str
    loader_params: dict[str, Any] = Field(default_factory=dict)
    # 入力の乱数とソルバーの乱数の両方に使う
    seed: int = 0
    config: OptimizationConfig


class SolveResult(BaseModel):
    size: dict[str, int] = Field(default_factory=dict)
    log: SolveLog
    output: dict[str, Any] | None = None
    validation: ValidationResult | None = None
    metrics: dict[str, float] = Field(default_factory=dict)


def solve(request: SolveRequest) -> SolveResult:
    spec = get_problem(request.problem)
    data = spec.loaders[request.loader].load(request.loader_params, request.seed)
    size = spec.view.size(data)
    formulation = spec.formulations[request.formulation]
    config = request.config
    if formulation.unsupported is not None:
        log = SolveLog.failed(OptimizationStatus.UNSUPPORTED, formulation.unsupported)
        return SolveResult(size=size, log=log)
    if config.solver not in formulation.solvers:
        reason = f"定式化 {formulation.id} はソルバー {config.solver} に対応していません"
        return SolveResult(size=size, log=SolveLog.failed(OptimizationStatus.ERROR, reason))
    try:
        optimizer_cls = formulation.load_optimizer()
        available = optimizer_cls.is_available()
    except ImportError as error:
        available, reason = False, f"取り込めません: {error}"
    else:
        reason = f"{formulation.modeler} のソルバーが見つかりません"
    if not available:
        return SolveResult(size=size, log=SolveLog.failed(OptimizationStatus.UNAVAILABLE, reason))
    try:
        optimizer_cls.check_config(config)
    except ValueError as error:
        return SolveResult(size=size, log=SolveLog.failed(OptimizationStatus.ERROR, str(error)))
    try:
        output, log = optimizer_cls(data, config).solve()
    except UnsupportedModelError as error:
        log = SolveLog.failed(OptimizationStatus.UNSUPPORTED, str(error))
        output = None
    except Exception as error:
        detail = "".join(traceback.format_exception(error)[-3:])
        log = SolveLog.failed(
            OptimizationStatus.ERROR, f"{type(error).__name__}: {error}\n{detail}"
        )
        output = None
    if output is None:
        return SolveResult(size=size, log=log)
    validation = spec.validator.validate(data, output, config.constraints, log.objective_terms)
    return SolveResult(
        size=size,
        log=log,
        output=output.model_dump(),
        validation=validation,
        metrics=spec.view.metrics(data, output),
    )
