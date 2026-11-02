"""HiGHS(highspy)のモデラー基底 HighspyOptimizer。辞書式目的は目的値を制約で固定しながら解く。

LP は単体法・内点法・PDLP、MIP は分枝限定法(solver_params の solver で選ぶ。既定は HiGHS が選ぶ)。
探索の途中経過は MIP の改善解のコールバックで LogRow にする。solver_params は HiGHS のオプション名。
関連:optimizer_base.py。
"""

from __future__ import annotations

import tempfile
import time
from pathlib import Path
from typing import Any

import highspy
from highspy import HighsModelStatus as Hs

from wingbe.optimization.common.config import ModelerName, OptimizationConfig
from wingbe.optimization.common.optimizer_base import Expr, StagedOptimizerBase, StageOutcome
from wingbe.optimization.common.solve_log import LogRow, OptimizationStatus

# 実験の設定(run:)・ログの設定で決めるオプション。solver_params では指定させない(二重の指定を防ぐ)
_RESERVED = {"time_limit", "threads", "random_seed", "log_file", "output_flag", "log_to_console"}
_STATUS = {
    Hs.kOptimal: OptimizationStatus.OPTIMAL,
    Hs.kInfeasible: OptimizationStatus.INFEASIBLE,
    Hs.kUnbounded: OptimizationStatus.UNBOUNDED,
    # このベンチの問題は有界なので、実行不能として扱う
    Hs.kUnboundedOrInfeasible: OptimizationStatus.INFEASIBLE,
    Hs.kModelError: OptimizationStatus.ERROR,
    Hs.kSolveError: OptimizationStatus.ERROR,
    Hs.kLoadError: OptimizationStatus.ERROR,
    Hs.kPresolveError: OptimizationStatus.ERROR,
    Hs.kPostsolveError: OptimizationStatus.ERROR,
}
# HiGHS の解の状態:2 は実行可能な解がある
_FEASIBLE_SOLUTION = 2


class HighspyOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.HIGHSPY

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        """solver_params は HiGHS のオプション名と、その型に合う値だけ受け付ける。"""
        probe = highspy.Highs()
        probe.setOptionValue("output_flag", False)
        for name, value in config.solver_params.items():
            if name in _RESERVED:
                raise ValueError(f"solver_params の {name} は run: の設定で指定してください")
            if probe.setOptionValue(name, value) != highspy.HighsStatus.kOk:
                raise ValueError(
                    f"solver_params の {name}={value!r} は HiGHS のオプションにできません"
                )

    def _create_model(self) -> None:
        # HiGHS のモデル。定式化はここに変数(addVariable)と制約(addConstr)を足す
        self.model = highspy.Highs()
        self.model.setOptionValue("output_flag", False)
        # MIP の改善解のコールバックが LogRow を足す先(レベルごとに入れ替える)
        self.rows: list[LogRow] = []
        self.model.cbMipImprovingSolution.subscribe(self._on_improving_solution)

    def _on_improving_solution(self, event: Any) -> None:
        data = event.data_out
        self.rows.append(
            LogRow(
                time_sec=data.running_time - self._start_run_time,
                objective=data.objective_function_value,
                bound=data.mip_dual_bound,
                node=data.mip_node_count,
                source="callback",
            )
        )

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        m = self.model
        m.setObjective(objective, highspy.ObjSense.kMinimize)
        m.setOptionValue("time_limit", float(timelimit))
        m.setOptionValue("threads", self.config.threads)
        m.setOptionValue("random_seed", self.config.seed)
        for name, value in self.config.solver_params.items():
            m.setOptionValue(name, value)
        self.rows = []
        self._start_run_time = m.getRunTime()
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "highs.log"
            m.setOptionValue("output_flag", self.config.log_path is not None)
            m.setOptionValue("log_to_console", False)
            m.setOptionValue("log_file", str(log_file))
            start = time.perf_counter()
            m.run()
            solver_time = time.perf_counter() - start
            m.setOptionValue("log_file", "")
            text = (
                log_file.read_text(encoding="utf-8", errors="replace") if log_file.exists() else ""
            )
        self._append_log(text)
        info = m.getInfo()
        # 反復回数:単体法・内点法・PDLP の合計(使わなかった方式は -1)
        iterations = sum(
            max(0, n)
            for n in (
                info.simplex_iteration_count,
                info.ipm_iteration_count,
                info.pdlp_iteration_count,
            )
        )
        # 分枝限定法のノード数(LP なら -1)
        nodes = info.mip_node_count if info.mip_node_count >= 0 else None
        status = _STATUS.get(m.getModelStatus())
        if status is None:
            # 時間切れなど:解があれば FEASIBLE、無ければ NOT_FOUND
            has = info.primal_solution_status == _FEASIBLE_SOLUTION
            status = OptimizationStatus.FEASIBLE if has else OptimizationStatus.NOT_FOUND
        if not status.has_solution:
            return StageOutcome(
                status,
                rows=self.rows,
                iterations=iterations,
                solver_time_sec=solver_time,
                nodes=nodes,
            )
        value = self._value_of(objective)
        # MIP なら分枝限定法の限界、LP なら最適のときだけ値そのもの
        is_mip = info.mip_node_count >= 0
        if is_mip:
            bound: float | None = info.mip_dual_bound
        else:
            bound = value if status == OptimizationStatus.OPTIMAL else None
        return StageOutcome(status, value, bound, self.rows, iterations, solver_time, nodes=nodes)

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        self.model.addConstr(objective <= upper_bound)

    def _value_of(self, expr: Expr) -> float:
        return float(self.model.val(expr))

    def _model_size(self) -> tuple[int | None, int | None]:
        return self.model.getNumCol(), self.model.getNumRow()

    def _append_log(self, text: str) -> None:
        if self.config.log_path is not None and text:
            with Path(self.config.log_path).open("a", encoding="utf-8") as f:
                f.write(text)
