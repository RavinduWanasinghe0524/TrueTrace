"""
Router - POST /api/analyze  |  GET /api/stats
"""
import logging
import io
import asyncio
from typing import Annotated, Literal
from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Request, Response
from PIL import Image, UnidentifiedImageError
from models.analysis import AnalysisResult, AnalysisDocument
from core.analyzer import analyze_image
from core.provenance import check_provenance
from core.rate_limiter import check_rate_limit, get_cached_result, cache_result
from db.mongo import get_analyses_collection

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["analyze"])

ALLOWED_TYPES   = {"image/jpeg", "image/jpg", "image/png"}
MAX_FILE_SIZE_MB = 10
MAX_PIXELS = 25_000_000


@router.post("/analyze", response_model=AnalysisResult)
async def analyze(
    request: Request,
    response: Response,
    image: UploadFile = File(...),
    purpose: Annotated[Literal["general", "product", "damage", "receipt"], Form()] = "general",
):
    """
    Accepts a JPEG or PNG image, runs 4 forensic detectors in parallel,
    saves the result to MongoDB, and returns the analysis JSON.
    Includes IP-based rate limiting and file-hash result caching.
    """
    # 1. Rate limit check
    rate_headers = await check_rate_limit(request)
    for k, v in rate_headers.items():
        response.headers[k] = v

    # 2. Validate MIME type
    content_type = image.content_type or ""
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{content_type}'. Upload a JPEG or PNG image.",
        )

    # 3. Read and size-check
    image_bytes = await image.read(MAX_FILE_SIZE_MB * 1024 * 1024 + 1)
    size_mb = len(image_bytes) / (1024 * 1024)

    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f} MB). Maximum: {MAX_FILE_SIZE_MB} MB.",
        )

    try:
        with Image.open(io.BytesIO(image_bytes)) as decoded:
            if decoded.format not in {"JPEG", "PNG"} or decoded.width * decoded.height > MAX_PIXELS:
                raise HTTPException(status_code=400, detail="Unsupported image format or dimensions.")
            if (decoded.format == "PNG" and content_type != "image/png") or (decoded.format == "JPEG" and content_type not in {"image/jpeg", "image/jpg"}):
                raise HTTPException(status_code=400, detail="Image content does not match its file type.")
            decoded.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="The image is invalid or damaged.")

    # 4. Check result cache (skip re-processing same image)
    check_document = purpose == "receipt"
    file_hash, cached = await get_cached_result(image_bytes, check_document=check_document)
    if cached:
        if "declaresAiGeneration" not in (cached.get("provenance") or {}):
            cached["provenance"] = (await asyncio.to_thread(check_provenance, image_bytes, "image/jpeg" if content_type == "image/jpg" else content_type)).model_dump()
        response.headers["X-Cache"] = "HIT"
        logger.info("Returning cached analysis")
        return cached

    response.headers["X-Cache"] = "MISS"
    logger.info(f"Analyzing image ({size_mb:.2f} MB)")

    # 5. Run the forensic pipeline
    try:
        result, verdict = await analyze_image(image_bytes, check_document=check_document)
        result.provenance = await asyncio.to_thread(check_provenance, image_bytes, "image/jpeg" if content_type == "image/jpg" else content_type)
    except Exception as e:
        logger.error(f"Analysis pipeline error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Analysis failed. Please try another image.")

    # 6. Cache the result
    result_dict = result.model_dump()
    if not result.aiOriginModelUnavailable:
        await cache_result(file_hash, result_dict, check_document=check_document)

    # 7. Persist to MongoDB
    try:
        doc = AnalysisDocument(
            finalScore=result.finalScore,
            verdict=verdict,
            isAiGenerated=result.isAiGenerated,
            category=result.category,
        )
        await get_analyses_collection().insert_one(doc.model_dump())
        logger.info(f"Saved: verdict='{verdict}' category='{result.category}' score={result.finalScore}")
    except Exception as e:
        logger.warning(f"MongoDB save failed (non-fatal): {e}")

    return result


@router.get("/stats")
async def get_stats():
    """Returns live platform statistics for the StatsBar component."""
    try:
        collection = get_analyses_collection()
        total = await collection.count_documents({})
        pipeline = [
            {"$group": {
                "_id": None,
                "avgScore":    {"$avg": "$finalScore"},
                "manipulated": {"$sum": {"$cond": [{"$in": ["$category", ["manipulated_image", "document_tampered"]]}, 1, 0]}},
                "aiCount": {"$sum": {"$cond": [{"$eq": ["$category", "ai_generated"]}, 1, 0]}},
                "noStrong": {"$sum": {"$cond": [{"$eq": ["$verdict", "No Strong Signs Found"]}, 1, 0]}},
            }}
        ]
        agg = await collection.aggregate(pipeline).to_list(1)
        avg_score   = round(agg[0]["avgScore"], 1) if agg else 0.0
        manipulated = agg[0]["manipulated"]         if agg else 0
        ai_count    = agg[0].get("aiCount", 0)       if agg else 0

        return {
            "totalAnalyses":        total,
            "avgAuthenticityScore": avg_score,
            "manipulatedCount":     manipulated,
            "aiGeneratedCount":     ai_count,
            "authenticCount":       agg[0]["noStrong"] if agg else 0,
        }
    except Exception as e:
        logger.warning(f"Stats query failed: {e}")
        raise HTTPException(status_code=503, detail="Statistics are temporarily unavailable.")
