"""GLPK(swiglpk)のモデラー基底 GlpkOptimizer。定式化は linear_builder.py の LinearModel に書く。

解くたびに LinearModel を GLPK の問題(疎行列)に写して解く。LP は単体法(既定)か内点法
(solver_params の method)、整数変数があれば分枝限定法(glp_intopt)。GLPK の内点法は時間制限を
受け付けないため、超えて解いた回は集計で「解けなかった」に数える(benchmark/results.py)。
反復回数(glp_get_it_cnt)は単体法だけを数え、内点法では取れない(None)。GLPK は Python からの
コールバックが無いため、途中経過(LogRow)は取らない。関連:optimizer_base.py、linear_builder.py。
"""

from __future__ import annotations

import math
import tempfile
import time
from pathlib import Path
from typing import Any

import swiglpk as glp

from wingbe.optimization.common.config import ModelerName, OptimizationConfig
from wingbe.optimization.common.modelers.linear_builder import LinearModel, LinExpr
from wingbe.optimization.common.optimizer_base import Expr, StagedOptimizerBase, StageOutcome
from wingbe.optimization.common.solve_log import OptimizationStatus

# solver_params で指定できるもの:名前 → 取れる値
_PARAMS: dict[str, set[object]] = {"method": {"simplex", "interior"}, "presolve": {True, False}}
_STATUS = {
    glp.GLP_OPT: OptimizationStatus.OPTIMAL,
    glp.GLP_FEAS: OptimizationStatus.FEASIBLE,
    glp.GLP_NOFEAS: OptimizationStatus.INFEASIBLE,
    glp.GLP_UNBND: OptimizationStatus.UNBOUNDED,
    glp.GLP_INFEAS: OptimizationStatus.NOT_FOUND,
    glp.GLP_UNDEF: OptimizationStatus.NOT_FOUND,
}


class GlpkOptimizer[In: Any, Out: Any](StagedOptimizerBase[In, Out]):
    modeler = ModelerName.GLPK
    # GLPK は 1 スレッドで解く
    max_threads = 1

    @classmethod
    def _check_solver_params(cls, config: OptimizationConfig) -> None:
        for name, value in config.solver_params.items():
            if name not in _PARAMS:
                raise ValueError(
                    f"solver_params の {name} は GLPK では使えません(候補: {sorted(_PARAMS)})"
                )
            if value not in _PARAMS[name]:
                raise ValueError(
                    f"solver_params の {name} の値 {value!r} は {_PARAMS[name]} のどれか"
                )

    def _create_model(self) -> None:
        # 定式化が変数と制約を足す表(解くたびに GLPK の問題に写す)
        self.model = LinearModel()
        # 直前に解いた解の値(列の順)。式の値はこれで求める
        self.values: list[float] = []

    def _minimize(self, objective: Expr, timelimit: float) -> StageOutcome:
        lp = _to_glpk(self.model, objective)
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "glpk.log"
            glp.glp_term_out(glp.GLP_OFF)
            glp.glp_open_tee(str(log_file))
            start = time.perf_counter()
            try:
                status = self._run(lp, timelimit)
            finally:
                solver_time = time.perf_counter() - start
                glp.glp_close_tee()
                glp.glp_term_out(glp.GLP_ON)
            self._append_log(log_file.read_text(encoding="utf-8", errors="replace"))
        # glp_get_it_cnt は単体法の反復だけを数える。内点法では取れないので None
        iterations = None if self._method == "interior" else glp.glp_get_it_cnt(lp)
        if not status.has_solution:
            glp.glp_delete_prob(lp)
            return StageOutcome(status, iterations=iterations, solver_time_sec=solver_time)
        self.values = self._read_values(lp)
        glp.glp_delete_prob(lp)
        value = self._value_of(objective)
        bound = value if status == OptimizationStatus.OPTIMAL else None
        return StageOutcome(
            status, value, bound, iterations=iterations, solver_time_sec=solver_time
        )

    def _run(self, lp: Any, timelimit: float) -> OptimizationStatus:
        """GLPK を呼び、状態を返す。時間切れでも解があれば FEASIBLE。"""
        params = self.config.solver_params
        presolve = glp.GLP_ON if params.get("presolve", True) else glp.GLP_OFF
        time_limit_ms = int(timelimit * 1000)
        if self.model.has_integer:
            iocp = glp.glp_iocp()
            glp.glp_init_iocp(iocp)
            iocp.presolve, iocp.tm_lim, iocp.msg_lev = presolve, time_limit_ms, glp.GLP_MSG_ON
            glp.glp_intopt(lp, iocp)
            self._method = "mip"
            return _STATUS.get(glp.glp_mip_status(lp), OptimizationStatus.ERROR)
        if params.get("method") == "interior":
            iptcp = glp.glp_iptcp()
            glp.glp_init_iptcp(iptcp)
            iptcp.msg_lev = glp.GLP_MSG_ON
            glp.glp_interior(lp, iptcp)
            self._method = "interior"
            return _STATUS.get(glp.glp_ipt_status(lp), OptimizationStatus.ERROR)
        smcp = glp.glp_smcp()
        glp.glp_init_smcp(smcp)
        smcp.presolve, smcp.tm_lim, smcp.msg_lev = presolve, time_limit_ms, glp.GLP_MSG_ON
        glp.glp_simplex(lp, smcp)
        self._method = "simplex"
        return _STATUS.get(glp.glp_get_status(lp), OptimizationStatus.ERROR)

    def _read_values(self, lp: Any) -> list[float]:
        read = {
            "mip": glp.glp_mip_col_val,
            "interior": glp.glp_ipt_col_prim,
            "simplex": glp.glp_get_col_prim,
        }[self._method]
        return [read(lp, j + 1) for j in range(len(self.model.columns))]

    def _add_objective_upper_bound(self, objective: Expr, upper_bound: float) -> None:
        self.model.add_constraint(objective <= upper_bound, "fix_objective")

    def _value_of(self, expr: Expr) -> float:
        return expr.value(self.values) if isinstance(expr, LinExpr) else float(expr)

    def _model_size(self) -> tuple[int | None, int | None]:
        return len(self.model.columns), len(self.model.rows)

    def _append_log(self, text: str) -> None:
        if self.config.log_path is not None and text:
            with Path(self.config.log_path).open("a", encoding="utf-8") as f:
                f.write(text)


