"""Deliberate memory leak for profiler testing. Do not use in production."""
from fastapi import APIRouter

router = APIRouter()
_leaked: list[bytearray] = []


@router.get("/leak")
def leak(kb: int = 100):
    _leaked.append(bytearray(kb * 1024))
    return {"chunks": len(_leaked), "leaked_kb": sum(map(len, _leaked)) // 1024}
