"""CBC のログ解析のテスト(実際の CBC の出力の抜粋を使う)。"""

from __future__ import annotations

from wingbe.optimization.common.log_parsers.cbc import parse_cbc_iterations, parse_cbc_log

# 実際の CBC の出力の抜粋(1 行が長いため、行ごとの文字列で持つ)
TIME_LIMITED = [
    "Cbc0010I After 0 nodes, 1 on tree, 1e+50 best solution, best possible 22 (0.80 seconds)",
    "Cbc0012I Integer solution of 24 found by feasibility pump after 0 iterations"
    " and 0 nodes (1.32 seconds)",
    "Cbc0020I Exiting on maximum time",
    "Cbc0005I Partial search - best objective 24 (best possible 22), took 421 iterations"
    " and 0 nodes (2.01 seconds)",
]

COMPLETED = [
    "Cbc0012I Integer solution of 3 found by feasibility pump after 0 iterations"
    " and 0 nodes (0.00 seconds)",
    "Cbc0001I Search completed - best objective 3, took 0 iterations and 0 nodes (0.00 seconds)",
]


def test_time_limited_log() -> None:
    rows = parse_cbc_log("\n".join(TIME_LIMITED))
    assert [(r.time_sec, r.objective, r.bound) for r in rows] == [
        (0.80, None, 22.0),
        (1.32, 24.0, 22.0),
        (2.01, 24.0, 22.0),
    ]
    assert rows[-1].iteration == 421
    assert all(r.source == "log_file" for r in rows)


def test_iterations_from_mip_summary_and_lp_line() -> None:
    assert parse_cbc_iterations("Enumerated nodes: 0\nTotal iterations:               17\n") == 17
    assert parse_cbc_iterations("Optimal objective 4 - 2 iterations time 0.002") == 2
    assert parse_cbc_iterations("no numbers here") is None


def test_completed_search_closes_the_bound() -> None:
    rows = parse_cbc_log("\n".join(COMPLETED))
    assert rows[0].bound is None
    assert (rows[-1].objective, rows[-1].bound) == (3.0, 3.0)
