"""Target app that will be profiled later in the week."""

import os

from fastapi import FastAPI

app = FastAPI(title="Profiler Target App")


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Profiler target app is running"}


@app.get("/health")
async def health() -> dict[str, str | int]:
    # The PID is what the profiler needs in order to attach.
    return {"status": "ok", "pid": os.getpid()}
