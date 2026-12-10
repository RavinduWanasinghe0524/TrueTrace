import io
import json
import unittest
from unittest.mock import AsyncMock, patch

from PIL import Image

from main import app
from models.analysis import AnalysisResult, DetectorResult, ProvenanceResult


def jpeg():
    image = Image.new("RGB", (32, 32), "white")
    output = io.BytesIO()
    image.save(output, format="JPEG")
    return output.getvalue()


async def post(data, content_type="image/jpeg", purpose=None):
    boundary = "truetrace-test"
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"sample.jpg\"\r\nContent-Type: {content_type}\r\n\r\n".encode()
        + data + f"\r\n--{boundary}--\r\n".encode()
    )
    if purpose is not None:
        body = (
            f'--{boundary}\r\nContent-Disposition: form-data; name="purpose"\r\n\r\n{purpose}\r\n'.encode()
            + body
        )
    messages = []
    received = False

    async def receive():
        nonlocal received
        if received:
            return {"type": "http.disconnect"}
        received = True
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        messages.append(message)

    await app({
        "type": "http", "asgi": {"version": "3.0"}, "method": "POST", "path": "/api/analyze",
        "raw_path": b"/api/analyze", "query_string": b"", "scheme": "http", "server": ("localhost", 8000),
        "client": ("127.0.0.1", 1234),
        "headers": [(b"content-type", f"multipart/form-data; boundary={boundary}".encode())],
    }, receive, send)
    status = next(message["status"] for message in messages if message["type"] == "http.response.start")
    payload = b"".join(message.get("body", b"") for message in messages if message["type"] == "http.response.body")
    return status, json.loads(payload)


class ApiFlowTests(unittest.IsolatedAsyncioTestCase):
    async def test_receipt_mode_reaches_analysis_and_has_a_separate_cache(self):
        result = AnalysisResult(results=[], finalScore=50, verdict="Inconclusive")
        with patch("routers.analyze.check_rate_limit", return_value={}), \
             patch("routers.analyze.get_cached_result", return_value=("hash", None)) as lookup, \
             patch("routers.analyze.cache_result") as cache, \
             patch("routers.analyze.get_analyses_collection", return_value=AsyncMock()), \
             patch("routers.analyze.check_provenance", return_value=ProvenanceResult(status="missing", message="No credentials")), \
             patch("routers.analyze.analyze_image", return_value=(result, result.verdict)) as analyze_image:
            image = jpeg()
            for purpose, expected in [(None, False), ("product", False), ("receipt", True)]:
                status, _ = await post(image, purpose=purpose)
                self.assertEqual(status, 200)
                analyze_image.assert_awaited_with(image, check_document=expected)
                lookup.assert_awaited_with(image, check_document=expected)
                self.assertEqual(cache.await_args.kwargs["check_document"], expected)

    async def test_first_upload_returns_result_shape(self):
        result = AnalysisResult(
            results=[DetectorResult(detector="Metadata", result="Warning", score=0, details="No EXIF")],
            finalScore=50, verdict="Inconclusive", category="inconclusive",
        )
        collection = AsyncMock()
        with patch("routers.analyze.check_rate_limit", return_value={}), \
             patch("routers.analyze.get_cached_result", return_value=("hash", None)), \
             patch("routers.analyze.cache_result"), \
             patch("routers.analyze.get_analyses_collection", return_value=collection), \
             patch("routers.analyze.check_provenance", return_value=ProvenanceResult(status="missing", message="No credentials")), \
             patch("routers.analyze.analyze_image", return_value=(result, result.verdict)):
            status, body = await post(jpeg())
        self.assertEqual(status, 200)
        self.assertEqual(body["category"], "inconclusive")
        self.assertIsNone(body["debugImages"])
        self.assertEqual(body["provenance"]["status"], "missing")
        collection.insert_one.assert_awaited_once()

    async def test_invalid_image_is_rejected(self):
        with patch("routers.analyze.check_rate_limit", return_value={}):
            status, body = await post(b"not an image")
        self.assertEqual(status, 400)

    async def test_cached_response_keeps_debug_images(self):
        cached = {"results": [], "finalScore": 50, "verdict": "Inconclusive", "category": "inconclusive", "debugImages": None}
        with patch("routers.analyze.check_rate_limit", return_value={}), \
             patch("routers.analyze.get_cached_result", return_value=("hash", cached)), \
             patch("routers.analyze.check_provenance", return_value=ProvenanceResult(status="missing", message="No credentials")):
            status, body = await post(jpeg())
        self.assertEqual(status, 200)
        self.assertIn("debugImages", body)
        self.assertEqual(body["provenance"]["status"], "missing")


if __name__ == "__main__":
    unittest.main()
