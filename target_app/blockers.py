"""Deliberate event-loop blockers and CPU spikes for profiler testing."""

import asyncio
import time

from fastapi import APIRouter, Query

router = APIRouter(prefix="/debug", tags=["debug"])


def burn_cpu(seconds: float) -> int:
    """Keep one CPU core busy for the given time."""
    deadline = time.perf_counter() + seconds
    iterations = 0
    while time.perf_counter() < deadline:
        sum(i * i for i in range(1_000))
        iterations += 1
    return iterations


@router.get("/block-loop")
async def block_loop(seconds: float = Query(0.5, gt=0, le=10)):
    # Intentionally wrong: a sync sleep inside async code stalls the event loop
    time.sleep(seconds)
    return {"blocked_for": seconds}


@router.get("/cpu-spike")
async def cpu_spike(seconds: float = Query(0.5, gt=0, le=10)):
    # CPU work on the event loop thread
    return {"iterations": burn_cpu(seconds)}


@router.get("/cpu-spike-thread")
def cpu_spike_thread(seconds: float = Query(0.5, gt=0, le=10)):
    # Plain def: FastAPI runs this in its threadpool
    return {"iterations": burn_cpu(seconds)}


@router.get("/non-blocking")
async def non_blocking(seconds: float = Query(0.5, gt=0, le=10)):
    # Control case: waits without blocking the loop
    await asyncio.sleep(seconds)
    return {"waited_for": seconds}
