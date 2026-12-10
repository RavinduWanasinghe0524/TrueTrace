"""Local inference for the pinned Slop Detect ViT-S ONNX export."""
import hashlib
import io
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from models.analysis import AnalysisResult, DetectorResult

MODEL_SHA256 = "d431efd677cc124ab68c3f1b20d628b7e9a8362a99803b1878475060b05cff5a"
AI_SIGNAL_THRESHOLD = 0.65
_MEAN = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)
_STD = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)


def prepare_image(image_bytes: bytes) -> np.ndarray:
    with Image.open(io.BytesIO(image_bytes)) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    # Crop in source coordinates to keep very wide or tall images bounded.
    width, height = image.size
    crop = min(width, height) * (384 / 440)
    left, top = (width - crop) / 2, (height - crop) / 2
    pixels = np.asarray(
        image.resize((384, 384), Image.Resampling.BICUBIC, box=(left, top, left + crop, top + crop)),
        dtype=np.float32,
    )
    return np.ascontiguousarray(((pixels / 255 - _MEAN) / _STD).transpose(2, 0, 1)[None])


class AiOriginModel:
    def __init__(self, path: Path):
        with path.open("rb") as model:
            if hashlib.file_digest(model, "sha256").hexdigest() != MODEL_SHA256:
                raise ValueError("AI origin model checksum does not match the pinned export")

        import onnxruntime

        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = onnxruntime.InferenceSession(
            str(path), sess_options=options, providers=["CPUExecutionProvider"],
        )
        self.input_name = self.session.get_inputs()[0].name

    def score(self, image_bytes: bytes) -> float:
        outputs = self.session.run(None, {self.input_name: prepare_image(image_bytes)})
        values = np.asarray(outputs[0]).reshape(-1)
        if values.size != 1 or not math.isfinite(float(values[0])):
            raise ValueError("Unexpected AI origin model output")
        logit = float(values[0])
        return math.exp(-float(np.logaddexp(0, -logit)))


@lru_cache(maxsize=1)
def load_ai_origin_model(path: Path) -> AiOriginModel:
    return AiOriginModel(path)


def apply_ai_origin_signal(report: AnalysisResult, score: float) -> AnalysisResult:
    if report.verdict == "Inconclusive" or report.category == "document_tampered":
        return report
    if score < AI_SIGNAL_THRESHOLD:
        return report

    signal = DetectorResult(
        detector="AI Origin Model",
        result="Warning",
        details="A local classifier found patterns associated with generated images. "
        "A separate provenance check can help corroborate the file's origin.",
        score=round(score * 100, 1),
    )
    return report.model_copy(update={
        "results": [signal, *report.results],
        "verdict": "Possible AI Signals",
        "category": "ai_generated",
        "summary": "The AI origin model found patterns associated with generated images. "
        "Review the file's Content Credentials and verify the source independently.",
        "isAiGenerated": False,
        "confidence": None,
    })
