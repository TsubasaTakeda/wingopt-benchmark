"""wingopt をリリースビルドの wheel にして wheels/ に置き、.venv に入れ直す(just wingopt-wheel)。

editable install(デバッグビルドの _core を直接読む)をやめ、測る wingopt を固定するため。
wheel を作ったときの wingopt の commit・dirty・profile を wheels/wingopt-build.json に書き、
結果の記録(benchmark/records.py)はそこから読む。wingopt は取り込まない(_core を開いたままにしない)。
--commit を付けると、その commit のファイルだけを wheels/src に書き出して作る
(wingopt の作業途中の変更を含めない)。
関連:justfile、pyproject.toml([tool.uv.sources])、benchmark/records.py。
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINGOPT = ROOT.parent / "wingopt"
WHEELS = ROOT / "wheels"
BUILD_INFO = WHEELS / "wingopt-build.json"
# --commit のときの書き出し先と、Rust のビルドの置き場(commit ごとに分ける。git archive は
# ファイルの時刻を commit の時刻にするので、置き場を共有すると cargo が古いビルドを使い回す)
EXPORT = WHEELS / "src"
TARGET = WHEELS / "target"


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


def export_commit(commit: str) -> Path:
    """wingopt の commit のファイルを EXPORT に書き出す(git archive。作業ツリーには触れない)。"""
    archive = subprocess.run(
        ["git", "-C", str(WINGOPT), "archive", "--format=tar", commit], capture_output=True
    )
    if archive.returncode != 0:
        fail(f"git archive {commit} が失敗しました\n{archive.stderr.decode(errors='replace')}")
    shutil.rmtree(EXPORT, ignore_errors=True)
    EXPORT.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(EXPORT, filter="data")
    return EXPORT


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--commit", help="作る wingopt の commit(省略すると ../wingopt の作業ツリー)"
    )
    args = parser.parse_args()
    if benchmark_running():
        fail(
            "ベンチが実行中か、途中で止まった Run があります(results/*/pending/)。"
            "終わるのを待つか、途中の Run を片付けてから実行してください"
        )
    WHEELS.mkdir(exist_ok=True)
    for old in WHEELS.glob("wingopt-*.whl"):
        old.unlink()
    if args.commit:
        commit = run(
            "git", "-C", str(WINGOPT), "rev-parse", "--verify", f"{args.commit}^{{commit}}"
        )
        source = export_commit(commit)
        os.environ["CARGO_TARGET_DIR"] = str(TARGET / commit[:12])
        dirty = False
    else:
        source = WINGOPT
        commit = run("git", "-C", str(WINGOPT), "rev-parse", "HEAD")
        dirty = bool(run("git", "-C", str(WINGOPT), "status", "--porcelain"))
    run("just", "--justfile", str(source / "justfile"), "py-build", str(WHEELS), cwd=source)
    wheels = sorted(WHEELS.glob("wingopt-*.whl"))
    if len(wheels) != 1:
        fail(f"wheel が 1 つになりません: {[w.name for w in wheels]}")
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
