"""Send concurrent requests and report throughput and latency."""
import argparse
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def hit(url: str) -> tuple[float, bool]:
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            response.read()
        ok = True
    except OSError:
        ok = False
    return time.perf_counter() - start, ok


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:8000/leak")
    parser.add_argument("-n", "--requests", type=int, default=500)
    parser.add_argument("-c", "--concurrency", type=int, default=20)
    args = parser.parse_args()

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        results = list(pool.map(hit, [args.url] * args.requests))
    elapsed = time.perf_counter() - start

    latencies = sorted(t for t, ok in results if ok)
    print(f"ok: {len(latencies)}  failed: {args.requests - len(latencies)}")
    if latencies:
        p99 = latencies[int(0.99 * (len(latencies) - 1))]
        print(f"throughput: {len(latencies) / elapsed:.1f} req/s")
        print(f"p99 latency: {p99 * 1000:.1f} ms")


if __name__ == "__main__":
    main()
