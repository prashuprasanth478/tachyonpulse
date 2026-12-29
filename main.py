import asyncio
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI

from workers import aggregate, heartbeat, stats, thread_worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop = threading.Event()
    thread = threading.Thread(
        target=thread_worker, args=(stop,), name="hash-worker", daemon=True
    )
    thread.start()
    tasks = [
        asyncio.create_task(heartbeat(), name="heartbeat"),
        asyncio.create_task(aggregate(), name="aggregate"),
    ]
    try:
        yield
    finally:
        stop.set()
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        thread.join(timeout=5)


app = FastAPI(title="Profiler target app", lifespan=lifespan)


@app.get("/")
async def root():
    return {"status": "ok"}


@app.get("/stats")
async def get_stats():
    return stats
