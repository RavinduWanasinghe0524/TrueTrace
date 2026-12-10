import io
import unittest

from PIL import Image

from detectors.ai_origin import AI_SIGNAL_THRESHOLD, apply_ai_origin_signal, prepare_image
from models.analysis import AnalysisResult


class AiOriginTests(unittest.TestCase):
    def test_model_signal_preserves_uncertainty(self):
        baseline = AnalysisResult(results=[], finalScore=74, verdict="No Strong Signs Found", category="inconclusive")
        improved = apply_ai_origin_signal(baseline, AI_SIGNAL_THRESHOLD)
        self.assertEqual(improved.category, "ai_generated")
        self.assertEqual(improved.results[0].detector, "AI Origin Model")
        self.assertFalse(improved.isAiGenerated)
        self.assertIsNone(improved.confidence)
        self.assertIs(apply_ai_origin_signal(baseline, AI_SIGNAL_THRESHOLD - 0.01), baseline)

    def test_model_does_not_override_failed_checks_or_document_findings(self):
        for verdict, category in [("Inconclusive", "inconclusive"), ("Possible Document Alteration", "document_tampered")]:
            report = AnalysisResult(results=[], finalScore=50, verdict=verdict, category=category)
            self.assertIs(apply_ai_origin_signal(report, 0.99), report)

    def test_prepare_image_supports_extreme_aspect_ratio(self):
        data = io.BytesIO()
        Image.new("RGB", (3000, 1), "red").save(data, format="PNG")
        pixels = prepare_image(data.getvalue())
        self.assertEqual(pixels.shape, (1, 3, 384, 384))
        self.assertEqual(pixels.dtype.name, "float32")
