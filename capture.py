"""Capture a profile of a running Python process (Python 3.15+).

Records once in binary format, then converts that recording to
collapsed stacks, so both files describe the same samples.
"""
import argparse
import subprocess
import sys
from pathlib import Path

SAMPLER = [sys.executable, "-m", "profiling.sampling"]


def capture(pid: int, duration: int, rate: str, out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    binary = out_dir / f"profile_{pid}.bin"
    collapsed = out_dir / f"profile_{pid}.collapsed"

    subprocess.run(
        [*SAMPLER, "attach", "-a", "-d", str(duration), "-r", rate,
         "--binary", "-o", str(binary), str(pid)],
        check=True,
    )
    subprocess.run(
        [*SAMPLER, "replay", "--collapsed", "-o", str(collapsed), str(binary)],
        check=True,
    )
    return binary, collapsed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pid", type=int)
    parser.add_argument("-d", "--duration", type=int, default=10)
    parser.add_argument("-r", "--rate", default="1khz")
    parser.add_argument("-o", "--out-dir", type=Path, default=Path("profiles"))
    args = parser.parse_args()

    for path in capture(args.pid, args.duration, args.rate, args.out_dir):
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
