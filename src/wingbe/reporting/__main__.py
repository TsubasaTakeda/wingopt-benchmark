"""レポートの入口(just report <実験>)。<実験> は configs/ の YAML の名前(拡張子なし)かパス。

結果(results/<実験>/)から docs/reports/<実験>.md と図を作る。関連:report.py。
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

from wingbe.benchmark.records import ROOT
from wingbe.reporting.report import build_from_config


def resolve(name: str) -> Path:
    path = Path(name)
    if path.suffix in {".yaml", ".yml"}:
        return path
    return ROOT / "configs" / f"{name}.yaml"


def main() -> None:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("experiment", help="configs/ の YAML の名前(例 transportation_lp)かパス")
    parser.add_argument("--results", type=Path, default=ROOT / "results", help="結果の置き場所")
    args = parser.parse_args()
    path = build_from_config(resolve(args.experiment), args.results)
    print(f"レポート:{path}")


if __name__ == "__main__":
    main()
