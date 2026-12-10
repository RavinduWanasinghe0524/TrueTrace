"""Measure concurrent uncached uploads in the local API process."""
import argparse
import asyncio
import ctypes
import io
import json
import os
import time
from unittest.mock import AsyncMock, patch

import numpy as np
from PIL import Image

from tests.test_api_flow import post


def peak_memory_mb():
    if os.name == "nt":
        class Memory(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_uint32), ("PageFaultCount", ctypes.c_uint32)] + [(name, ctypes.c_size_t) for name in (
                "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage",
                "PagefileUsage", "PeakPagefileUsage",
            )]
        memory = Memory()
        memory.cb = ctypes.sizeof(memory)
        ctypes.windll.kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32)
        if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(memory), memory.cb):
            raise OSError("Could not read process memory")
        return round(memory.PeakWorkingSetSize / 1024**2, 1)
    import resource
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


async def main(size, concurrency_levels):
    image = Image.fromarray(np.random.default_rng(42).integers(0, 256, (size, size, 3), dtype=np.uint8))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=90)
    data = buffer.getvalue()

    async def request():
        start = time.perf_counter()
        status, _ = await post(data)
        if status != 200:
            raise RuntimeError(f"Upload returned {status}")
        return time.perf_counter() - start

    results = {}
    with (
        patch("core.rate_limiter.get_redis", return_value=None),
        patch("routers.analyze.check_rate_limit", return_value={}),
        patch("routers.analyze.get_analyses_collection", return_value=AsyncMock()),
    ):
        for concurrency in concurrency_levels:
            start = time.perf_counter()
            durations = await asyncio.gather(*(request() for _ in range(concurrency)))
            results[str(concurrency)] = {
                "wall_seconds": round(time.perf_counter() - start, 2),
                "mean_request_seconds": round(sum(durations) / len(durations), 2),
                "slowest_request_seconds": round(max(durations), 2),
                "peak_process_mb": peak_memory_mb(),
            }
    print(json.dumps({"image_size": [size, size], "image_bytes": len(data), "results": results}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--concurrency", type=int, nargs="+", default=[1, 2, 4])
    args = parser.parse_args()
    if not 32 <= args.size <= 5000 or any(level < 1 for level in args.concurrency):
        parser.error("size must be 32–5000 pixels and concurrency must be positive")
    asyncio.run(main(args.size, args.concurrency))
