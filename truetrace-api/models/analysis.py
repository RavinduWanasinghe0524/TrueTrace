from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime


class DetectorResult(BaseModel):
    detector: str
    result: Literal["Pass", "Fail", "Warning"]
    details: str
    score: float  # Uncalibrated detector signal, not a probability


class DebugImages(BaseModel):
    ela: str       # base64 data URI
    noiseMap: str  # base64 data URI


class ProvenanceResult(BaseModel):
    status: Literal["verified", "untrusted", "invalid", "missing", "unavailable"]
    message: str
    declaresAiGeneration: bool = False


class AnalysisResult(BaseModel):
    """Response model - matches the frontend AnalysisResult TypeScript type."""
    results: list[DetectorResult]
    finalScore: float      # Uncalibrated heuristic; do not present as probability
    verdict: str           # "AI Generated", "Tampered Document", "Clear Signs of Manipulation", "Possibly Edited", "Likely Authentic"
    isAiGenerated: bool = False
    category: str = "general" # "ai_generated", "document_tampered", "manipulated_image", "authentic"
    confidence: Optional[float] = None  # Reserved until calibrated on real images
    summary: str = ""
    debugImages: Optional[DebugImages] = None
    provenance: Optional[ProvenanceResult] = None
    aiOriginModelUnavailable: bool = False


class AnalysisDocument(BaseModel):
    """Short-lived, non-identifying record for aggregate statistics."""
    uploadedAt: datetime = Field(default_factory=datetime.utcnow)
    finalScore: float
    verdict: str
    isAiGenerated: bool = False
    category: str = "general"
