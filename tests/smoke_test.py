"""Smoke-test the sampling profiler against a running target app.

Usage: python tests/smoke_test.py PID [--duration 10]
Run it with the same Python 3.15 build as the target.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

PROFILER = [sys.executable, "-m", "profiling.sampling"]


def run(*args: str, timeout: float) -> str:
    result = subprocess.run(
        PROFILER + list(args), capture_output=True, text=True, timeout=timeout
    )
    if result.returncode != 0:
        sys.exit(f"FAIL: {' '.join(args)}\n{result.stderr or result.stdout}")
    return result.stdout


def require_output(path: Path) -> None:
    if not path.is_file() or path.stat().st_size == 0:
        sys.exit(f"FAIL: {path.name} is missing or empty")
    print(f"PASS: {path.name} ({path.stat().st_size} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", help="PID of the running target app")
    parser.add_argument("--duration", type=int, default=10, help="seconds")
    args = parser.parse_args()
    limit = args.duration + 60

    if not run("dump", "-a", args.pid, timeout=limit).strip():
        sys.exit("FAIL: dump printed nothing")
    print("PASS: dump")

    with tempfile.TemporaryDirectory() as tmp:
        for flag, name in (("--collapsed", "stacks.txt"), ("--binary", "profile.bin")):
            out = Path(tmp) / name
            run("attach", "-a", "-d", str(args.duration), flag,
                "-o", str(out), args.pid, timeout=limit)
            require_output(out)

        flamegraph = Path(tmp) / "flamegraph.html"
        run("replay", "--flamegraph", "-o", str(flamegraph),
            str(Path(tmp) / "profile.bin"), timeout=limit)
        require_output(flamegraph)


if __name__ == "__main__":
    main()
