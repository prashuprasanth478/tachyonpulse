"""Endpoints that deliberately cause problems, for profiler testing."""
import asyncio
import time

from fastapi import APIRouter, Query

router = APIRouter(prefix="/debug", tags=["debug"])


def burn_cpu(seconds: float) -> int:
    end = time.perf_counter() + seconds
    count = 0
    while time.perf_counter() < end:
        count += 1
    return count


@router.get("/block-loop")
async def block_loop(seconds: float = Query(2.0, gt=0, le=10)):
    time.sleep(seconds)  # intentional: blocks the event loop
    return {"blocked_for": seconds}


@router.get("/non-blocking")
async def non_blocking(seconds: float = Query(2.0, gt=0, le=10)):
    await asyncio.sleep(seconds)  # for comparison: loop stays free
    return {"waited_for": seconds}


@router.get("/cpu-spike")
def cpu_spike(seconds: float = Query(2.0, gt=0, le=10)):
    return {"iterations": burn_cpu(seconds)}
