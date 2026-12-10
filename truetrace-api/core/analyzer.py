"""
Core Analyzer — orchestrates all 4 detectors in parallel and produces
actionable verdict classification, authenticity scoring, and forensics summary.
"""
import asyncio
import base64
import logging
from pathlib import Path
from core.config import get_settings
from models.analysis import AnalysisResult, DebugImages, DetectorResult
from detectors.metadata import analyze_metadata
from detectors.ela import analyze_ela
from detectors.noise_variance import analyze_noise_variance
from detectors.ai_forensics import analyze_ai_forensics
from detectors.ai_origin import apply_ai_origin_signal, load_ai_origin_model

logger = logging.getLogger(__name__)

# Base detector weights for general manipulation
WEIGHTS: dict[str, float] = {
    "Metadata":       0.15,
    "ELA":            0.30,
    "Noise Variance": 0.25,
    "AI Forensics":   0.30,
}

# shortcut: one image at a time per process limits peak memory; use a shared job queue for multi-process scaling.
_analysis_slot = asyncio.Semaphore(1)


def _bytes_to_data_uri(image_bytes: bytes) -> str:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:image/jpeg;base64,{b64}"


def determine_diagnosis(
    results: list[DetectorResult]
) -> tuple[float, str, bool, str, float | None, str]:
    """
    Evaluates detector results and returns:
      (authenticity_score, verdict, is_ai_generated, category, confidence, summary)
    """
    result_map = {r.detector: r for r in results}
    ela_res    = result_map.get("ELA")
    noise_res  = result_map.get("Noise Variance")
    ai_res     = result_map.get("AI Forensics")

    ai_score    = ai_res.score if ai_res else 0.0
    ela_score   = ela_res.score if ela_res else 0.0
    noise_score = noise_res.score if noise_res else 0.0
    ai_details = ai_res.details if ai_res else ""

    if len(results) != 4 or set(result_map) != set(WEIGHTS) or any("unavailable" in r.details.lower() for r in results):
        return 50.0, "Inconclusive", False, "inconclusive", None, "One or more checks could not complete. Try another image."

    # 1. Document Tampering Detection
    is_doc_tampered = (
        ("Possible document alteration" in ai_details and ai_score >= 45.0)
        or (ela_score >= 60.0 and "[Document]" in ai_details)
    )

    # 2. AI-Generated Image Detection
    is_ai_detected = (
        not is_doc_tampered
        and "Possible AI generation" in ai_details
        and ai_score >= 65.0
    )

    # 3. Manipulation / Splicing Detection
    manipulation_score = sum(
        r.score * WEIGHTS.get(r.detector, 0.25) for r in results
    )
    fail_count = sum(1 for r in results if r.result == "Fail")

    # Classification & Verdict
    if is_ai_detected:
        is_ai_generated = False
        verdict = "Possible AI Signals"
        category = "ai_generated"
        # Legacy score remains for API compatibility; it is not a probability.
        authenticity_score = max(5.0, round(100.0 - max(ai_score, 80.0), 1))
        confidence = None
        summary = "Some image patterns resemble synthetic images. Compression and processing can produce similar patterns; this is not proof of AI generation."

    elif is_doc_tampered:
        is_ai_generated = False
        verdict = "Possible Document Alteration"
        category = "document_tampered"
        max_doc_penalty = max(ai_score, ela_score, noise_score)
        authenticity_score = max(5.0, round(100.0 - max(max_doc_penalty, 72.0), 1))
        confidence = None
        summary = "The document has patterns that may indicate an alteration. Review the original file before drawing a conclusion."

    elif ela_score >= 45.0 or noise_score >= 45.0 or ai_score >= 50.0 or fail_count >= 2:
        is_ai_generated = False
        verdict = "Possible Image Alteration"
        category = "manipulated_image"
        max_manip = max(ela_score, noise_score, ai_score, manipulation_score)
        authenticity_score = max(5.0, round(100.0 - max_manip, 1))
        confidence = None
        summary = "One or more image checks found an irregularity. Ordinary editing, compression, or sharing can also cause this."

    elif manipulation_score >= 30.0 or fail_count >= 1:
        is_ai_generated = False
        verdict = "Possibly Edited"
        category = "manipulated_image"
        authenticity_score = round(100.0 - manipulation_score, 1)
        confidence = None
        summary = "Moderate forensic inconsistencies detected (re-compression or minor adjustments); conclusive tampering cannot be guaranteed."

    else:
        is_ai_generated = False
        verdict = "No Strong Signs Found"
        category = "inconclusive"
        authenticity_score = min(99.0, max(75.0, round(100.0 - manipulation_score, 1)))
        confidence = None
        summary = "These checks found no strong irregularity. That does not verify the image's origin or prove it has not been edited."

    return authenticity_score, verdict, is_ai_generated, category, confidence, summary


async def analyze_image(image_bytes: bytes, *, enable_ai_origin: bool = True) -> tuple[AnalysisResult, str]:
    """
    Runs all 4 forensic detectors in parallel, performs holistic diagnosis,
    and returns (AnalysisResult, verdict).
    """
    model_path = get_settings().ai_origin_model_path.strip() if enable_ai_origin else ""
    model_score = None
    async with _analysis_slot:
        metadata_result, (ela_result, ela_image), (noise_result, noise_map), ai_result = await asyncio.gather(
            asyncio.to_thread(analyze_metadata, image_bytes),
            asyncio.to_thread(analyze_ela, image_bytes),
            asyncio.to_thread(analyze_noise_variance, image_bytes),
            asyncio.to_thread(analyze_ai_forensics, image_bytes),
        )
        if model_path:
            try:
                model_score = await asyncio.to_thread(_score_ai_origin, Path(model_path), image_bytes)
            except Exception as exc:
                # ONNX Runtime also raises its own native exception types.
                logger.warning("AI origin model could not complete: %s", exc)

    results: list[DetectorResult] = [
        metadata_result,
        ela_result,
        noise_result,
        ai_result,
    ]

    authenticity_score, verdict, is_ai_generated, category, confidence, summary = (
        determine_diagnosis(results)
    )

    result_obj = AnalysisResult(
        results=results,
        finalScore=authenticity_score,
        verdict=verdict,
        isAiGenerated=is_ai_generated,
        category=category,
        confidence=confidence,
        summary=summary,
        debugImages=None if verdict == "Inconclusive" else DebugImages(
            ela=_bytes_to_data_uri(ela_image),
            noiseMap=_bytes_to_data_uri(noise_map),
        ),
    )

    if model_score is not None:
        result_obj = apply_ai_origin_signal(result_obj, model_score)
    elif model_path:
        result_obj.aiOriginModelUnavailable = True
    return result_obj, result_obj.verdict


def _score_ai_origin(path: Path, image_bytes: bytes) -> float:
    return load_ai_origin_model(path).score(image_bytes)
