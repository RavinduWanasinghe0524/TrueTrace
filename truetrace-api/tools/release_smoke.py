"""Exercise the built Next.js proxy and FastAPI over loopback."""
import argparse
import base64
import io
import json
import os
import socket
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import AsyncMock, patch
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

from PIL import Image

local_http = build_opener(ProxyHandler({}))


def jpeg(color):
    buffer = io.BytesIO()
    Image.new("RGB", (96, 96), color).save(buffer, format="JPEG")
    return buffer.getvalue()


def check_near_limit(url):
    import numpy as np

    pixels = np.random.default_rng(42).integers(0, 256, (1840, 1840, 3), dtype=np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(pixels).save(buffer, format="PNG")
    image = buffer.getvalue()
    assert 9.5 * 1024**2 <= len(image) <= 10 * 1024**2
    status, _, report = upload(url, image, "image/png")
    assert status == 200, (status, report)
    maps = report["debugImages"]
    assert maps and len(maps) == 2
    for data in maps.values():
        with Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))) as diagnostic:
            assert max(diagnostic.size) <= 1024
    print(f"Passed: {len(image) / 1024**2:.2f} MiB PNG with bounded diagnostic images")


def serve_api(port):
    import uvicorn
    from detectors.metadata import analyze_metadata
    from main import app
    from models.analysis import DetectorResult

    failure_image = jpeg("blue")

    def metadata(image):
        if image == failure_image:
            return DetectorResult(detector="Metadata", result="Warning", details="Metadata unavailable", score=0)
        return analyze_metadata(image)

    cache = {}
    redis = AsyncMock()
    redis.incr.return_value = 1
    redis.ttl.return_value = 3600
    redis.get.side_effect = cache.get
    redis.setex.side_effect = lambda key, _ttl, value: cache.__setitem__(key, value)
    with (
        patch("main.init_indexes", return_value=None),
        patch("main.get_redis", return_value=None),
        patch("core.rate_limiter.get_redis", return_value=redis),
        patch("routers.analyze.get_analyses_collection", return_value=AsyncMock()),
        patch("core.analyzer.analyze_metadata", side_effect=metadata),
    ):
        uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def wait_for(url, process):
    deadline = time.monotonic() + 30
    last_error = None
    while time.monotonic() < deadline and process.poll() is None:
        try:
            with local_http.open(url, timeout=2):
                return
        except (URLError, TimeoutError) as error:
            last_error = error
            time.sleep(0.25)
    raise RuntimeError(f"Service did not start at {url}: {last_error}") from last_error


def upload(url, image, mime="image/jpeg"):
    boundary = "truetrace-release-smoke"
    prefix = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="example"\r\n'
        f"Content-Type: {mime}\r\n\r\n"
    ).encode()
    data = prefix + image + f"\r\n--{boundary}--\r\n".encode()
    request = Request(url, data=data, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with local_http.open(request, timeout=20) as response:
            return response.status, response.headers, json.load(response)
    except HTTPError as response:
        with response:
            return response.code, response.headers, json.load(response)


def smoke(near_limit=False):
    api_dir = Path(__file__).resolve().parents[1]
    web_dir = api_dir.parent / "truetrace-web"
    env = {**os.environ, "APP_ENV": "development", "VERCEL": "", "MONGODB_URI": "", "UPSTASH_REDIS_URL": ""}
    api_port = free_port()
    api_url = f"http://127.0.0.1:{api_port}"
    with ExitStack() as stack:
        backend = subprocess.Popen(
            [sys.executable, "-m", "tools.release_smoke", "--fixture-port", str(api_port)],
            cwd=api_dir, env=env,
        )
        stack.callback(stop, backend)
        wait_for(api_url + "/health", backend)
        web_port = free_port()
        web_url = f"http://127.0.0.1:{web_port}"
        frontend = subprocess.Popen(
            ["node", "node_modules/next/dist/bin/next", "start", "--hostname", "127.0.0.1", "--port", str(web_port)],
            cwd=web_dir, env={**env, "PYTHON_API_URL": api_url},
        )
        stack.callback(stop, frontend)
        wait_for(web_url, frontend)
        with local_http.open(web_url + "/privacy", timeout=10) as response:
            assert b"Rate limits and statistics" in response.read()
        try:
            with local_http.open(web_url + "/_next/image?url=%2Ffile.svg&w=640&q=75", timeout=10):
                raise AssertionError("The unused image optimizer should be disabled")
        except HTTPError as response:
            with response:
                assert response.code == 404, response.code

        url = web_url + "/api/analyze"
        sample = jpeg("white")
        first, headers, report = upload(url, sample)
        assert first == 200 and headers["X-Cache"] == "MISS", (first, headers["X-Cache"])
        assert report["debugImages"] and report["provenance"]["status"] == "missing"
        repeat, headers, replay = upload(url, sample)
        assert repeat == 200 and headers["X-Cache"] == "HIT" and replay == report
        assert upload(url, b"unsupported", "text/plain")[0] == 400
        assert upload(url, b"invalid", "image/jpeg")[0] == 400
        assert upload(url, sample + bytes(10 * 1024 * 1024))[0] == 413
        failed, _, incomplete = upload(url, jpeg("blue"))
        assert failed == 200 and incomplete["verdict"] == "Inconclusive" and incomplete["debugImages"] is None
        if near_limit:
            check_near_limit(url)
        stop(backend)
        unavailable, _, error = upload(url, sample)
        assert unavailable == 503 and "unavailable" in error["error"]
    print("Passed: first upload, cached replay, unsupported and invalid files, oversized upload, detector failure, backend outage, privacy page")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture-port", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--near-limit", action="store_true", help="Also test a valid PNG near the 10 MiB limit")
    args = parser.parse_args()
    if args.fixture_port:
        serve_api(args.fixture_port)
    else:
        smoke(args.near_limit)
