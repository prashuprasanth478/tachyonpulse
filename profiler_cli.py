"""Small wrapper around Python 3.15's sampling profiler."""
import argparse
import subprocess
import sys


def positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return number


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Profile a running Python process.")
    parser.add_argument("pid", type=positive_int, help="PID of the target process")
    parser.add_argument("-d", "--duration", type=positive_int, default=10,
                        help="seconds to sample (default: 10)")
    parser.add_argument("-r", "--rate", default="1khz",
                        help="sampling rate, e.g. 1khz or 10000 (default: 1khz)")
    return parser.parse_args()


def main() -> int:
    if sys.version_info < (3, 15):
        print("Error: Python 3.15 or newer is required.", file=sys.stderr)
        return 1

    args = parse_args()
    command = [
        sys.executable, "-m", "profiling.sampling", "attach",
        "-d", str(args.duration),
        "-r", args.rate,
        str(args.pid),
    ]
    try:
        return subprocess.run(command).returncode
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
