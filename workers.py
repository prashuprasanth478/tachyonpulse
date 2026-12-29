"""Background work for the profiler to observe."""
import asyncio
import hashlib
import threading

stats = {"thread_runs": 0, "heartbeats": 0, "aggregations": 0}


def hash_batch(rounds: int = 20_000) -> str:
    digest = b"seed"
    for _ in range(rounds):
        digest = hashlib.sha256(digest).digest()
    return digest.hex()


def thread_worker(stop: threading.Event) -> None:
    while not stop.is_set():
        hash_batch()
        stats["thread_runs"] += 1
        stop.wait(0.5)


async def heartbeat() -> None:
    while True:
        stats["heartbeats"] += 1
        await asyncio.sleep(1)


async def aggregate() -> None:
    while True:
        sum(i * i for i in range(50_000))
        stats["aggregations"] += 1
        await asyncio.sleep(2)