def _bound_type(lower: float, upper: float) -> int:
    """GLPK の上下限の種類(両方・下だけ・上だけ・無し・固定)。"""
    if math.isinf(lower) and math.isinf(upper):
        return glp.GLP_FR
    if math.isinf(upper):
        return glp.GLP_LO
    if math.isinf(lower):
        return glp.GLP_UP
    return glp.GLP_FX if lower == upper else glp.GLP_DB


def _finite(value: float) -> float:
    return 0.0 if math.isinf(value) else value


def _to_glpk(model: LinearModel, objective: LinExpr) -> Any:
    """LinearModel と目的(最小化)を GLPK の問題にする。"""
    lp = glp.glp_create_prob()
    glp.glp_set_obj_dir(lp, glp.GLP_MIN)
    glp.glp_add_cols(lp, len(model.columns))
    for j, col in enumerate(model.columns, start=1):
        glp.glp_set_col_name(lp, j, col.name)
        kind = _bound_type(col.lower, col.upper)
        glp.glp_set_col_bnds(lp, j, kind, _finite(col.lower), _finite(col.upper))
        if col.integer:
            glp.glp_set_col_kind(lp, j, glp.GLP_IV)
    if model.rows:
        glp.glp_add_rows(lp, len(model.rows))
    entries: list[tuple[int, int, float]] = []
    for i, (name, row) in enumerate(model.rows, start=1):
        glp.glp_set_row_name(lp, i, name)
        kind = _bound_type(row.lower, row.upper)
        glp.glp_set_row_bnds(lp, i, kind, _finite(row.lower), _finite(row.upper))
        entries += [(i, j + 1, c) for j, c in row.coefs.items() if c != 0.0]
    # GLPK の配列は 1 始まり
    ia, ja, ar = (
        glp.intArray(len(entries) + 1),
        glp.intArray(len(entries) + 1),
        glp.doubleArray(len(entries) + 1),
    )
    for k, (i, j, c) in enumerate(entries, start=1):
        ia[k], ja[k], ar[k] = i, j, c
    glp.glp_load_matrix(lp, len(entries), ia, ja, ar)
    for j, c in objective.coefs.items():
        glp.glp_set_obj_coef(lp, j + 1, c)
    glp.glp_set_obj_coef(lp, 0, objective.constant)
    return lp
