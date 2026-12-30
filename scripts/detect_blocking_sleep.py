"""Find time.sleep() calls in folded (collapsed) profiler stacks.

Usage: python scripts/find_hidden_sleep.py profile.folded
Run it on the machine that has the profiled source files.
"""

import linecache
import re
import sys
from collections import Counter

FRAME = re.compile(r"^(?P<file>.+):(?P<func>[^:]+):(?P<line>\d+)$")


def find_sleeps(path: str) -> tuple[Counter, int]:
    hits: Counter = Counter()
    total = 0

    with open(path, encoding="utf-8") as handle:
        for row in handle:
            stack, _, count_text = row.strip().rpartition(" ")
            if not stack or not count_text.isdigit():
                continue

            count = int(count_text)
            total += count

            # Walk from the leaf up to the first frame whose source sleeps
            for frame in reversed(stack.split(";")):
                match = FRAME.match(frame)
                if not match:
                    continue
                file, line = match["file"], int(match["line"])
                source = linecache.getline(file, line).strip()
                if "time.sleep(" in source:
                    hits[(file, match["func"], line, source)] += count
                    break

    return hits, total


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2

    hits, total = find_sleeps(sys.argv[1])
    if not hits:
        print(f"No time.sleep() found in {total} samples.")
        return 1

    for (file, func, line, source), count in hits.most_common():
        print(f"{count / total:6.1%}  {count:6d} samples  {file}:{line} in {func}()")
        print(f"        {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
