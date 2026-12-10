import io
import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException, UploadFile
from starlette.requests import Request
from starlette.responses import Response

from core.rate_limiter import cache_result, get_cached_result, check_rate_limit
from main import UploadBodyLimit
from routers.analyze import analyze


def request(headers=None):
    raw_headers = [(key.lower().encode(), value.encode()) for key, value in (headers or {}).items()]
    return Request({"type": "http", "headers": raw_headers, "client": ("127.0.0.1", 1234)})


class PhaseOneTests(unittest.IsolatedAsyncioTestCase):
    async def test_cache_preserves_debug_images(self):
        redis = AsyncMock()
        redis.get.return_value = None
        with patch("core.rate_limiter.get_redis", return_value=redis):
            file_hash, _ = await asyncio.wait_for(get_cached_result(b"image"), 2)
            await asyncio.wait_for(cache_result(file_hash, {"debugImages": {"ela": "data:image/jpeg;base64,abc"}}), 2)
        self.assertIn("debugImages", redis.setex.call_args.args[2])

    async def test_oversized_upload_is_rejected_before_full_read(self):
        image = UploadFile(file=io.BytesIO(b"x" * (10 * 1024 * 1024 + 2)), filename="large.jpg", headers={"content-type": "image/jpeg"})
        with patch("routers.analyze.check_rate_limit", return_value={}), self.assertRaises(HTTPException) as caught:
            await analyze(request(), Response(), image)
        self.assertEqual(caught.exception.status_code, 413)

    async def test_redis_outage_rejects_production_upload(self):
        with patch("core.rate_limiter.get_redis", return_value=None), patch("core.rate_limiter.get_settings") as settings:
            settings.return_value.app_env = "production"
            with self.assertRaises(HTTPException) as caught:
                await check_rate_limit(request())
        self.assertEqual(caught.exception.status_code, 503)

    async def test_forwarded_ip_requires_proxy_secret(self):
        redis = AsyncMock()
        redis.incr.return_value = 1
        redis.ttl.return_value = 3600
        with patch("core.rate_limiter.get_redis", return_value=redis), patch("core.rate_limiter.get_settings") as settings:
            settings.return_value.proxy_secret = "server-secret"
            await check_rate_limit(request({"X-TrueTrace-Client-IP": "8.8.8.8"}))
        self.assertEqual(redis.incr.call_args.args[0], "truetrace:rate:127.0.0.1")

    async def test_concurrent_requests_share_atomic_redis_counter(self):
        class Redis:
            def __init__(self):
                self.count = 0

            async def incr(self, key):
                self.count += 1
                return self.count

            async def expire(self, key, seconds):
                return True

            async def ttl(self, key):
                return 3600

        redis = Redis()
        with patch("core.rate_limiter.get_redis", return_value=redis), patch("core.rate_limiter.get_settings") as settings:
            settings.return_value.proxy_secret = ""
            results = await asyncio.gather(*(check_rate_limit(request()) for _ in range(12)), return_exceptions=True)
        self.assertEqual(sum(isinstance(result, HTTPException) and result.status_code == 429 for result in results), 2)

    async def test_streaming_body_limit_stops_before_route(self):
        route = AsyncMock()
        send = AsyncMock()
        receive = AsyncMock(side_effect=[{"type": "http.request", "body": b"x" * (10 * 1024 * 1024 + 64 * 1024 + 1), "more_body": False}])
        await UploadBodyLimit(route)({"type": "http", "path": "/api/analyze", "headers": []}, receive, send)
        route.assert_not_awaited()
        self.assertEqual(send.call_args_list[0].args[0]["status"], 413)


if __name__ == "__main__":
    unittest.main()
