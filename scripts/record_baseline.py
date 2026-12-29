"""Record baseline throughput and p99 latency for the target app.

Usage: python scripts/record_baseline.py http://127.0.0.1:8000/
Run it with the profiler detached.
"""
import argparse
import json
import math
import platform
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path


def worker(url: str, stop_at: float) -> tuple[list[float], int]:
    latencies, errors = [], 0
    while time.perf_counter() < stop_at:
        start = time.perf_counter()
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                response.read()
        except OSError:
            errors += 1
        else:
            latencies.append(time.perf_counter() - start)
    return latencies, errors


def measure(url: str, duration: float, concurrency: int) -> dict:
    started = time.perf_counter()
    stop_at = started + duration
    with ThreadPoolExecutor(concurrency) as pool:
        results = list(pool.map(worker, [url] * concurrency, [stop_at] * concurrency))
    elapsed = time.perf_counter() - started

    latencies = sorted(value for part, _ in results for value in part)
    errors = sum(count for _, count in results)
    if not latencies:
        raise SystemExit(f"No successful requests ({errors} errors). Is the app running?")

    p99 = latencies[math.ceil(0.99 * len(latencies)) - 1]  # nearest-rank
    return {
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "url": url,
        "duration_s": round(elapsed, 2),
        "concurrency": concurrency,
        "requests": len(latencies),
        "errors": errors,
        "throughput_rps": round(len(latencies) / elapsed, 2),
        "p99_latency_ms": round(p99 * 1000, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--duration", type=float, default=30, help="seconds")
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--output", type=Path, default=Path("benchmarks/baseline.json"))
    args = parser.parse_args()

    result = measure(args.url, args.duration, args.concurrency)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
