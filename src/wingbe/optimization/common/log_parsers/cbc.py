"""CBC のログから探索の途中経過(LogRow)を読み取る。CBC は PuLP 経由ではコールバックが無いため。

読む行:Cbc0004I / Cbc0012I(暫定解)、Cbc0010I(ノードと限界)、Cbc0001I / Cbc0005I(終了時の値と限界)。
限界は最後に分かった値を引き継ぐ。値が 1e+50 のときは「まだ無い」。関連:modelers/pulp_optimizer.py。
"""

from __future__ import annotations

import re

from wingbe.optimization.common.solve_log import LogRow

_NUM = r"(-?[\d.]+(?:e[+-]?\d+)?)"
_INCUMBENT = re.compile(
    rf"Cbc00(?:04|12)I Integer solution of {_NUM} found.*?after (\d+) iterations "
    rf"and (\d+) nodes \({_NUM} seconds\)"
)
_PROGRESS = re.compile(
    rf"Cbc0010I After (\d+) nodes, \d+ on tree, {_NUM} best solution, "
    rf"best possible {_NUM} \({_NUM} seconds\)"
)
_FINAL = re.compile(
    rf"Cbc000[15]I .*?best objective {_NUM}(?: \(best possible {_NUM}\))?, "
    rf"took (\d+) iterations and (\d+) nodes \({_NUM} seconds\)"
)
_TOTAL_ITERATIONS = re.compile(r"^Total iterations:\s+(\d+)", re.M)
_LP_ITERATIONS = re.compile(r"objective \S+ - (\d+) iterations")
_TOTAL_TIME = re.compile(rf"^Total time \(Wallclock seconds\):\s+{_NUM}", re.M)
# CBC が「無い」を表す値
_INFINITE = 1e49


def _finite(text: str) -> float | None:
    value = float(text)
    return None if abs(value) >= _INFINITE else value


def parse_cbc_log(text: str) -> list[LogRow]:
    rows: list[LogRow] = []
    bound: float | None = None
    for line in text.splitlines():
        if m := _INCUMBENT.search(line):
            value, iterations, nodes, secs = m.groups()
            rows.append(_row(secs, _finite(value), bound, nodes, iterations))
        elif m := _PROGRESS.search(line):
            nodes, value, best_possible, secs = m.groups()
            bound = _finite(best_possible)
            rows.append(_row(secs, _finite(value), bound, nodes, None))
        elif m := _FINAL.search(line):
            value, best_possible, iterations, nodes, secs = m.groups()
            objective = _finite(value)
            # Search completed(Cbc0001I)は限界を書かない。最後まで探したので値と同じ
            bound = objective if best_possible is None else _finite(best_possible)
            rows.append(_row(secs, objective, bound, nodes, iterations))
    return rows


def parse_cbc_iterations(text: str) -> int | None:
    """反復回数の合計。MIP は終わりの要約(Total iterations)、LP は Clp の終了行(- N iterations)。"""
    for pattern in (_TOTAL_ITERATIONS, _LP_ITERATIONS):
        found = pattern.findall(text)
        if found:
            return int(found[-1])
    return None


def parse_cbc_time(text: str) -> float | None:
    """CBC が報告した全体の時間(MPS ファイルの読み込みを含む。書き出しと起動は含まない)。"""
    found = _TOTAL_TIME.findall(text)
    return float(found[-1]) if found else None


def _row(
    secs: str, objective: float | None, bound: float | None, nodes: str, iterations: str | None
) -> LogRow:
    return LogRow(
        time_sec=float(secs),
        objective=objective,
        bound=bound,
        node=int(nodes),
        iteration=None if iterations is None else int(iterations),
        source="log_file",
    )
