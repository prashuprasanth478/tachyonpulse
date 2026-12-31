"""Async-aware capture pass using Python 3.15's sampling profiler."""

import argparse
import subprocess
import sys
from pathlib import Path


def build_command(
    pid: int, duration: int, rate: str, output: Path, async_mode: str
) -> list[str]:
    # --async-aware cannot be combined with -a, --native, --no-gc,
    # --mode=cpu or --mode=gil, so none of those are passed here.
    return [
        sys.executable, "-m", "profiling.sampling", "attach",
        "--async-aware",
        "--async-mode", async_mode,
        "-d", str(duration),
        "-r", rate,
        "--collapsed",
        "-o", str(output),
        str(pid),
    ]


def capture_async(
    pid: int,
    duration: int = 10,
    rate: str = "1khz",
    output: Path = Path("captures/async.collapsed"),
    async_mode: str = "all",
) -> Path:
    """Attach to a running process and save task-aware collapsed stacks."""
    output.parent.mkdir(parents=True, exist_ok=True)
    command = build_command(pid, duration, rate, output, async_mode)
    subprocess.run(command, check=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Async-aware capture pass")
    parser.add_argument("pid", type=int, help="target process ID")
    parser.add_argument("-d", "--duration", type=int, default=10, help="seconds")
    parser.add_argument("-r", "--rate", default="1khz", help="sampling rate")
    parser.add_argument(
        "-o", "--output", type=Path, default=Path("captures/async.collapsed")
    )
    parser.add_argument(
        "--async-mode", choices=["running", "all"], default="all",
        help="'all' also includes tasks that are waiting",
    )
    args = parser.parse_args()

    try:
        path = capture_async(
            args.pid, args.duration, args.rate, args.output, args.async_mode
        )
    except subprocess.CalledProcessError as error:
        sys.exit(f"Capture failed with exit code {error.returncode}")

    print(f"Saved async stacks to {path}")


if __name__ == "__main__":
    main()
