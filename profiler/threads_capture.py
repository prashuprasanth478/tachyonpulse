"""All-threads capture pass using Python 3.15's sampling profiler."""

import argparse
import subprocess
import sys
from pathlib import Path


def build_command(pid: int, duration: int, rate: str, output: Path) -> list[str]:
    # Kept separate from the async pass: -a cannot be combined with --async-aware
    return [
        sys.executable, "-m", "profiling.sampling", "attach",
        "-a",
        "-d", str(duration),
        "-r", rate,
        "--collapsed",
        "-o", str(output),
        str(pid),
    ]


def capture_threads(
    pid: int,
    duration: int = 10,
    rate: str = "1khz",
    output: Path = Path("captures/threads.collapsed"),
) -> Path:
    """Attach to a running process and save stacks from every thread."""
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(build_command(pid, duration, rate, output), check=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="All-threads capture pass")
    parser.add_argument("pid", type=int, help="target process ID")
    parser.add_argument("-d", "--duration", type=int, default=10, help="seconds")
    parser.add_argument("-r", "--rate", default="1khz", help="sampling rate")
    parser.add_argument(
        "-o", "--output", type=Path, default=Path("captures/threads.collapsed")
    )
    args = parser.parse_args()

    try:
        path = capture_threads(args.pid, args.duration, args.rate, args.output)
    except subprocess.CalledProcessError as error:
        sys.exit(f"Capture failed with exit code {error.returncode}")

    print(f"Saved thread stacks to {path}")


if __name__ == "__main__":
    main()
