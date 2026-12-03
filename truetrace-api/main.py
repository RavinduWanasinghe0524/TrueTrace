"""
TrueTrace API — FastAPI entry point
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from contextlib import asynccontextmanager

from core.config import get_settings
from core.redis_client import get_redis, close_redis, redis_status
from db.mongo import close_connection, init_indexes
from routers.analyze import router as analyze_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
settings = get_settings()


class UploadBodyLimit:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] != "/api/analyze":
            await self.app(scope, receive, send)
            return

        limit = 10 * 1024 * 1024 + 64 * 1024  # multipart framing allowance
        try:
            content_length = int(dict(scope["headers"]).get(b"content-length", b"0"))
        except ValueError:
            content_length = 0
        if content_length > limit:
            await JSONResponse({"detail": "Image must be under 10 MB."}, status_code=413)(scope, receive, send)
            return

        messages = []
        total = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            total += len(message.get("body", b""))
            if total > limit:
                await JSONResponse({"detail": "Image must be under 10 MB."}, status_code=413)(scope, receive, send)
                return
            messages.append(message)
            if not message.get("more_body", False):
                break

        pending = iter(messages)

        async def replay():
            return next(pending, {"type": "http.request", "body": b"", "more_body": False})

        await self.app(scope, replay, send)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"TrueTrace API v{settings.app_version} starting ({settings.app_env})")
    try:
        await init_indexes()
        logger.info("MongoDB indexes ready")
    except Exception as e:
        logger.warning(f"MongoDB index init failed (non-fatal): {e}")
    await get_redis()   # connect to Redis on startup
    yield
    await close_redis()
    await close_connection()
    logger.info("TrueTrace API shut down cleanly")


app = FastAPI(
    title="TrueTrace API",
    description="AI-powered photo forensics backend by IronLogix",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(UploadBodyLimit)

app.include_router(analyze_router)


@app.get("/health", tags=["health"])
async def health():
    return {
        "status":  "ok",
        "version": settings.app_version,
        "env":     settings.app_env,
        "redis":   redis_status(),   # uses flag, not object truthiness
    }
