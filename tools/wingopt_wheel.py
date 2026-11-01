"""wingopt をリリースビルドの wheel にして wheels/ に置き、.venv に入れ直す(just wingopt-wheel)。

editable install(デバッグビルドの _core を直接読む)をやめ、測る wingopt を固定するため。
wheel を作ったときの wingopt の commit・dirty・profile を wheels/wingopt-build.json に書き、
結果の記録(benchmark/records.py)はそこから読む。wingopt は取り込まない(_core を開いたままにしない)。
関連:justfile、pyproject.toml([tool.uv.sources])、benchmark/records.py。
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINGOPT = ROOT.parent / "wingopt"
WHEELS = ROOT / "wheels"
BUILD_INFO = WHEELS / "wingopt-build.json"


def fail(message: str) -> None:
    print(f"エラー:{message}", file=sys.stderr)
    raise SystemExit(1)


def run(*command: str, cwd: Path = ROOT) -> str:
    print("$", " ".join(command))
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if done.returncode != 0:
        fail(f"{' '.join(command)} が失敗しました\n{done.stdout}\n{done.stderr}")
    return done.stdout.strip()


def benchmark_running() -> bool:
    """実行中のベンチがあるか(途中の Run のファイル、または wingbe.benchmark のプロセス)。"""
    if any((ROOT / "results").glob("*/pending/*.json")):
        return True
    if sys.platform == "win32":
        # Python のプロセスだけを見る(この問い合わせ自身のコマンドラインにも同じ文字列が入るため)
        query = (
            "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and "
            "$_.CommandLine -like '*wingbe.benchmark*' } | Measure-Object | ForEach-Object Count"
        )
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command", query], capture_output=True, text=True
        )
        return out.stdout.strip() not in ("", "0")
    out = subprocess.run(["pgrep", "-f", "wingbe.benchmark"], capture_output=True, text=True)
    return out.returncode == 0


def main() -> None:
    if benchmark_running():
        fail(
            "ベンチが実行中か、途中で止まった Run があります(results/*/pending/)。"
            "終わるのを待つか、途中の Run を片付けてから実行してください"
        )
    WHEELS.mkdir(exist_ok=True)
    for old in WHEELS.glob("wingopt-*.whl"):
        old.unlink()
    run("just", "--justfile", str(WINGOPT / "justfile"), "py-build", str(WHEELS))
    wheels = sorted(WHEELS.glob("wingopt-*.whl"))
    if len(wheels) != 1:
        fail(f"wheel が 1 つになりません: {[w.name for w in wheels]}")
    commit = run("git", "-C", str(WINGOPT), "rev-parse", "HEAD")
    dirty = bool(run("git", "-C", str(WINGOPT), "status", "--porcelain"))
    info = {
        "commit": commit,
        "dirty": dirty,
        "profile": "release",
        "built_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "wheel": wheels[0].name,
    }
    BUILD_INFO.write_bytes((json.dumps(info, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"wheel:{wheels[0].name}(commit {commit[:7]}{'+dirty' if dirty else ''}、release)")
    # wheel の版は毎回 0.0.0 なので、--reinstall-package を付けないと入れ替わらない
    run("uv", "lock", "--upgrade-package", "wingopt")
    run("uv", "sync", "--locked", "--all-extras", "--reinstall-package", "wingopt")


if __name__ == "__main__":
    main()
